"""시리즈와 컬렉션 번호로 일본 쪽 구성과 한국 카드 DB를 연결한다.

화면에 쓰는 이름은 name_ko 뿐이다. name_ja 는 매핑 키로만 남긴다.
이미지가 없으면 준비 중이며, 일본판 이미지를 넣지 않는다.

매핑 로직은 이슈 #5에서 구현한다.
"""

from __future__ import annotations

import sys


def main() -> int:
    print(
        "match_cards.py 매핑 로직은 아직 없습니다. 이슈 #5에서 구현합니다.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
