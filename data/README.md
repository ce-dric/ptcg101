# data

공개 데이터는 네 파일이다.

- `decks.json`
- `cards.json`
- `deck_cards.json`
- `deck_codes.json`

No.001~100 덱 구성은 들어 있다. 덱 코드와 한국어 카드명, 한국판 이미지는 아직 없다. 시안용 덱 코드와 카테고리 장수는 넣지 않는다. `deck_codes.json`은 재조회 전까지 빈 배열이다.

`schema/`는 JSON Schema다. `jp/`는 일본 공식 페이지에서 뽑은 중간 데이터다. 중간 데이터에 일본어 카드명이 있어도 `name_ja` 매핑 키로만 쓰고, 카드 이미지 파일이나 일본판 이미지 URL은 두지 않는다. 원본 HTML도 두지 않는다.

필드는 [docs/schema.md](../docs/schema.md)를 본다.

`guides/`는 덱 운영 초안이다. 카드 데이터셋이 아니며, 한국판 카드명이 없으면 미매핑으로 적는다.
