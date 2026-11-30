"""한국 공식 덱 코드.

코드는 공식 덱메이커 서버가 발급한다. 이 스크립트는 코드를 계산하거나
공식 서버에 덱을 등록하지 않는다. 조사 결론은 docs/deck-code.md 다.

재조회로 구성이 확인되기 전에는 저장 후보를 만들지 않는다.
확인 전에도 종료 코드는 2다. 코드를 넣었다는 뜻으로 0을 쓰지 않는다.
"""

from __future__ import annotations

import re
import sys

CODE_PATTERN = re.compile(r"^[0-9A-Za-z]{4}(?:-[0-9A-Za-z]{4}){3}$")
SEARCH_URL = "https://pokemoncard.co.kr/recipe/search?code="


def is_deck_code_shape(value: str) -> bool:
    """공식 화면이 발급 성공으로 보는 형식인지 본다."""
    return CODE_PATTERN.fullmatch(value) is not None


def same_stored_code(left: str, right: str) -> bool:
    """저장값은 대소문자를 바꾸지 않고 비교한다."""
    return left == right


def code_to_store(displayed: str | None, *, composition_matches: bool) -> str | None:
    """공식 화면의 표기와 60장 구성이 모두 맞을 때만 저장 후보를 돌려준다.

    조회 페이지가 대소문자를 접어 찾더라도, 여기 넣는 문자열은 화면이 보여 준
    표기 그대로여야 한다. 이 함수는 대소문자를 고치지 않는다.
    """
    if not composition_matches or displayed is None:
        return None
    if not is_deck_code_shape(displayed):
        return None
    return displayed


def main() -> int:
    print(
        "한국 덱 코드는 공식 서버만 발급한다. "
        "자동 등록은 하지 않았고, 확인된 코드는 없다. "
        "절차는 docs/deck-code.md 에 있다.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
