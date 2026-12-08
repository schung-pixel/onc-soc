#!/usr/bin/env python3
"""영문 모드 번역 누락 점검.

월간 갱신으로 index.html의 데이터를 고친 뒤 실행한다.
  python3 collect/check_en.py            # 누락 목록 출력, 누락이 있으면 종료 코드 1
  python3 collect/check_en.py --json     # 누락 목록을 JSON으로 출력(번역 작업 입력용)

점검 대상
1. 진행 중 임상(CLT): 한국어가 들어 있는 모든 필드에 같은 위치의 영문(en)이 있는지,
   영문에 한글이 남아 있지 않은지 확인한다. 영문은 ClinicalTrials.gov 등록 정보와 뉴스 출처 원문을
   기준으로 작성하고, 원문이 없는 항목(why 등)만 번역한다.
2. 표준요법 DB(SOLID, HEME): 한국어 문자열이 영문 사전(EN)에 있는지 확인한다.
   NCCN 상태 문자열("L|등급|선호도|쪽")은 등급과 선호도 부분을 따로 확인한다.
"""
import json, re, sys
from pathlib import Path

HANGUL = re.compile(r"[가-힣]")
SKIP_KEYS = {"drugs", "flags", "en", "_ko", "url", "pmid", "nct"}
ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")


def const_json(name):
    i = src.index(f"const {name}")
    i = src.index("{", i)
    j = src.index("\n", i)
    return json.loads(src[i:j].rstrip().rstrip(";"))


def ko_paths(v, path=""):
    if isinstance(v, str):
        if HANGUL.search(v):
            yield path, v
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from ko_paths(x, f"{path}[{i}]")
    elif isinstance(v, dict):
        for k, x in v.items():
            if k in SKIP_KEYS:
                continue
            yield from ko_paths(x, f"{path}.{k}" if path else k)


def get(obj, path):
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", path):
        if obj is None:
            return None
        if part.startswith("["):
            i = int(part[1:-1])
            obj = obj[i] if isinstance(obj, list) and i < len(obj) else None
        else:
            obj = obj.get(part) if isinstance(obj, dict) else None
    return obj


problems = []
clt = const_json("CLT")
for cid, block in clt.items():
    for idx, t in enumerate(block.get("trials", [])):
        en = t.get("en") or {}
        for path, ko in ko_paths(t):
            e = get(en, path)
            if not isinstance(e, str) or not e.strip():
                problems.append({"where": "CLT", "cid": cid, "idx": idx, "trial": t.get("name"), "nct": t.get("nct"), "field": path, "ko": ko, "issue": "영문 없음"})
            elif HANGUL.search(e):
                problems.append({"where": "CLT", "cid": cid, "idx": idx, "trial": t.get("name"), "nct": t.get("nct"), "field": path, "ko": ko, "issue": "영문에 한글 남음", "en": e})

EN = const_json("EN")
db = src[src.index("const SOLID ="):src.index("/* 영문 번역 사전")]
seen = set()
for lit in re.findall(r'"((?:[^"\\]|\\.)*)"', db):
    s = json.loads(f'"{lit}"')
    parts = s.split("|")[1:3] if re.match(r"^[A-Z]\|", s) else [s]
    for p in parts:
        if p and HANGUL.search(p) and p not in EN and p not in seen:
            seen.add(p)
            problems.append({"where": "DB", "field": "EN 사전", "ko": p, "issue": "영문 사전에 없음"})

if "--json" in sys.argv:
    print(json.dumps(problems, ensure_ascii=False, indent=1))
else:
    by = {}
    for p in problems:
        by.setdefault(p["where"], []).append(p)
    for w, ps in by.items():
        print(f"[{w}] {len(ps)}건")
        for p in ps[:200]:
            loc = f"{p.get('cid','')}#{p.get('idx','')} {p.get('trial','')} {p['field']}".strip()
            print(f"  - {loc}: {p['issue']} | {p['ko'][:80]}")
    print("누락 없음" if not problems else f"합계 {len(problems)}건")
sys.exit(1 if problems else 0)
