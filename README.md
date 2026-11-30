[기본 원칙](docs/principles.md)

# PTCG101

포켓몬 카드 게임의 시작. Your First Deck, Your First Battle.

PTCG101은 MEGA 스타트 덱 100 배틀컬렉션(No.001~101)의 한국판 덱 구성을 보여주는 비공식 팬 프로젝트다. 포켓몬코리아, 포켓몬 컴퍼니와 무관하다.

카드명과 카드 이미지는 한국판만 쓴다. 일본 공식 홈페이지는 덱 번호, 덱 구성, 장수, 컬렉션 번호를 수집할 때만 쓴다. 한국판 이미지를 찾지 못하면 일본판으로 대체하지 않고 '준비 중'으로 표시한다. 일본어 카드명 `name_ja`는 내부 매핑 키이며 화면에 나오지 않는다.

메인 문구: 나의 첫 번째 덱을 찾아보세요.

## 폴더

| 경로 | 내용 |
| --- | --- |
| `data/decks.json` | 덱 |
| `data/cards.json` | 카드. `name_ja`는 화면용이 아니다 |
| `data/deck_cards.json` | 덱 구성 |
| `data/deck_codes.json` | 덱 코드 검증 기록. 재조회 전에는 비어 있다 |
| `data/schema/` | JSON Schema |
| `data/jp/` | 일본 공식 페이지의 중간 데이터. 화면에 그대로 쓰지 않는다 |
| `scripts/` | 수집, 매핑, 검증 스크립트 |
| `src/ptcg101/` | 스키마와 화면용 변환 |
| `web/` | 정적 웹 |
| `docs/principles.md` | 기본 원칙 |

## 데이터

No.001~100 일본 공식 덱 구성은 `python scripts/collect_jp_decks.py`로 수집한다. 절차와 검증 범위는 [docs/jp-decks.md](docs/jp-decks.md)에 있다. No.019 한국 카드 매핑은 [docs/kr-mapping.md](docs/kr-mapping.md)에 있다. 필드 의미는 [docs/schema.md](docs/schema.md)에 있다. `name_ja`는 매핑용 내부 키이고 화면에 쓰지 않는다.

019 시안의 덱 코드와 카테고리 장수는 검증된 값이 아니므로 데이터에 넣지 않는다. 분류가 비어 있는 카드의 장수를 시안 숫자로 채우지 않는다.

한국판 이미지가 없는 카드는 `python scripts/missing_images.py`로 [docs/missing-images.md](docs/missing-images.md)에 정리한다. 일본판 이미지 주소는 적지 않고, 일본판 이미지는 제보로 받지 않는다. 카드 사진과 오류는 `.github/ISSUE_TEMPLATE/`의 제보 템플릿으로 받는다.

덱 운영 초안 10개는 [data/guides/README.md](data/guides/README.md)에 있다. 일본 공식 문장을 옮기지 않았고, 한국판 카드명이 없으면 미매핑으로 적는다.

검증 리포트는 [docs/verification-report.md](docs/verification-report.md)이다. 화면용 파일은 `web/data/decks.json`, `web/data/decks.csv`다. `python scripts/validate_dataset.py`가 다시 만든다. 출시 전 점검은 [docs/qa.md](docs/qa.md)다. 데이터셋으로 공개할 파일과 한계는 [docs/dataset-release.md](docs/dataset-release.md)다. 사이트는 [https://ce-dric.github.io/ptcg101/](https://ce-dric.github.io/ptcg101/)이고, 사용자 도메인은 붙이지 않았다.

## 스크립트

- `scripts/collect_jp_decks.py`
- `scripts/collect_kr_cards.py`
- `scripts/match_cards.py`
- `scripts/generate_deck_codes.py`
- `scripts/validate_dataset.py`
- `scripts/missing_images.py`

## 로컬 검사

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest
.venv/bin/ruff check src tests scripts
.venv/bin/python scripts/validate_dataset.py
```

PR과 `main` 푸시의 검사는 `.github/workflows/ci.yml`이다. Pages 배포는 `.github/workflows/pages.yml`이고, 절차는 [docs/deploy.md](docs/deploy.md)에 있다.
