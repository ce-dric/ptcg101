"""한국 공식 카드 DB 상세 페이지에서 카드명과 이미지 주소를 읽는다.

이미지 파일은 저장하지 않는다. 주소만 남긴다.
"""

from __future__ import annotations

import re
import time
import urllib.request

USER_AGENT = (
    "ptcg101-research/0.1 (unofficial fan project; +https://github.com/ce-dric/ptcg101)"
)
REQUEST_INTERVAL_SECONDS = 1.1
ORIGIN = "https://pokemoncard.co.kr"
DETAIL_URL = ORIGIN + "/cards/detail/{card_num}"
SET_NAME = "스타트 덱 100 배틀컬렉션"

_TITLE = re.compile(r'class="card-hp title">\s*([^<]+?)\s*<')
_NUMBER = re.compile(r'class="p_num">\s*([^<]+?)\s*<')
_IMAGE = re.compile(r'<img src="([^"]+)" class="feature_image">')
_KIND = re.compile(r'class="pokemon-info">\s*([^<]+?)\s*<')
_ILLUSTRATOR = re.compile(
    r'class="illustrator">(?:일러스트)?(?:<br\s*/?>)?\s*([^<]+?)\s*</p>',
    re.I,
)
_GOODS = re.compile(r'class="search_href">\s*([^<]+?)\s*<')


def page_url(card_num: str) -> str:
    return DETAIL_URL.format(card_num=card_num)


def absolute_image_url(src: str) -> str:
    """상세 페이지의 이미지 주소를 절대 주소로 만든다. 일본 공식 호스트는 거절한다."""
    path = src.strip()
    if path.startswith("//"):
        path = "https:" + path
    if path.startswith("/"):
        path = ORIGIN + path
    lowered = path.lower()
    if "pokemon-card.com" in lowered or not lowered.startswith(ORIGIN + "/"):
        raise ValueError(f"한국 공식 카드 DB 이미지가 아니다: {src}")
    return path


def parse_detail_html(html: str) -> dict:
    """카드 상세 HTML에서 한국 카드명, 번호, 일러스트레이터, 이미지 주소를 읽는다."""
    title = _TITLE.search(html)
    number = _NUMBER.search(html)
    image = _IMAGE.search(html)
    kind = _KIND.search(html)
    goods = _GOODS.search(html)
    if not (title and number and image and kind and goods):
        raise ValueError("한국 카드 상세 페이지에서 필요한 항목을 찾지 못했다.")
    illustrator = _ILLUSTRATOR.search(html)
    collection = re.sub(r"\s+", "", number.group(1))
    return {
        "name_ko": title.group(1).strip(),
        "collection_no": collection,
        "illustrator": illustrator.group(1).strip() if illustrator else None,
        "kind": re.sub(r"\s+", " ", kind.group(1)).strip(),
        "goods": goods.group(1).strip(),
        "image_url": absolute_image_url(image.group(1)),
    }


def fetch_detail(card_num: str, opener: urllib.request.OpenerDirector | None = None) -> str:
    """카드 상세 HTML을 한 번 받는다. 호출하는 쪽에서 요청 간격을 둔다."""
    request = urllib.request.Request(
        page_url(card_num),
        headers={
            "User-Agent": USER_AGENT,
            "Referer": ORIGIN + "/cards",
        },
    )
    client = opener or urllib.request.build_opener()
    with client.open(request, timeout=40) as response:
        return response.read().decode("utf-8", "replace")


def pause(previous: float) -> float:
    """이전 요청 시각을 받아, 1.1초가 지났으면 지금 시각을 돌려준다."""
    wait = REQUEST_INTERVAL_SECONDS - (time.monotonic() - previous)
    if wait > 0:
        time.sleep(wait)
    return time.monotonic()


def main() -> int:
    """상세 페이지 파서만 제공한다. 세트 전체 수집은 이슈 #5에서 이어 간다."""
    print("한국 카드 상세 파서가 준비되었습니다. 세트 전체 수집은 이슈 #5에서 이어 갑니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
