"""No.019 카드를 한국 공식 카드 DB의 한국어 이름과 연결한다.

일본 공식 사이트의 컬렉션 번호, 한국 상세 페이지의 일러스트레이터, 제품명이
모두 같을 때만 이름을 넣는다. 번호가 다른 카드는 넣지 않는다.
이미지 파일 주소는 저장하지 않는다. 이용 허락이 pending이면 화면 이미지는 준비 중이다.
일본판 이미지로 대체하지 않는다. name_ja는 바꾸지 않으며 화면 데이터에 넣지 않는다.
"""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.request
from pathlib import Path

import collect_jp_decks as jp

ORIGIN = "https://pokemoncard.co.kr"
SET_NAME = "MEGA 「스타트 덱 100 배틀컬렉션」"
USER_AGENT = jp.USER_AGENT
REQUEST_INTERVAL_SECONDS = 1.1

# 2026-11-30 한국 공식 카드 DB 상세와 대조한 No.019 결과.
# card_id, 상세 번호, 한국어 이름, 일러스트레이터.
# 상세 번호는 BS2026001 + 컬렉션 번호 세 자리다.
VERIFIED_POKEMON = (
    ("MC-285", "BS2026001285", "삐삐", "satoma"),
    ("MC-286", "BS2026001286", "픽시", "satoma"),
    ("MC-303", "BS2026001303", "블루", "Gapao"),
    ("MC-304", "BS2026001304", "그랑블루", "Ryuta Fuse"),
    ("MC-317", "BS2026001317", "크레세리아", "matazo"),
    ("MC-333", "BS2026001333", "나룸퍼프", "Saya Tsuruta"),
    ("MC-334", "BS2026001334", "나루림", "Natsumi Yoshida"),
    ("MC-336", "BS2026001336", "춤추새", "saino misaki"),
    ("MC-342", "BS2026001342", "카푸나비나", "Natsumi Yoshida"),
    ("MC-353", "BS2026001353", "우렁찬꼬리 ex", "akagi"),
    ("MC-561", "BS2026001561", "럭키", "HYOGONOSUKE"),
    ("MC-562", "BS2026001562", "해피너스 ex", "Iwamoto05"),
    ("MC-584", "BS2026001584", "에나비", "Atsuko Nishida"),
    ("MC-601", "BS2026001601", "다부니", "Saya Tsuruta"),
    ("MC-750-YWG135N", "BS2026001750", "나루림", "Yoshimoto Yoshimon"),
)
ENERGY_CARD_ID = "MC-PSY"
ENERGY_CARD_NUM = "BS2026001771"
ENERGY_NAME = "기본 초 에너지"
FEATURED_019 = ("우렁찬꼬리 ex", "해피너스 ex")


def detail_id(collection_no: str) -> str:
    """한국 카드 DB에서 이 제품의 번호 있는 카드가 쓰던 상세 번호."""
    numerator = collection_no.split("/", 1)[0]
    if not re.fullmatch(r"\d{3}", numerator):
        raise ValueError(f"컬렉션 번호 분자가 세 자리가 아니다: {collection_no}")
    return "BS2026001" + numerator


def page_url(card_num: str) -> str:
    return f"{ORIGIN}/cards/detail/{card_num}"


def parse_detail(html: str) -> dict[str, str | None]:
    """한국 카드 상세 HTML에서 이름, 번호, 일러스트, 제품, 이미지를 읽는다."""

    def grab(pattern: str) -> str | None:
        found = re.search(pattern, html)
        if found is None:
            return None
        return re.sub(r"\s+", " ", found.group(1)).strip()

    image = re.search(
        r'<img[^>]*class="feature_image"[^>]*src="([^"]+)"'
        r'|<img[^>]*src="([^"]+)"[^>]*class="feature_image"',
        html,
    )
    image_url = None
    if image is not None:
        image_url = image.group(1) or image.group(2)
    return {
        "name_ko": grab(r'class="card-hp title">([^<]+)'),
        "collection_no": grab(r'class="p_num">\s*([^<]+)'),
        "kind": grab(r'class="pokemon-info">\s*([^<]+)'),
        "illustrator": grab(r'class="illustrator">\s*일러스트\s*<br\s*/?>\s*([^<]+)'),
        "goods": grab(r'class="search_href">([^<]+)'),
        "image_url": image_url,
    }


def category_from_kind(kind: str | None) -> str | None:
    text = kind or ""
    if any(label in text for label in ("포켓몬의 도구", "아이템", "서포트", "스타디움")):
        return "트레이너스"
    if "에너지" in text:
        return "에너지"
    if "포켓몬" in text:
        return "포켓몬"
    return None


def is_japanese_image(url: str | None) -> bool:
    if not url:
        return False
    lowered = url.lower()
    return "pokemon-card.com" in lowered or "pokecahack.com" in lowered


def same_numbered_card(expected: dict[str, str], parsed: dict[str, str | None]) -> bool:
    """번호, 일러스트레이터, 제품명, 한국어 이름이 모두 같으면 같은 카드다."""
    if parsed.get("collection_no") != expected["collection_no"]:
        return False
    if SET_NAME not in (parsed.get("goods") or ""):
        return False
    illustrator = parsed.get("illustrator") or ""
    if illustrator.casefold() != expected["illustrator"].casefold():
        return False
    if parsed.get("name_ko") != expected["name_ko"]:
        return False
    if category_from_kind(parsed.get("kind")) != "포켓몬":
        return False
    if is_japanese_image(parsed.get("image_url")):
        return False
    return True


def same_basic_psychic(parsed: dict[str, str | None]) -> bool:
    """기본 초 에너지는 분수 번호가 없고 카드면에 PSY가 있다."""
    if parsed.get("collection_no") != "PSY":
        return False
    if parsed.get("name_ko") != ENERGY_NAME:
        return False
    if "기본 에너지" not in (parsed.get("kind") or ""):
        return False
    if parsed.get("illustrator"):
        return False
    if SET_NAME not in (parsed.get("goods") or ""):
        return False
    return not is_japanese_image(parsed.get("image_url"))


def _expected_pokemon(card_id: str, card_num: str, name: str, illustrator: str) -> dict[str, str]:
    collection_no = jp.collection_no_for(card_id)
    if collection_no is None or card_num != detail_id(collection_no):
        raise ValueError(f"{card_id} 상세 번호가 컬렉션 번호와 맞지 않는다.")
    return {
        "card_id": card_id,
        "card_num": card_num,
        "name_ko": name,
        "illustrator": illustrator,
        "collection_no": collection_no,
    }


def apply_019(cards: list[dict], decks: list[dict]) -> None:
    """검증된 No.019 카드만 갱신한다. 이미지 파일 주소는 넣지 않는다."""
    by_id = {card["card_id"]: card for card in cards}
    for card_id, card_num, name, illustrator in VERIFIED_POKEMON:
        expected = _expected_pokemon(card_id, card_num, name, illustrator)
        card = by_id[card_id]
        if card["collection_no"] != expected["collection_no"]:
            raise ValueError(f"{card_id} 컬렉션 번호가 검증 기록과 다르다.")
        jp.require_korean_name(name, card_id)
        card["name_ko"] = name
        card["category"] = "포켓몬"
        card["image_url"] = None
        card["image_source"] = page_url(card_num)
        card["image_permission"] = "pending"

    energy = by_id[ENERGY_CARD_ID]
    if energy["collection_no"] is not None or energy["category"] != "energy":
        raise ValueError("MC-PSY는 분수 번호가 없는 기본 에너지여야 한다.")
    jp.require_korean_name(ENERGY_NAME, ENERGY_CARD_ID)
    energy["name_ko"] = ENERGY_NAME
    energy["image_url"] = None
    energy["image_source"] = page_url(ENERGY_CARD_NUM)
    energy["image_permission"] = "pending"

    for deck in decks:
        if deck["deck_no"] != "019":
            continue
        deck["featured_pokemon"] = list(FEATURED_019)
        deck["kr_deck_code"] = None
        deck["verification_status"] = "pending"
        return
    raise ValueError("덱 019가 없다.")


def fetch_detail(card_num: str) -> str:
    request = urllib.request.Request(
        page_url(card_num),
        headers={"User-Agent": USER_AGENT, "Referer": ORIGIN + "/cards"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", "replace")


def check_live_pages() -> None:
    """상세 페이지를 다시 읽어 검증 기록과 같은지 본다. 요청 사이에 쉰다."""
    records = [
        _expected_pokemon(card_id, card_num, name, illustrator)
        for card_id, card_num, name, illustrator in VERIFIED_POKEMON
    ]
    for index, expected in enumerate(records):
        if index:
            time.sleep(REQUEST_INTERVAL_SECONDS)
        parsed = parse_detail(fetch_detail(expected["card_num"]))
        if not same_numbered_card(expected, parsed):
            raise ValueError(f"{expected['card_id']} 상세 페이지가 검증 기록과 다르다.")
    time.sleep(REQUEST_INTERVAL_SECONDS)
    parsed_energy = parse_detail(fetch_detail(ENERGY_CARD_NUM))
    if not same_basic_psychic(parsed_energy):
        raise ValueError("기본 초 에너지 상세 페이지가 검증 기록과 다르다.")


def _load(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise TypeError(f"{path}는 배열이어야 한다.")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="No.019 한국 카드 이름을 데이터에 반영한다.")
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument(
        "--write",
        action="store_true",
        help="cards.json과 decks.json에 반영한다. 없으면 검증 기록만 출력한다.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="한국 카드 DB 상세를 다시 읽어 검증 기록과 대조한다.",
    )
    args = parser.parse_args(argv)
    if args.check:
        check_live_pages()
        print("한국 카드 DB 상세와 검증 기록이 같다.")
    cards = _load(args.data_dir / "cards.json")
    decks = _load(args.data_dir / "decks.json")
    apply_019(cards, decks)
    if args.write:
        jp.dump_json(args.data_dir / "cards.json", cards)
        jp.dump_json(args.data_dir / "decks.json", decks)
    named = [card for card in cards if card.get("name_ko")]
    print(f"한국어 이름 {len(named)}종. 이미지 주소는 비워 둔다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
