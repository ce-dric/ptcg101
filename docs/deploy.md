# 배포

도메인은 정하지 않았다. 저장소를 공개로 바꾸지 않았고, GitHub Pages와 Cloudflare Pages 사이트도 만들지 않았다. CI는 검사만 한다. 덱 코드 발급 요청은 보내지 않는다.

확인일: 2026-11-30. 이 저장소 `ce-dric/ptcg101`의 `visibility`는 `private`다. Pages 설정 API는 이 작업의 토큰으로 403이라 기존 사이트 유무는 읽지 못했다.

## GitHub Pages

[GitHub 요금제](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)에서 GitHub Free 개인 계정의 Pages는 **공개 저장소**에만 있다. [사이트 만들기](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)도 Free 또는 Free for organizations이면 저장소가 public이어야 한다고 적는다.

비공개 저장소에서 Pages를 쓰려면 GitHub Pro, Team, Enterprise가 필요하다. 그 경우에도 사이트는 기본적으로 인터넷에 공개된다. 같은 문서가 비공개 저장소의 사이트도 공개될 수 있다고 경고한다. 사이트 접근을 저장소 읽기 권한으로 제한하는 비공개 게시는 조직의 GitHub Enterprise Cloud에서만 된다. [공개 범위 변경](https://docs.github.com/en/pages/getting-started-with-github-pages/changing-the-visibility-of-your-github-pages-site)

결론: 이 저장소를 공개로 두지 않는 한 GitHub Free에서는 Pages가 되지 않는다. 유료 플랜이면 비공개 저장소에서 사이트를 만들 수 있지만, 그 사이트는 공개 인터넷에 올라간다. 계정 플랜은 여기서 확인하지 못했다. 배포 워크플로는 넣지 않았다.

## Cloudflare Pages

[Git 연결 문서](https://developers.cloudflare.com/pages/get-started/git-integration/)는 비공개 GitHub 저장소도 연결할 수 있다고 한다. 기본 주소는 `*.pages.dev`이고, 접근 제한은 문서의 기본 연결에 없다. 이 작업에서는 Cloudflare 계정을 연결하지 않았다.

나중에 연결할 때의 빌드 값이다. 루트는 저장소 루트로 둔다. `web`만 루트로 두면 Python 내보내기가 `scripts/`를 찾지 못한다.

- 프로덕션 브랜치: `main`
- 빌드 명령: `python3 -m pip install -e ".[dev]" && cd web && npm ci && npm test && npm run build`
- 출력 디렉터리: `web/dist`
- Node: 22. 환경 변수 `NODE_VERSION=22`
- 베이스 경로: `/`. `VITE_BASE`를 비우면 이 값이다. 하위 경로에 올릴 때만 예를 들어 `/ptcg101/`처럼 준다.
- `web/public/_redirects`가 빌드 결과에 복사되어 주소 직접 입력을 `index.html`로 보낸다. GitHub Pages를 쓸 때는 빌드가 `404.html`도 만든다.
- 빌드 이미지에 Python 3.11 이상이 있어야 한다. 화면 JSON은 `scripts/export_web_data.py`가 만든다.

## CI

`.github/workflows/ci.yml`은 pull request와 `main` 푸시에서 돌아간다. 있는 것만 실행한다.

- `tests/`가 있으면 `pytest`
- `scripts/validate_dataset.py`가 있으면 데이터 검증
- `web/package.json`이 있으면 `npm test`와 `npm run build`

`generate_deck_codes.py`는 호출하지 않는다.
