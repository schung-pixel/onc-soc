# 수집 스크립트

매일 GitHub Actions(collect.yml)가 실행되어 `data` 브랜치에 아래 파일을 남깁니다. 앱 배포(main, Pages)에는 영향이 없습니다.

- ct_changes.json: ClinicalTrials.gov 등록 정보가 바뀐 시험 (상태, 완료예정일, 결과게시, 등록수). 월간 갱신이 처리한 뒤 비웁니다.
- fda_candidates.json: FDA 항암 승인 공지에 새로 올라온 항목 (pending)
- nccn_versions.json: NCCN 지침 판 번호 변화 (pending)
- ct_snapshot.json: 비교 기준 스냅샷

NCCN 지침 본문은 수집하지 않으며 판 번호만 읽습니다.

FDA 승인 공지 페이지는 GitHub Actions 러너 접속을 거부(404)하므로 Actions에서는 수집하지 않습니다. 월간 갱신 세션이 `python3 collect/fda_scan.py`를 직접 실행하며, 이때 data 브랜치의 fda_candidates.json을 collect/에 내려받아 사용하고 결과를 되돌려 올립니다.

## 영문 모드 점검 (check_en.py)

월간 갱신에서 데이터를 고친 뒤, 커밋 전에 `python3 collect/check_en.py`를 실행합니다. 영문이 빠진 항목이 있으면 목록을 보여주고 종료 코드 1로 끝납니다.

- 진행 중 임상(CLT)은 각 임상의 `en` 필드에 같은 구조로 영문을 둡니다. 영문 모드에서는 앱이 `en` 값을 덮어써 보여주고, 한국어로 돌아오면 원래 값으로 되돌립니다.
- 영문은 ClinicalTrials.gov 등록 정보(대상, 요법, 1차 평가변수)와 뉴스 출처 원문을 기준으로 직접 작성합니다. 원문을 그대로 옮기지 않고 사실만 요약합니다. 원문이 없는 항목(why, 앱 자체 평가)만 한국어를 번역합니다.
- 표준요법 DB의 한국어 문구는 영문 사전(EN)에 항목을 추가합니다.
- `--json` 옵션을 주면 누락 목록을 JSON으로 내보내 번역 작업 입력으로 쓸 수 있습니다.
