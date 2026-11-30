"""일본 공식 컬렉션 번호와 한국 공식 카드를 맞춘다.

번호만 같으면 받아들이지 않는다. 일러스트레이터가 다르면 다른 카드다.
맞는 카드는 한국어 이름과 한국 상세 페이지 주소만 저장한다.
이미지 이용 허락이 pending이면 image_url은 비우고 화면에는 준비 중을 쓴다.
일본 카드 이미지 주소는 넣지 않는다. name_ja는 화면 데이터에 넣지 않는다.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import collect_kr_cards as kr

PREPARING = "준비 중"
BASIC_PSYCHIC_NAME = "기본 초 에너지"
_KANA = re.compile(r"[\u3040-\u30ff]")
_HANGUL = re.compile(r"[\uac00-\ud7a3]")

# 2026-11-30 일본 공식 카드 검색 상세와 한국 공식 카드 DB 상세를 대조한 No.019 결과.
# 번호와 일러스트레이터가 같은 카드만 적는다. 트레이너스 11종은 번호가 같아도
# 일러스트가 달라 여기 넣지 않는다.
VERIFIED_019 = (
    {
        "card_id": "MC-285",
        "jp_illustrator": "satoma",
        "card_num": "BS2026001285",
        "name_ko": "삐삐",
    },
    {
        "card_id": "MC-286",
        "jp_illustrator": "satoma",
        "card_num": "BS2026001286",
        "name_ko": "픽시",
    },
    {
        "card_id": "MC-303",
        "jp_illustrator": "Gapao",
        "card_num": "BS2026001303",
        "name_ko": "블루",
    },
    {
        "card_id": "MC-304",
        "jp_illustrator": "Ryuta Fuse",
        "card_num": "BS2026001304",
        "name_ko": "그랑블루",
    },
    {
        "card_id": "MC-317",
        "jp_illustrator": "matazo",
        "card_num": "BS2026001317",
        "name_ko": "크레세리아",
    },
    {
        "card_id": "MC-333",
        "jp_illustrator": "Saya Tsuruta",
        "card_num": "BS2026001333",
        "name_ko": "나룸퍼프",
    },
    {
        "card_id": "MC-334",
        "jp_illustrator": "Natsumi Yoshida",
        "card_num": "BS2026001334",
        "name_ko": "나루림",
    },
    {
        "card_id": "MC-336",
        "jp_illustrator": "saino misaki",
        "card_num": "BS2026001336",
        "name_ko": "춤추새",
    },
    {
        "card_id": "MC-342",
        "jp_illustrator": "Natsumi Yoshida",
        "card_num": "BS2026001342",
        "name_ko": "카푸나비나",
    },
    {
        "card_id": "MC-353",
        "jp_illustrator": "akagi",
        "card_num": "BS2026001353",
        "name_ko": "우렁찬꼬리 ex",
    },
    {
        "card_id": "MC-561",
        "jp_illustrator": "HYOGONOSUKE",
        "card_num": "BS2026001561",
        "name_ko": "럭키",
    },
    {
        "card_id": "MC-562",
        "jp_illustrator": "Iwamoto05",
        "card_num": "BS2026001562",
        "name_ko": "해피너스 ex",
    },
    {
        "card_id": "MC-584",
        "jp_illustrator": "Atsuko Nishida",
        "card_num": "BS2026001584",
        "name_ko": "에나비",
    },
    {
        "card_id": "MC-601",
        "jp_illustrator": "Saya Tsuruta",
        "card_num": "BS2026001601",
        "name_ko": "다부니",
    },
    {
        "card_id": "MC-750-YWG135N",
        "jp_illustrator": "Yoshimoto Yoshimon",
        "card_num": "BS2026001750",
        "name_ko": "나루림",
    },
)

FEATURED_019 = ("우렁찬꼬리 ex", "해피너스 ex")


def _same_text(left: str | None, right: str | None) -> bool:
    if not left or not right:
        return False
    return left.strip().casefold() == right.strip().casefold()


def same_card(
    *,
    jp_collection_no: str | None,
    jp_illustrator: str | None,
    kr_card: dict,
) -> bool:
    """번호, 일러스트레이터, 제품명이 모두 같으면 같은 카드다."""
    if not jp_collection_no or kr_card.get("collection_no") != jp_collection_no:
        return False
    if kr.SET_NAME not in (kr_card.get("goods") or ""):
        return False
    return _same_text(jp_illustrator, kr_card.get("illustrator"))


def same_basic_psychic_energy(kr_card: dict) -> bool:
    """기본 초 에너지는 분수 번호가 없고 카드면에 PSY가 있다."""
    if kr_card.get("collection_no") != "PSY":
        return False
    if kr_card.get("name_ko") != BASIC_PSYCHIC_NAME:
        return False
    if "기본 에너지" not in (kr_card.get("kind") or ""):
        return False
    if kr.SET_NAME not in (kr_card.get("goods") or ""):
        return False
    if kr_card.get("illustrator"):
        return False
    image = kr_card.get("image_url") or ""
    return image.startswith(kr.ORIGIN + "/") and "pokemon-card.com" not in image


def is_korean_image_url(url: str | None) -> bool:
    if not url:
        return False
    lowered = url.lower()
    return lowered.startswith(kr.ORIGIN + "/public-assets/") and "pokemon-card.com" not in lowered


def apply_match(card: dict, kr_card: dict, *, accept: bool, page_url: str | None = None) -> dict:
    """받아들이면 한국어 이름과 상세 페이지를 남긴다. 이미지 주소는 저장하지 않는다."""
    updated = dict(card)
    if not accept:
        updated["name_ko"] = None
        updated["image_url"] = None
        updated["image_source"] = None
        return updated
    image_url = kr_card["image_url"]
    if not is_korean_image_url(image_url):
        raise ValueError(f"한국 카드 이미지가 아니다: {image_url}")
    if not page_url or not page_url.startswith(kr.ORIGIN + "/cards/detail/"):
        raise ValueError(f"한국 카드 상세 주소가 아니다: {page_url}")
    name = kr_card["name_ko"].strip()
    if not _HANGUL.search(name) or _KANA.search(name):
        raise ValueError(f"한국어 카드명이 아니다: {name}")
    updated["name_ko"] = name
    # 스키마는 image_permission이 pending이면 image_url을 거부한다.
    # 확인한 한국판 주소는 문서에만 적고, 화면은 준비 중으로 둔다.
    updated["image_url"] = None
    updated["image_source"] = page_url
    updated["image_permission"] = "pending"
    return updated


def display_name(card: dict) -> str:
    name = card.get("name_ko")
    if not name:
        return PREPARING
    return name


def display_image(card: dict) -> str | None:
    url = card.get("image_url")
    if not url:
        return None
    if not is_korean_image_url(url):
        raise ValueError(f"화면에 일본 카드 이미지를 쓸 수 없다: {url}")
    return url


def public_card(card: dict) -> dict:
    """화면용 카드. name_ja는 빠진다."""
    return {
        "card_id": card["card_id"],
        "name": display_name(card),
        "image_url": display_image(card),
    }


def apply_verified_019(cards: list[dict]) -> list[dict]:
    """검증된 No.019 카드만 갱신한다. 나머지 카드와 거절된 트레이너스는 그대로 둔다."""
    by_id = {item["card_id"]: item for item in VERIFIED_019}
    updated: list[dict] = []
    for card in cards:
        record = by_id.get(card["card_id"])
        if record is None:
            updated.append(card)
            continue
        expected_number = card["collection_no"]
        if not expected_number:
            raise ValueError(f"{card['card_id']} 컬렉션 번호가 없다.")
        synthetic = {
            "collection_no": expected_number,
            "illustrator": record["jp_illustrator"],
            "goods": f"MEGA 「{kr.SET_NAME}」",
            "name_ko": record["name_ko"],
            "kind": "카드 종류 : 포켓몬",
            "image_url": _image_for(record["card_num"], expected_number),
        }
        if not same_card(
            jp_collection_no=expected_number,
            jp_illustrator=record["jp_illustrator"],
            kr_card=synthetic,
        ):
            raise ValueError(f"{card['card_id']} 검증 기록이 컬렉션 번호와 맞지 않는다.")
        updated.append(
            apply_match(
                card,
                synthetic,
                accept=True,
                page_url=kr.page_url(record["card_num"]),
            )
        )
    return updated


def _image_for(card_num: str, collection_no: str) -> str:
    """상세 페이지가 쓰는 이미지 주소. 분자는 컬렉션 번호와 같다."""
    numerator = collection_no.split("/", 1)[0]
    if not card_num.endswith(numerator):
        raise ValueError(f"카드 번호 {card_num}와 컬렉션 번호 {collection_no}가 다르다.")
    return (
        kr.ORIGIN
        + "/public-assets/home/data/cards.image_www/data/wmimages/MEGA/MC/MC_"
        + numerator
        + ".webp?w=512"
    )


def apply_verified_energy(cards: list[dict]) -> list[dict]:
    """MC-PSY만 한국 기본 초 에너지로 채운다. 컬렉션 번호는 비워 둔다."""
    parsed = {
        "name_ko": BASIC_PSYCHIC_NAME,
        "collection_no": "PSY",
        "illustrator": None,
        "kind": "카드 종류 : 기본 에너지",
        "goods": f"MEGA 「{kr.SET_NAME}」",
        "image_url": (
            kr.ORIGIN
            + "/public-assets/home/data/cards.image_www/data/wmimages/MEGA/MC/MC_771.webp?w=512"
        ),
    }
    if not same_basic_psychic_energy(parsed):
        raise ValueError("기본 초 에너지 검증 기록이 규칙과 맞지 않는다.")
    updated = []
    for card in cards:
        if card["card_id"] != "MC-PSY":
            updated.append(card)
            continue
        updated.append(
            apply_match(
                card,
                parsed,
                accept=True,
                page_url=kr.page_url("BS2026001771"),
            )
        )
    return updated


def apply_deck_019(cards: list[dict]) -> list[dict]:
    return apply_verified_energy(apply_verified_019(cards))


def featured_pokemon_019() -> list[str]:
    return list(FEATURED_019)


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    cards_path = root / "data" / "cards.json"
    decks_path = root / "data" / "decks.json"
    cards = apply_deck_019(load_json(cards_path))
    decks = load_json(decks_path)
    for deck in decks:
        if deck["deck_no"] == "019":
            deck["featured_pokemon"] = featured_pokemon_019()
            deck["kr_deck_code"] = None
            deck["verification_status"] = "pending"
    dump_json(cards_path, cards)
    dump_json(decks_path, decks)
    filled = [card for card in cards if card["name_ko"]]
    print(f"한국어 이름이 있는 카드 {len(filled)}종")


if __name__ == "__main__":
    main()
