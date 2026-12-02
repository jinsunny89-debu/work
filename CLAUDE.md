# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

세스코 카드뉴스용 "원천소스 재료"(주제·키포인트·출처·원문 문장)를 날짜별 JSON으로 쌓고, 한 개의 정적 HTML(엑셀 모양, 1~12월 탭)로 빌드하는 저장소. 빌드/테스트 프레임워크 없이 Python 표준 라이브러리 스크립트 하나로 동작한다. 문서·데이터는 한국어. 자세한 운영 규칙은 `docs/guide/README.md`.

## 명령

```
python3 scripts/build.py     # 검증 → HTML 재생성 → history.json 갱신
```

- Windows에서 `python3`가 없으면 `python scripts/build.py`.
- 린트·테스트 없음. 검증은 `build.py`의 `validate()`가 전부이며, 실패하면 빌드가 중단된다.

## 구조 (여러 파일을 읽어야 보이는 흐름)

`docs/topics/*.json`(입력) + `docs/config/variables.json`(설정) → `scripts/build.py` → `output/원천소스재료_JS.html`(산출물), 부산물로 `docs/history/history.json` 갱신.

- `docs/topics/<회차>.json`: 회차마다 주제 객체 배열. 파일명 `YYYY-MM-DD.json` 또는 `YYYY-MM-DD_NN월.json`. 모든 파일이 빌드 시 합쳐지고, 각 항목은 `month`로 HTML의 월 탭에 배치된다.
- `docs/config/variables.json`: 제품 키(`products`, 값은 이름 또는 `{name,url}`), 월별 선정 이유(`month_reasons`), 회당 개수(`topics_per_run`=10), 판정값(`verdicts`), 출력 파일명·제목·작성자. 값을 바꾸고 다시 빌드하면 전체 HTML에 반영된다.
- `docs/history/history.json`: 빌드가 자동 갱신(손으로 고치지 않음). 주제·판정이 바뀌면 이전 값이 `changes`에 남는다. 새 주제를 찾을 때 **중복 제외 기준**으로 쓴다.
- `output/원천소스재료_JS.html`: 생성물. 직접 편집하지 말고 빌드로 재생성한다. 루트 `index.html`은 GitHub Pages 첫 화면(이 HTML로 가는 버튼)이며 빌드와 무관하다.
- `docs/reference/`: 작업지시서·참고 엑셀(읽기 전용 참고 자료).

## 데이터 규칙 (빌드 검증이 강제하는 것)

- `id`는 전 회차에 걸쳐 유일해야 한다(중복 시 빌드 실패).
- `evidence`(출처)와 `link`(http로 시작) 필수.
- `verdict`는 `확정` 또는 `확인 필요`. `확정`은 원문을 직접 열어 확인한 `quote`가 비어 있으면 거부된다.
- `product`는 `variables.json`의 `products` 키여야 한다.
- 회차당 개수가 `topics_per_run`과 다르면 경고만 나온다.
- 월 이슈에 맞지 않으면 `month`를 옮기고 `season_note`에 "N월 → M월 이동: 이유"를 쓰거나, `season_fit: false` + `season_note`로 표시한다.
- 출처는 정부·공공기관, 논문, 연구기관, 공식 통계만. 숫자는 원문 그대로.

## 사용자 지정 규칙

- 커밋은 브랜치를 만들지 않고 `main`에 바로 하고, 푸시까지 한다.
- 원천소스에는 출처(`evidence`, `link`)가 없는 항목을 넣지 않는다. 출처를 찾지 못하면 그 주제는 빼고 다른 주제로 채운다.

## 작업 흐름

"오늘 원천소스 10개 찾아줘" 요청 → 이력(`history.json`)과 겹치지 않게 `docs/topics/오늘날짜.json` 작성 → `python3 scripts/build.py` → `output/원천소스재료_JS.html` 확인 후 커밋(소스 JSON, history.json, 산출물 HTML을 함께).
