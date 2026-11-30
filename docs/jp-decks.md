# 일본 공식 No.001~100 덱 구성

일본 공식 사이트에서는 덱 번호, 덱 구성, 장수, 컬렉션 번호만 가져온다. 카드 이미지 파일과 이미지 주소는 저장하지 않는다. `name_ja`는 한국판 카드와 맞출 때 쓰는 내부 키이고, 화면에는 나오지 않는다. 한국어 카드명과 이미지가 없으면 화면에서는 준비 중으로 둔다.

## 결과

| 항목 | 값 |
|---|---|
| 덱 | No.001~100, 100개 모두 수집 |
| 덱별 장수 | 100개 모두 60장 |
| 카드 | 892종 |
| 컬렉션 번호 | 876종. 형식은 `001/742`처럼 세 자리 분자와 분모 742 |
| 기본 에너지 | 16종. 컬렉션 번호 없음. `category`는 `energy` |
| 그 외 분류 | 876종은 `category`가 비어 있다 |
| `name_ko` | 같은 번호의 그림과 한국 상세가 맞은 761종. 나머지는 비움. [kr-mapping.md](kr-mapping.md) |
| `image_url` | 전부 비움. 이용 허락이 `pending`이면 한국판 주소도 저장하지 않고 화면은 준비 중이다 |
| `kr_deck_code` | 전부 비움 |
| `featured_pokemon` | 각 덱 `main_card_ids`의 한국어 이름. 없는 대표 카드는 빠진다 |
| `verification_status` | `pending` |

실패한 덱은 없다. No.101은 이 출처에 없다.

## 출처와 요청

공식 덱 페이지는 `https://www.pokemon-card.com/ex/mc/list/019` 형식이다. 페이지 스크립트가 읽는 데이터는 한 파일에 100개 덱이 들어 있다.

`https://assets.pokemon-card.com/cdn/mcms/www/exmc/decks/list.json`

이 파일을 한 번 받아 덱 구성을 만들고, 페이지 HTML 4개(001, 019, 064, 100)와 대조했다. 덱 목록의 카드 ID, 장수, 순서가 같았다. HTML을 더 받지 않은 이유는 그 파일이 페이지와 같은 내용이기 때문이다.

`https://www.pokemon-card.com/robots.txt`는 404이고, 별도의 크롤 규칙 파일은 없었다. 페이지 하단에는 게재 내용의 무단 전재를 거절한다는 안내가 있다. 그래서 HTML, 공식 JSON 원문, 카드 이미지 파일은 저장소에 넣지 않는다. 여러 번 요청할 때는 1.1초 이상 쉰다.

수집 명령:

```bash
python scripts/collect_jp_decks.py
python scripts/collect_jp_decks.py --input path/to/list.json --check-html
```

`--check-html`은 덱 페이지와 결과를 다시 대조한다. 번호를 생략하면 001, 019, 064, 100을 본다.

## 컬렉션 번호

공식 피드에는 `562/742` 같은 문자열이 없고 카드 ID만 있다. 예: `MC_562_Normal`. 분모 742는 카드면에 인쇄된 번호를 읽어 확인했다. 아래 표본에서 분자는 카드 ID의 숫자와 같았고 분모는 모두 742였다.

| 공식 ID | 카드면 번호 |
|---|---|
| MC_001_Normal | 001/742 |
| MC_085_Normal | 085/742 |
| MC_085_Alumi | 085/742 |
| MC_562_Normal | 562/742 |
| MC_643_Normal | 643/742 |
| MC_643_Alumi | 643/742 |
| MC_651_Normal | 651/742 |
| MC_742_Normal | 742/742 |
| MC_743_YWG135N | 743/742 |
| MC_750_YWG135N | 750/742 |
| MC_765_K254 | 765/742 |
| MC_FIR_Normal | 없음 (FIR) |
| MC_PSY_Normal | 없음 (PSY) |

번호가 있는 카드는 이 규칙으로 `collection_no`를 채운다. 카드면 전체를 한 장씩 읽지는 않았다. 표본이 001부터 765까지, 일반 가공과 Alumi, 번호가 742를 넘는 카드까지 같은 분모였다.

`collection_no_basis`로 근거를 구분한다. 위 표에서 분수 번호가 있는 11종은 `face`다. 대응 `card_id`는 `MC-001`, `MC-085`, `MC-085-Alumi`, `MC-562`, `MC-643`, `MC-643-Alumi`, `MC-651`, `MC-742`, `MC-743-YWG135N`, `MC-750-YWG135N`, `MC-765-K254`다. 나머지 번호 있는 카드는 `id-rule`이다. ID 숫자와 분모 742로 추정한 값이라 그 카드의 검증 상태를 올리지 않는다. 기본 에너지 카드면에는 컬렉션 번호가 없고 타입 코드만 있다. `collection_no`는 비우고 `collection_no_basis`는 `none`이다. FIR과 PSY도 카드면에서 번호가 없음을 확인했으므로 `face`가 아니라 `none`이다.

761, 762, 763은 100개 덱 어디에도 없어 데이터에 없다.

## 카드 ID

같은 컬렉션 번호라도 가공이 다르면 다른 카드로 둔다. 한 덱 안에 두 가공이 같이 들어 있는 경우는 없었다.

| 공식 ID | card_id | collection_no |
|---|---|---|
| MC_562_Normal | MC-562 | 562/742 |
| MC_085_Alumi | MC-085-Alumi | 085/742 |
| MC_750_YWG135N | MC-750-YWG135N | 750/742 |
| MC_765_K254 | MC-765-K254 | 765/742 |
| MC_PSY_Normal | MC-PSY | 없음 |
| MC_PSY_Alumi | MC-PSY-Alumi | 없음 |

가공별 종수: 일반 번호 676, Alumi 180, YWG135N 17, K254 3, 기본 에너지 16.

## 일부러 비운 값

기획서 v1의 019 덱 코드 `i5gN-4zgN-7UdU-lpVO`와 분류 장수(포켓몬 22, 트레이너스 19, 에너지 19)는 화면 시안이다. 재조회나 분류 확인 전이므로 데이터에 넣지 않았다.

`featured_pokemon`은 한국어 이름 배열이다. 일본 공식 데이터만으로는 비워 두고, 한국 카드 DB에서 확인한 이름만 넣는다. No.019는 [kr-mapping.md](kr-mapping.md)의 대표 카드 두 장이다. 대표 카드의 `card_id`는 `data/jp/deck_meta.json`의 `main_card_ids`에만 있다. 041, 083, 100은 공식 데이터가 같은 카드를 두 번 적어 대표 카드가 1종이다. 나머지는 2종이다.

타입은 일본어 이름을 저장하지 않고 공식 ID만 남긴다. 예: `psychic`, `colorless`. 같은 타입이 두 번 있으면 한 번만 남긴다.

`name_ja`만 일본어 카드명을 가진다. `MC-562`의 내부 키는 공식 카드명이고, 화면 카드명은 한국 카드 DB를 붙인 뒤의 `name_ko`만 쓴다.

## 분류

공식 덱 피드에는 포켓몬, 트레이너스, 에너지 구분 필드가 없다. 기본 에너지 8종(불, 물, 풀, 번개, 초, 격투, 악, 강철)의 일반 가공과 Alumi만 ID와 카드명으로 `energy`라고 적었다. 카드면으로 확인한 것은 FIR과 PSY이고, 나머지 기본 에너지도 같은 ID 형식과 `基本【타입】エネルギー` 카드명이다.

이름에 エネルギー가 들어 있어도 트레이너스인 카드가 있다. 예: `MC-639`. 그래서 이름만으로 에너지를 나누지 않았다. `MC-736`~`MC-742`는 컬렉션 번호가 있고, 그중 `MC-742` 카드면은 특수 에너지였다. 나머지 여섯 장은 카드면을 확인하지 않아 `category`를 비워 두었다.

포켓몬과 트레이너스 분류는 후속 작업이다. 분류가 비어 있는 동안 화면 장수 요약에 시안 숫자를 넣으면 안 된다.

## 파일

- `data/decks.json`
- `data/cards.json`
- `data/deck_cards.json`
- `data/jp/deck_meta.json` — 화면용 데이터가 아니다. 대표 카드 ID와 타입 ID만 있다.
- `scripts/collect_jp_decks.py`
- `tests/test_collect_jp_decks.py`
