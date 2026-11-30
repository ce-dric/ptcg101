"""한국 공식 덱메이커에서 덱 코드를 만들고 재조회 결과를 기록한다.

허용된 범위 안에서만 자동화한다. 재조회 검증 전에는 kr_deck_code 를 넣지 않고
verification_status 는 pending 으로 둔다. 시안 예시 코드는 확정값이 아니다.

생성 로직은 이슈 #4에서 구현한다.
"""

from __future__ import annotations

import sys


def main() -> int:
    print(
        "generate_deck_codes.py 생성 로직은 아직 없습니다. 이슈 #4에서 구현합니다.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
