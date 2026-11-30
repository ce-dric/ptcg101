# 다른 제품 시리즈

이 문서는 `series`가 MC가 아닐 때 스크립트가 어디서 갈라지는지만 적는다. 다른 제품은 수집하지 않았고, 새 시리즈 레코드도 넣지 않았다. `data/`의 덱은 그대로 MC다.

스키마의 `series`는 영문 대문자와 숫자 1~8자다. 지금 값은 `MC`뿐이다. 화면용 JSON은 그 값을 그대로 넘긴다. 제품을 고르는 분기는 여기 없다.

## 수집이 MC에서 멈추는 곳

`scripts/collect_jp_decks.py`가 이 제품 전용이다.

- `SERIES`는 `MC`다. 덱을 만들 때 이 값을 넣고, `validate_dataset`은 다른 값이면 실패한다.
- 공식 피드는 `https://assets.pokemon-card.com/cdn/mcms/www/exmc/decks/list.json` 하나다.
- 덱 페이지 주소는 `https://www.pokemon-card.com/ex/mc/list/` 뒤에 덱 번호를 붙인다.
- 카드 ID는 `MC_562_Normal` 같은 형식만 `MC-562`로 바꾼다. 기본 에너지 코드도 `MC-`로 시작한다.
- 덱 번호는 001~100만 받는다. 합이 60장이 아니면 실패한다.

다른 시리즈는 이 피드와 ID 규칙을 재사용하지 않는다. 새 피드를 읽도록 바꾸기 전에는 이 스크립트가 다른 제품을 만들지 않는다.

## 한국 카드와 No.101

`scripts/collect_kr_cards.py`의 제품 이름은 `스타트 덱 100 배틀컬렉션`이다. `scripts/match_cards.py`는 한국 카드의 상품명에 이 이름이 있을 때만 같은 카드로 본다. 상세 주소와 이미지 경로의 `MEGA/MC`도 이 제품 기준이다. 다른 시리즈의 번호가 같다는 이유만으로 이름을 가져오지 않는다.

`scripts/no101_exception.py`는 숨겨진 덱 101도 `series`가 `MC`인지 확인한다. 다른 제품의 예외 레코드를 만들지 않는다.

## 나중에 갈라질 자리

다른 제품을 넣을 때는 위 세 스크립트의 제품 상수와 ID 규칙을 그 제품용으로 나누고, 덱 번호 범위와 한국 상품명 검사를 따로 둔다. `src/ptcg101/public.py`와 `scripts/export_web_data.py`는 `series`를 복사만 하므로, 수집 결과가 검증을 통과한 뒤에야 화면에 나온다. 그 작업은 이 문서의 범위가 아니고, 지금은 데이터를 바꾸지 않는다.
