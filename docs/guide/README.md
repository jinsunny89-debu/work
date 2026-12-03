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
- `evidence`는 근거데이터 배열이며 3개 이상(`min_evidence`) 필수. 각 근거는 `type`(기존·현황·연구·사례·기준), `point`(키포인트 한 줄), `source`(출처), `link`(http), `quote`(원문 문장), 선택 `check`(재확인이 필요한 이유). 빠지면 빌드 실패
- 키포인트는 구체적이고 새로 알게 되는 사실로 쓴다. "손을 씻어야 한다"(X) → "오염된 물비누로 손을 씻으면 오히려 더 오염될 수 있다"(O)
- 계절 이슈에 맞지 않으면서 다른 달과 내용이 겹치는 주제는 넣지 않는다
- 원문을 직접 열어 문장을 확인한 것만 `quote`에 적는다. `확정`은 `quote`가 있고 `check`가 없는 서로 다른 링크가 3개 이상일 때만 된다
- 출처: 정부·공공기관, 논문, 연구기관, 공식 통계 우선. 최신 현황은 언론 보도(뉴스)도 가능. 해외 자료는 나라 표기
- 숫자는 원문 그대로
- 주제 항목 필드: `id, month, month_reason, product(variables.json의 키), product_reason(선택), topic, prev_topic(선택), merged(묶은 주제, 선택), evidence(배열), verdict, note, target, keywords`
- 제품 연결: 한 달 안에서 같은 제품·서비스가 겹치지 않게 한다(다른 제품으로 연결 → 비슷한 주제 묶기 → 그대로 두기 순). 새 제품은 `products`와 `product_groups`에 함께 추가
- 계절 판단: 월별 이슈와 맞지 않으면 `month`를 맞는 달로 바꾸고 `season_note`에 "N월 → M월 이동: 이유"를 적거나, `season_fit: false` + `season_note`(해당 없음 이유)로 표시. 월별 선정 이유 문구는 variables.json의 `month_reasons`
