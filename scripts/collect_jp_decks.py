"""일본 공식 No.001~100 덱 구성을 수집한다.

일본 공식 사이트에서는 덱 번호, 카드 구성, 장수, 컬렉션 번호만 가져온다.
카드 이미지 URL은 저장하지 않는다. name_ja는 이후 한국판 매핑에 쓰는 내부 키이며
화면에는 나오지 않는다. 한국어 카드명, 대표 포켓몬, 덱 코드는 여기서 채우지 않는다.

출처는 공식 페이지가 읽는 데이터 파일이다.
https://assets.pokemon-card.com/cdn/mcms/www/exmc/decks/list.json
각 덱 페이지(https://www.pokemon-card.com/ex/mc/list/019)의 덱 목록과 같은 내용이다.
"""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.request
from pathlib import Path

FEED_URL = "https://assets.pokemon-card.com/cdn/mcms/www/exmc/decks/list.json"
DECK_PAGE = "https://www.pokemon-card.com/ex/mc/list/{deck_no}"
USER_AGENT = "ptcg101-research/0.1 (unofficial fan project; +https://github.com/ce-dric/ptcg101)"
REQUEST_INTERVAL_SECONDS = 1.1

# 카드면에서 읽은 컬렉션 번호의 분모. 001, 085(일반/Alumi), 562, 643(일반/Alumi),
# 651, 742, 743, 750, 765에서 모두 742였고, 분자는 공식 카드 ID의 숫자와 같았다.
# 기본 에너지에는 컬렉션 번호가 없다.
COLLECTION_DENOMINATOR = 742
ENERGY_CODES = ("DAR", "FIG", "FIR", "GRA", "LIG", "MET", "PSY", "WAT")
SERIES = "MC"
MOCK_DECK_CODE = "i5gN-4zgN-7UdU-lpVO"
FORBIDDEN_TEXT = (
    "assets.pokemon-card.com",
    "pokemon-card.com/cdn",
    MOCK_DECK_CODE,
)

_NUMBERED = re.compile(r"^MC_(\d+)_([A-Za-z0-9]+)$")
_ENERGY = re.compile(r"^MC_([A-Z]+)_([A-Za-z0-9]+)$")
_CARD_NUMBERED = re.compile(r"^MC-(\d{3})(?:-([A-Za-z0-9]+))?$")
_CARD_ENERGY = re.compile(rf"^MC-({'|'.join(ENERGY_CODES)})(?:-([A-Za-z0-9]+))?$")
_KANA = re.compile(r"[\u3040-\u30ff]")
_HANGUL = re.compile(r"[가-힣]")
_KOREAN_CATEGORIES = {"포켓몬", "트레이너스", "에너지"}
_IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif")


def card_id_from_official(official_id: str) -> str:
    """공식 ID(MC_562_Normal)를 데이터 키(MC-562, MC-085-Alumi)로 바꾼다."""
    numbered = _NUMBERED.fullmatch(official_id)
    if numbered:
        number = int(numbered.group(1))
        variant = numbered.group(2)
        base = f"MC-{number:03d}"
        return base if variant == "Normal" else f"{base}-{variant}"
    energy = _ENERGY.fullmatch(official_id)
    if energy and energy.group(1) in ENERGY_CODES:
        code, variant = energy.group(1), energy.group(2)
        base = f"MC-{code}"
        return base if variant == "Normal" else f"{base}-{variant}"
    raise ValueError(f"알 수 없는 공식 카드 ID: {official_id}")


def collection_no_for(card_id: str) -> str | None:
    numbered = _CARD_NUMBERED.fullmatch(card_id)
    if numbered:
        return f"{numbered.group(1)}/{COLLECTION_DENOMINATOR}"
    if _CARD_ENERGY.fullmatch(card_id):
        return None
    raise ValueError(f"컬렉션 번호를 정할 수 없는 card_id: {card_id}")


def category_for(card_id: str) -> str | None:
    """공식 피드에 분류 필드가 없다. 기본 에너지 ID만 energy로 둔다."""
    if _CARD_ENERGY.fullmatch(card_id):
        return "energy"
    if _CARD_NUMBERED.fullmatch(card_id):
        return None
    raise ValueError(f"분류를 정할 수 없는 card_id: {card_id}")


def blank_card(card_id: str, name_ja: str) -> dict:
    return {
        "card_id": card_id,
        "collection_no": collection_no_for(card_id),
        "name_ko": None,
        "name_ja": name_ja,
        "category": category_for(card_id),
        "image_url": None,
        "image_source": None,
        "image_permission": "pending",
    }


def _unique_keep_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            ordered.append(value)
    return ordered


def transform_feed(raw: list[dict]) -> tuple[list[dict], list[dict], list[dict], dict]:
    """공식 덱 피드를 스키마 형태의 JSON 객체로 바꾼다. 이미지 URL은 버린다."""
    if not isinstance(raw, list):
        raise TypeError("공식 덱 피드는 배열이어야 한다.")

    cards_by_id: dict[str, dict] = {}
    decks: list[dict] = []
    deck_cards: list[dict] = []
    meta_decks: list[dict] = []
    seen_decks: set[str] = set()

    for entry in raw:
        deck_no = str(entry["id"])
        deck_num = int(entry["deckNum"])
        if deck_no != f"{deck_num:03d}":
            raise ValueError(f"덱 번호가 맞지 않다: id={deck_no} deckNum={deck_num}")
        if deck_no in seen_decks:
            raise ValueError(f"덱 번호가 중복이다: {deck_no}")
        seen_decks.add(deck_no)

        quantities: dict[str, int] = {}
        order: list[str] = []
        for row in entry["cards"]:
            official_id = row["card"]["id"]
            name_ja = row["card"]["name"]
            count = int(row["count"])
            if count <= 0:
                raise ValueError(f"{deck_no} {official_id} 장수가 0 이하이다: {count}")
            card_id = card_id_from_official(official_id)
            card = blank_card(card_id, name_ja)
            existing = cards_by_id.get(card_id)
            if existing is None:
                cards_by_id[card_id] = card
            elif existing["name_ja"] != name_ja:
                raise ValueError(
                    f"{card_id} 일본어 이름이 서로 다르다: {existing['name_ja']} / {name_ja}"
                )
            if card_id not in quantities:
                order.append(card_id)
                quantities[card_id] = count
            else:
                quantities[card_id] += count
        rows = [{"card_id": card_id, "quantity": quantities[card_id]} for card_id in order]
        total = sum(item["quantity"] for item in rows)
        if total != 60:
            raise ValueError(f"{deck_no} 합계가 60장이 아니다: {total}")

        decks.append(
            {
                "deck_no": deck_no,
                "series": SERIES,
                "featured_pokemon": [],
                "total_cards": total,
                "kr_deck_code": None,
                "jp_source": DECK_PAGE.format(deck_no=deck_no),
                "verification_status": "pending",
            }
        )
        deck_cards.append({"deck_no": deck_no, "cards": rows})
        main_ids = [card_id_from_official(card["id"]) for card in entry.get("mainCards") or []]
        type_ids = [item["id"] for item in entry.get("deckType") or [] if item.get("id")]
        meta_decks.append(
            {
                "deck_no": deck_no,
                "main_card_ids": _unique_keep_order(main_ids),
                "deck_type_ids": _unique_keep_order(type_ids),
            }
        )

    expected = {f"{number:03d}" for number in range(1, 101)}
    missing = sorted(expected - seen_decks)
    extra = sorted(seen_decks - expected)
    if missing or extra:
        raise ValueError(f"덱 번호 범위가 001~100이 아니다. 없음={missing} 추가={extra}")

    decks.sort(key=lambda item: item["deck_no"])
    deck_cards.sort(key=lambda item: item["deck_no"])
    meta_decks.sort(key=lambda item: item["deck_no"])
    cards = sorted(cards_by_id.values(), key=lambda item: item["card_id"])
    meta = {
        "jp_feed_url": FEED_URL,
        "collection_denominator": COLLECTION_DENOMINATOR,
        "decks": meta_decks,
    }
    validate_dataset(decks, cards, deck_cards)
    return decks, cards, deck_cards, meta


def require_korean_name(value: str, label: str) -> None:
    """화면용 이름에 한글이 있고 가나가 없는지 본다."""
    if not value or value != value.strip() or _KANA.search(value) or not _HANGUL.search(value):
        raise ValueError(f"{label} 이름은 한국어여야 한다.")


def _japanese_image_text(value: str) -> bool:
    lowered = value.lower()
    return "pokemon-card.com" in lowered or "pokecahack.com" in lowered


def _image_file_url(value: str) -> bool:
    path = value.lower().split("?", 1)[0]
    return path.endswith(_IMAGE_SUFFIXES)


def validate_dataset(decks: list[dict], cards: list[dict], deck_cards: list[dict]) -> None:
    """화면으로 새면 안 되는 값과 장수 조건을 검사한다."""
    card_ids = [card["card_id"] for card in cards]
    if len(card_ids) != len(set(card_ids)):
        raise ValueError("card_id가 중복이다.")
    known = set(card_ids)
    deck_nos = [deck["deck_no"] for deck in decks]
    if deck_nos != [f"{number:03d}" for number in range(1, 101)]:
        raise ValueError("decks.json 덱 번호가 001~100 순서가 아니다.")
    by_deck = {item["deck_no"]: item for item in deck_cards}
    if set(by_deck) != set(deck_nos):
        raise ValueError("deck_cards.json 덱 번호가 decks.json과 다르다.")

    for deck in decks:
        if deck["series"] != SERIES:
            raise ValueError(f"{deck['deck_no']} series가 MC가 아니다.")
        for name in deck["featured_pokemon"]:
            require_korean_name(name, deck["deck_no"])
        if deck["kr_deck_code"] is not None:
            raise ValueError(f"{deck['deck_no']} 덱 코드는 아직 검증 전이라 비워야 한다.")
        if deck["verification_status"] != "pending":
            raise ValueError(f"{deck['deck_no']} verification_status는 pending이어야 한다.")
        if deck["total_cards"] != 60:
            raise ValueError(f"{deck['deck_no']} total_cards가 60이 아니다.")
        rows = by_deck[deck["deck_no"]]["cards"]
        if sum(row["quantity"] for row in rows) != 60:
            raise ValueError(f"{deck['deck_no']} 카드 장수 합이 60이 아니다.")
        for row in rows:
            if row["card_id"] not in known:
                raise ValueError(f"{deck['deck_no']}에 없는 카드 {row['card_id']}")
            if row["quantity"] <= 0:
                raise ValueError(f"{deck['deck_no']} {row['card_id']} 장수가 잘못되었다.")

    for card in cards:
        if card["name_ko"] is not None:
            require_korean_name(card["name_ko"], card["card_id"])
        if not card["name_ja"]:
            raise ValueError(f"{card['card_id']} name_ja가 없다.")
        if card["image_url"] is not None or card["image_permission"] != "pending":
            raise ValueError(f"{card['card_id']} 이미지 주소는 이용 허락 전이라 비운다.")
        source = card["image_source"] or ""
        if source and (_japanese_image_text(source) or _image_file_url(source)):
            raise ValueError(f"{card['card_id']}에 일본판 이미지 주소를 넣으면 안 된다.")
        if card["collection_no"] != collection_no_for(card["card_id"]):
            raise ValueError(f"{card['card_id']} collection_no가 규칙과 다르다.")
        expected_category = category_for(card["card_id"])
        category = card["category"]
        if expected_category == "energy":
            if category != "energy":
                raise ValueError(f"{card['card_id']} 기본 에너지 category는 energy여야 한다.")
        elif category not in (None, *_KOREAN_CATEGORIES):
            raise ValueError(f"{card['card_id']} category가 규칙과 다르다.")

    blob = json.dumps(
        {"decks": decks, "cards": cards, "deck_cards": deck_cards},
        ensure_ascii=False,
    )
    for snippet in FORBIDDEN_TEXT:
        if snippet in blob:
            raise ValueError(f"데이터에 들어가면 안 되는 문자열이 있다: {snippet}")


def preserve_korean_fields(
    cards: list[dict],
    decks: list[dict],
    deck_cards: list[dict],
    out: Path,
) -> None:
    """다시 수집할 때 이미 확인한 한국어 이름과 출처를 유지한다.

    이미지 파일 주소는 유지하지 않는다. name_ja가 바뀌면 이전 한국어 이름은 버린다.
    """
    cards_path = out / "cards.json"
    if not cards_path.exists():
        return
    previous = {
        item["card_id"]: item
        for item in json.loads(cards_path.read_text(encoding="utf-8"))
    }
    for card in cards:
        old = previous.get(card["card_id"])
        if not old or old.get("name_ja") != card.get("name_ja"):
            continue
        name = old.get("name_ko")
        if not isinstance(name, str):
            continue
        require_korean_name(name, card["card_id"])
        card["name_ko"] = name
        source = old.get("image_source")
        if isinstance(source, str) and source.startswith("https://pokemoncard.co.kr/cards/detail/"):
            if not _japanese_image_text(source) and not _image_file_url(source):
                card["image_source"] = source
        if card["category"] is None and old.get("category") in _KOREAN_CATEGORIES:
            card["category"] = old["category"]

    decks_path = out / "decks.json"
    if not decks_path.exists():
        return
    previous_decks = {
        item["deck_no"]: item
        for item in json.loads(decks_path.read_text(encoding="utf-8"))
    }
    names_by_id = {card["card_id"]: card.get("name_ko") for card in cards}
    for deck in decks:
        old = previous_decks.get(deck["deck_no"])
        if not old:
            continue
        group = next(item for item in deck_cards if item["deck_no"] == deck["deck_no"])
        known = {names_by_id.get(row["card_id"]) for row in group["cards"]}
        featured = old.get("featured_pokemon") or []
        if featured and all(name in known for name in featured):
            deck["featured_pokemon"] = list(featured)


def dump_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def fetch_feed(url: str = FEED_URL) -> list[dict]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.load(response)
    if not isinstance(payload, list):
        raise TypeError("공식 덱 피드 응답이 배열이 아니다.")
    return payload


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", "replace")


def parse_deck_html(html: str) -> list[tuple[str, int, str]]:
    """덱 페이지의 덱 목록에서 (공식 카드 ID, 장수, 일본어 이름)을 읽는다."""
    section = re.search(r'<section id="deck"[\s\S]*?</section>', html)
    if section is None:
        raise ValueError("덱 목록 section#deck 이 없다.")
    items = re.findall(r'<li class="detail_deck_item">[\s\S]*?</li>', section.group(0))
    parsed: list[tuple[str, int, str]] = []
    for item in items:
        source = re.search(r'src="([^"]+)"', item)
        count = re.search(r'detail_deck_item_number">\s*(\d+)枚', item)
        name = re.search(r'alt="([^"]*)"', item)
        if not source or not count or not name:
            raise ValueError("덱 카드 항목을 해석하지 못했다.")
        official = re.search(r"(MC_[A-Za-z0-9_]+)\.png", source.group(1))
        if official is None:
            raise ValueError(f"카드 ID를 찾지 못했다: {source.group(1)}")
        parsed.append((official.group(1), int(count.group(1)), name.group(1)))
    return parsed


def html_rows_as_deck_cards(rows: list[tuple[str, int, str]]) -> list[dict]:
    merged: dict[str, int] = {}
    order: list[str] = []
    for official_id, count, _name in rows:
        card_id = card_id_from_official(official_id)
        if card_id not in merged:
            order.append(card_id)
            merged[card_id] = 0
        merged[card_id] += count
    return [{"card_id": card_id, "quantity": merged[card_id]} for card_id in order]


def crosscheck_html(deck_nos: list[str], deck_cards: list[dict]) -> None:
    """지정한 덱 페이지 HTML과 피드 결과가 같은지 본다. 요청 사이에 쉰다."""
    by_deck = {item["deck_no"]: item["cards"] for item in deck_cards}
    for index, deck_no in enumerate(deck_nos):
        if index:
            time.sleep(REQUEST_INTERVAL_SECONDS)
        html = fetch_text(DECK_PAGE.format(deck_no=deck_no))
        parsed = html_rows_as_deck_cards(parse_deck_html(html))
        if parsed != by_deck[deck_no]:
            raise ValueError(f"{deck_no} HTML 덱 목록이 피드와 다르다.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="일본 공식 No.001~100 덱 구성을 수집한다.")
    parser.add_argument(
        "--input",
        type=Path,
        help="이미 받아 둔 list.json. 없으면 공식 피드 URL에서 한 번 받는다.",
    )
    parser.add_argument("--out", type=Path, default=Path("data"))
    parser.add_argument("--meta-out", type=Path, default=Path("data/jp"))
    parser.add_argument(
        "--check-html",
        nargs="*",
        default=None,
        help="덱 번호 HTML과 결과를 대조한다. 번호를 생략하면 001 019 064 100.",
    )
    args = parser.parse_args(argv)
    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
    else:
        raw = fetch_feed()
    decks, cards, deck_cards, meta = transform_feed(raw)
    preserve_korean_fields(cards, decks, deck_cards, args.out)
    validate_dataset(decks, cards, deck_cards)
    if args.check_html is not None:
        deck_nos = args.check_html or ["001", "019", "064", "100"]
        crosscheck_html(deck_nos, deck_cards)
        print("HTML 대조 일치:", ", ".join(deck_nos))
    dump_json(args.out / "decks.json", decks)
    dump_json(args.out / "cards.json", cards)
    dump_json(args.out / "deck_cards.json", deck_cards)
    dump_json(args.meta_out / "deck_meta.json", meta)
    energy = sum(1 for card in cards if card["category"] == "energy")
    print(
        f"덱 {len(decks)}개, 카드 {len(cards)}종, 기본 에너지 {energy}종, "
        f"덱별 {decks[0]['total_cards']}장"
    )


if __name__ == "__main__":
    main()
