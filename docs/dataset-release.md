# 데이터셋 공개 체크리스트

이 문서는 저장소 안에서 확인할 파일과 한계만 적는다. 저장소는 공개되어 있고, 사이트는 https://ce-dric.github.io/ptcg101/ 이다. 사용자 도메인은 붙이지 않았다.

포켓몬코리아, 포켓몬 컴퍼니와 무관한 비공식 팬 프로젝트다. 카드명과 카드 이미지는 한국판만 쓴다. 일본 공식 페이지는 덱 번호, 구성, 장수, 컬렉션 번호의 출처다.

## 파일

| 경로 | 내용 |
| --- | --- |
| `data/decks.json` | No.001~100 덱. 상태, 한국어 대표 포켓몬, 출처 |
| `data/cards.json` | 카드. `name_ja`는 화면용이 아니다 |
| `data/deck_cards.json` | 덱과 카드, 장수 |
| `data/deck_codes.json` | 덱 코드 검증 기록. 재조회 전에는 비어 있다 |
| `data/no101.json` | No.101 예외. 구성은 미확인 |
| `data/schema/` | JSON Schema |
| `data/jp/deck_meta.json` | 일본 공식 피드의 타입과 주요 카드 ID. 화면 문장이 아니다 |
| `data/guides/` | 운영 초안. 카드 데이터와 별도 |
| `docs/verification-report.md` | 검증 요약 |
| `web/data/decks.json`, `web/data/decks.csv` | 검증 스크립트가 만든 No.001~100 스냅샷 |

사이트 번들은 `web/data`를 그대로 읽지 않는다. 빌드 때 `scripts/export_web_data.py`가 `data/`와 No.101을 다시 합친다. 화면 JSON에는 `name_ja`가 없다.

현재 장수와 이름 수는 검증 리포트를 본다. 이 문서는 그 숫자를 확정 예시로 복사하지 않는다.

## 검증 상태

`verification_status`는 네 값이다.

| 값 | 의미 |
| --- | --- |
| `pending` | 검증 전. 기본값. 검증 완료가 아니다 |
| `verified` | 출처와 맞춰 확인함 |
| `mismatch` | 출처와 데이터가 다름 |
| `source_missing` | 출처를 찾지 못함. No.101이 이 상태다 |

덱 코드도 같은 상태를 쓴다. 코드가 `verified`이고 값이 있을 때만 화면에서 복사한다. 비어 있는 코드를 확인된 코드처럼 적지 않는다.

## 이미지를 파일로 넣지 않는 이유

카드 이미지 파일은 커밋하지 않는다. 이용 허락 전에는 주소도 저장하지 않는다. `image_permission`이 `pending`이거나 `denied`이면 `image_url`은 `null`이다. `official` 또는 `granted`일 때만 주소가 가능하고, 그때는 `image_source`가 필요하다.

한국판 이미지가 없으면 화면은 준비 중이다. 일본판 이미지를 한국판처럼 넣지 않는다. 일본판 파일을 받아 두지도 않는다. HTML 원문 캐시도 커밋하지 않는다.

공유용 글자 이미지 `web/public/og/text.png`는 카드 사진이 아니다. 카드 데이터에 포함하지 않는다.

## 공개 뒤에 남는 결정

- 한국판 이미지 이용 허락
- 덱 코드 수동 발급
- 사용자 도메인. 지금은 붙이지 않는다

이 항목은 여기서 결정하지 않는다.
