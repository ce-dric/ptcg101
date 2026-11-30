# scripts

v1에서 쓰는 스크립트 이름이다.

| 파일 | 역할 | 이슈 |
| --- | --- | --- |
| `collect_jp_decks.py` | 일본 공식 페이지에서 덱 번호, 구성, 장수, 컬렉션 번호. No.001~100은 수집됨 | #2 |
| `collect_kr_cards.py` | 한국 공식 카드 DB의 한국어 이름과 한국판 이미지 URL | #3 |
| `match_cards.py` | 시리즈와 컬렉션 번호로 연결. 번호와 일러스트가 맞을 때만 | #3, #5 |
| `generate_deck_codes.py` | 한국 공식 덱 코드. 자동 발급은 하지 않음. 결론은 `docs/deck-code.md` | #4 |
| `validate_dataset.py` | 스키마, 60장, 이미지 이용, 검증 리포트, 화면용 JSON/CSV | #1, #6 |
| `export_web_data.py` | 사이트 빌드용 JSON. `ptcg101.public`에 No.101 공개 화면을 붙임 | #8 |

`validate_dataset.py`는 No.001~100 화면 파일을 `web/data/`에 쓴다. 사이트 빌드는 `export_web_data.py`로 현재 `data/`를 다시 읽어 No.101까지 만든다. `generate_deck_codes.py`는 코드를 발급하지 않고 종료 코드 2로 끝난다.

```bash
python scripts/validate_dataset.py
python scripts/export_web_data.py
```
