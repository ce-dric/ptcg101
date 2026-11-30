# ptcg101

PTCG101: MEGA 스타트 덱 100 한국판 덱 정보 (비공식 팬 프로젝트)

화면에 보이는 카드명과 카드 이미지는 한국판만 쓴다. 한국판 이미지가 없으면 준비 중으로 표시하고, 일본판 이미지로 대체하지 않는다.

## 데이터

No.001~100 일본 공식 덱 구성은 `python scripts/collect_jp_decks.py`로 수집한다. 절차와 검증 범위는 [docs/jp-decks.md](docs/jp-decks.md)에 있다. `name_ja`는 매핑용 내부 키이고 화면에 쓰지 않는다.

한국판 이미지가 없는 카드는 `python scripts/missing_images.py`로 [docs/missing-images.md](docs/missing-images.md)에 정리한다. 일본판 이미지 주소는 적지 않고, 일본판 이미지는 제보로 받지 않는다. 카드 사진과 오류는 `.github/ISSUE_TEMPLATE/`의 제보 템플릿으로 받는다.
