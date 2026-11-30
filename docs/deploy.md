# 배포

사이트는 [https://ce-dric.github.io/ptcg101/](https://ce-dric.github.io/ptcg101/)이다. 저장소 `ce-dric/ptcg101`은 공개되어 있다. 사용자 도메인은 붙이지 않는다. `gh-pages` 브랜치의 수동 빌드는 지우지 않는다. 덱 코드 발급 요청은 보내지 않는다.

## GitHub Pages

프로젝트 사이트라 베이스 경로는 `/ptcg101/`이다. 소스는 GitHub Actions다. `main`에 푸시하거나 워크플로를 직접 실행하면 `.github/workflows/pages.yml`이 `web/`을 빌드해 Pages에 올린다.

- `VITE_BASE=/ptcg101/`
- `VITE_SITE_ORIGIN=https://ce-dric.github.io`
- 빌드 결과: `web/dist`
- 권한: `contents: read`, `pages: write`, `id-token: write`
- 아티팩트는 `actions/upload-pages-artifact`, 배포는 `actions/deploy-pages`

공유 이미지 주소는 `https://ce-dric.github.io/ptcg101/og/text.png`다. 사이트맵 주소도 같은 베이스를 붙인다. 파비콘은 `web/public/favicon.svg`이고, HTML은 `%BASE_URL%`로 하위 경로를 붙인다. 직접 연 덱 주소는 빌드가 만든 `404.html`과 `deck/<번호>/index.html`이 받는다.

이전에 GitHub Free는 공개 저장소에서만 Pages를 제공했다. 비공개 저장소의 Pages는 Pro 이상이 필요하고, 그 사이트도 기본적으로 공개된다. 그 제한은 저장소를 공개로 바꾸면서 사라졌다. Pages 설정 API로 소스를 Actions로 바꾼다. `build_type`은 `workflow`다.

## Cloudflare Pages

[Git 연결 문서](https://developers.cloudflare.com/pages/get-started/git-integration/)는 비공개 GitHub 저장소도 연결할 수 있다고 한다. 이 사이트는 그 경로를 쓰지 않는다. Cloudflare 계정은 연결하지 않았다.

나중에 연결할 때의 빌드 값이다. 루트는 저장소 루트로 둔다. `web`만 루트로 두면 Python 내보내기가 `scripts/`를 찾지 못한다.

- 프로덕션 브랜치: `main`
- 빌드 명령: `python3 -m pip install -e ".[dev]" && cd web && npm ci && npm test && npm run build`
- 출력 디렉터리: `web/dist`
- Node: 22. 환경 변수 `NODE_VERSION=22`
- 사용자 도메인에 올릴 때만 베이스를 `/`로 둔다. 지금 Pages 빌드는 `/ptcg101/`이다.
- `web/public/_redirects`가 빌드 결과에 복사되어 주소 직접 입력을 `index.html`로 보낸다. GitHub Pages 빌드는 `404.html`도 만든다.
- 빌드 이미지에 Python 3.11 이상이 있어야 한다. 화면 JSON은 `scripts/export_web_data.py`가 만든다.

## CI

`.github/workflows/ci.yml`은 pull request와 `main` 푸시에서 돌아간다. 있는 것만 실행한다.

- `tests/`가 있으면 `pytest`
- `scripts/validate_dataset.py`가 있으면 데이터 검증
- `web/package.json`이 있으면 `npm test`와 `npm run build`

`generate_deck_codes.py`는 호출하지 않는다. 배포 워크플로도 덱 코드를 발급하지 않는다.
