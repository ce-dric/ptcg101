"""한국 공식 카드 DB에서 한국어 카드명과 한국판 이미지 URL을 수집한다.

이미지는 URL, 출처, image_permission 만 기록하고 파일은 저장하지 않는다.
한국판 이미지가 없으면 URL을 비우고 화면에는 준비 중으로 둔다.
일본판 이미지로 대체하지 않는다.

수집 로직은 이슈 #3에서 구현한다.
"""

from __future__ import annotations

import sys


def main() -> int:
    print(
        "collect_kr_cards.py 수집 로직은 아직 없습니다. 이슈 #3에서 구현합니다.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
