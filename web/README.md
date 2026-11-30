# web

React, TypeScript, Vite, Tailwind 목록 앱이다.

- 검색은 덱 번호와 대표 포켓몬의 한국어 이름이다. 카드의 한국판 이름으로도 찾는다.
- 목록 필터는 전체 덱, 포켓몬 ex, 메가진화 ex, 저장된 포켓몬 타입, 한국판 이름이 있는 주요 카드다. 한국판 이름이 없으면 ex 필터에 걸리지 않는다.
- 타입은 `deck_type_ids`에 있는 값만 한국어 라벨로 보여 준다. 없는 타입은 만들지 않는다.
- 목록은 대표 카드 이미지만 요청한다. 없거나 일본판 주소면 '준비 중'이다.
- 두 덱 비교는 `/compare`다. 차이는 한국어 이름과 장수다. 검증 전 덱은 그 배지를 보여 준다.
- 장수 초안은 브라우저에만 저장된다. 공식 덱 코드가 아니고, `data/deck_codes.json`은 바꾸지 않는다.
- 슬로건은 '포켓몬 카드 게임의 시작', 영문은 Your First Deck, Your First Battle. 메인 문구는 '나의 첫 번째 덱을 찾아보세요.'
- No.101은 미확인이다. 카드 목록을 비우고 준비 중으로 보여 준다.
- 덱 화면은 DECK No., 한국어 대표 포켓몬, 데이터로 합산한 분류 장수, 기록된 카드의 이름 ×장수와 컬렉션 번호를 보여 준다. 덱 코드 복사는 verification_status가 verified이고 코드가 있을 때만 한다.
- 상세의 320px와 768px 확인은 `npm test`에 들어 있다. 검증 전 덱은 복사 버튼 없이 검증 라벨만 보여 주고, 복사 버튼이 있으면 높이는 44px 이상이다.
- 바닥글의 '포켓몬코리아와 무관한 비공식 팬 프로젝트입니다.'는 유지한다. 카드별 출처는 저장된 출처만 보여 주고, 오류와 한국판 사진 안내는 GitHub 이슈 템플릿으로 연결한다. 사진 업로드 칸은 없다.
- 일본 공식 링크는 출처 연결만 한다. 일본판 카드 이미지를 보여 주지 않는다.
- `name_ja`를 화면에 쓰지 않는다. 빌드는 `scripts/export_web_data.py`가 `ptcg101.public`으로 만든 JSON만 쓴다.
- `web/data/decks.json`과 `web/data/decks.csv`는 `python scripts/validate_dataset.py`가 만든 No.001~100 스냅샷이다. 사이트 번들은 그 파일을 그대로 읽지 않고, 빌드 때 현재 `data/`와 No.101을 다시 합친다.
- 019 시안의 덱 코드와 카테고리 장수를 샘플 확정값으로 넣지 않는다.
- 공유 미리보기의 글자 이미지는 `public/og/text.png`다. 카드 사진이 아니다. 한국판 카드 이미지가 없거나 일본판 주소면 이 글자 이미지를 쓴다.
- `public/robots.txt`와 `public/sitemap.xml`은 배포 도메인이 없어서 절대 주소를 비워 둔다. canonical도 두지 않는다. 도메인이 정해지면 빌드에 `VITE_SITE_ORIGIN=https://호스트`를 준다.
- 검색 라벨, 이미지 대체 텍스트, 복사 버튼 이름, 키보드 이동, 포커스, 글자 대비는 `docs/a11y.md`에 적는다.

```bash
cd web
npm install
npm test
npm run build
npm run dev
```
