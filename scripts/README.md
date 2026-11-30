# scripts

v1에서 쓰는 스크립트 이름이다.

| 파일 | 역할 | 이슈 |
| --- | --- | --- |
| `collect_jp_decks.py` | 일본 공식 페이지에서 덱 번호, 구성, 장수, 컬렉션 번호. No.001~100은 수집됨 | #2 |
| `collect_kr_cards.py` | 한국 공식 카드 DB의 한국어 이름과 한국판 이미지 URL | #3 |
| `match_cards.py` | 시리즈와 컬렉션 번호로 연결 | #5 |
| `generate_deck_codes.py` | 한국 공식 덱 코드 생성과 재조회 | #4 |
| `validate_dataset.py` | 스키마와 참조 무결성. 리포트 확장은 #6 | #1, #6 |

`validate_dataset.py`와 `collect_jp_decks.py`가 동작한다. 나머지 수집 스크립트는 해당 이슈에서 구현한다.

```bash
python scripts/validate_dataset.py
```
