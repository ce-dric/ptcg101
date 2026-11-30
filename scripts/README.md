# scripts

v1에서 쓰는 스크립트 이름이다.

| 파일 | 역할 | 이슈 |
| --- | --- | --- |
| `collect_jp_decks.py` | 일본 공식 페이지에서 덱 번호, 구성, 장수, 컬렉션 번호. No.001~100은 수집됨 | #2 |
| `collect_kr_cards.py` | No.019 한국어 이름. 이미지 주소는 허락 전이라 비움 | #3 |
| `match_cards.py` | 시리즈와 컬렉션 번호로 연결 | #5 |
| `generate_deck_codes.py` | 한국 공식 덱 코드 생성과 재조회 | #4 |
| `validate_dataset.py` | 스키마와 참조 무결성. 리포트 확장은 #6 | #1, #6 |

`validate_dataset.py`, `collect_jp_decks.py`, `collect_kr_cards.py`가 동작한다. `collect_kr_cards.py --write`는 No.019 이름만 반영한다. 매핑 일반화와 덱 코드 스크립트는 해당 이슈에서 구현한다.

```bash
python scripts/validate_dataset.py
```
