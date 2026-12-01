# 세스코 카드뉴스 원천소스 자동화

## 폴더
| 폴더 | 내용 |
|---|---|
| `docs/config/variables.json` | 바뀔 수 있는 값(제품명, 월별 계절 키워드, 회당 개수, 출력 파일명). 여기만 고치고 빌드하면 전체 반영 |
| `docs/topics/YYYY-MM-DD.json` | 실행(회차)마다 선정한 주제 10개. 날짜별 파일로 누적 |
| `docs/history/history.json` | 회차·주제 이력. 판정·주제가 바뀌면 이전 값이 `changes`에 남음 (빌드 시 자동) |
| `output/원천소스재료_JS.html` | 결과물(HTML 산출물은 docs 밖 `output/`에서 관리). 상단 1~12월 탭에 월별로 누적 |
| `docs/reference/` | 작업지시서, 참고 엑셀 |
| `scripts/build.py` | 검증 + HTML 재생성 + 이력 갱신 |

## 매일 실행 순서
1. Claude에게 "오늘 원천소스 10개 찾아줘" 요청 → `docs/topics/오늘날짜.json` 생성 (이력의 기존 주제와 중복 제외)
2. `python3 scripts/build.py`
3. `output/원천소스재료_JS.html` 열어 확인

## 규칙 (작업지시서 기준)
- 모든 항목은 출처(`evidence`)와 근거 링크(`link`, http) 필수. 없으면 빌드 실패
- 원문을 직접 열어 문장이 있는 것만 `확정`. `quote`가 비면 빌드가 `확정`을 거부함
- 출처: 정부·공공기관, 논문, 연구기관, 공식 통계만. 해외 자료는 나라 표기
- 숫자는 원문 그대로
- 주제 항목 필드: `id, month, month_reason, product(variables.json의 키), topic, keypoint, evidence, link, quote, verdict, note, target, keywords`
- 계절 판단: 월별 이슈와 맞지 않으면 `month`를 맞는 달로 바꾸고 `season_note`에 "N월 → M월 이동: 이유"를 적거나, `season_fit: false` + `season_note`(해당 없음 이유)로 표시. 월별 선정 이유 문구는 variables.json의 `month_reasons`
