"""일본 공식 컬렉션 번호와 한국 공식 카드를 맞춘다.

번호만 같으면 받아들이지 않는다. 일러스트레이터가 다르면 다른 카드다.
맞는 카드는 한국어 이름과 한국 상세 페이지 주소만 저장한다.
이미지 이용 허락이 pending이면 image_url은 비우고 화면에는 준비 중을 쓴다.
일본 카드 이미지 주소는 넣지 않는다. name_ja는 화면 데이터에 넣지 않는다.
"""

from __future__ import annotations

import argparse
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
    return same_basic_energy(kr_card, "PSY", BASIC_PSYCHIC_NAME)


def is_korean_image_url(url: str | None) -> bool:
    if not url:
        return False
    lowered = url.lower()
    return lowered.startswith(kr.ORIGIN + "/public-assets/") and "pokemon-card.com" not in lowered


_KIND_PREFIX = "카드 종류 : "
_TRAINER_HEADS = frozenset({"아이템", "서포트", "포켓몬의 도구"})
_ENERGY_HEADS = frozenset({"기본 에너지", "특수 에너지"})
_POKEMON_HEADS = frozenset({"기본 포켓몬", "1진화 포켓몬", "2진화 포켓몬"})


def category_from_kind(kind: str) -> str:
    """한국 상세의 카드 종류를 화면 분류로 바꾼다. 모르는 종류는 추정하지 않는다."""
    if not kind.startswith(_KIND_PREFIX):
        raise ValueError(f"한국 카드 종류를 읽지 못했다: {kind}")
    head = kind[len(_KIND_PREFIX) :].split("|", 1)[0].strip()
    if head in _TRAINER_HEADS:
        return "트레이너스"
    if head in _ENERGY_HEADS:
        return "에너지"
    if head in _POKEMON_HEADS:
        return "포켓몬"
    raise ValueError(f"확인하지 않은 카드 종류다: {kind}")


def _clear_unconfirmed_category(card: dict) -> None:
    """기본 에너지의 energy만 남긴다. 확인되지 않은 분류는 비운다."""
    if card.get("category") != "energy":
        card["category"] = None


def apply_match(card: dict, kr_card: dict, *, accept: bool, page_url: str | None = None) -> dict:
    """받아들이면 한국어 이름과 상세 페이지를 남긴다. 이미지 주소는 저장하지 않는다."""
    updated = dict(card)
    if not accept:
        updated["name_ko"] = None
        updated["image_url"] = None
        updated["image_source"] = None
        _clear_unconfirmed_category(updated)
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
    # 기본 에너지 ID는 energy를 유지한다. 그 외에는 같은 카드의 한국 종류만 적는다.
    if updated.get("category") != "energy" and kr_card.get("kind"):
        updated["category"] = category_from_kind(kr_card["kind"])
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


# 그림 거리 60 이하인 Alumi만 같은 기본 에너지 이름을 쓴다.
# PSY 62, DAR 66, MET 66은 다음 후보와 간격이 있어도 60을 넘어 넣지 않는다.
CONFIRMED_BASIC_ENERGIES = (
    ("MC-GRA", "GRA", "기본 풀 에너지", "BS2026001767", "MC_767.webp"),
    ("MC-GRA-Alumi", "GRA", "기본 풀 에너지", "BS2026001767", "MC_767.webp"),
    ("MC-FIR", "FIR", "기본 불꽃 에너지", "BS2026001768", "MC_768.webp"),
    ("MC-FIR-Alumi", "FIR", "기본 불꽃 에너지", "BS2026001768", "MC_768.webp"),
    ("MC-WAT", "WAT", "기본 물 에너지", "BS2026001769", "MC_769.webp"),
    ("MC-WAT-Alumi", "WAT", "기본 물 에너지", "BS2026001769", "MC_769.webp"),
    ("MC-LIG", "LIG", "기본 번개 에너지", "BS2026001770", "MC_770.webp"),
    ("MC-LIG-Alumi", "LIG", "기본 번개 에너지", "BS2026001770", "MC_770.webp"),
    ("MC-PSY", "PSY", "기본 초 에너지", "BS2026001771", "MC_771.webp"),
    ("MC-FIG", "FIG", "기본 격투 에너지", "BS2026001772", "MC_772.webp"),
    ("MC-FIG-Alumi", "FIG", "기본 격투 에너지", "BS2026001772", "MC_772.webp"),
    ("MC-DAR", "DAR", "기본 악 에너지", "BS2026001773", "MC_773.webp"),
    ("MC-MET", "MET", "기본 강철 에너지", "BS2026001774", "MC_774.webp"),
)


def apply_basic_energies(cards: list[dict]) -> list[dict]:
    """카드면 기호가 맞고 그림 거리가 60 이하인 기본 에너지만 채운다."""
    by_id = {row[0]: row for row in CONFIRMED_BASIC_ENERGIES}
    updated: list[dict] = []
    for card in cards:
        spec = by_id.get(card["card_id"])
        if spec is None:
            updated.append(card)
            continue
        _card_id, mark, name, card_num, image_name = spec
        parsed = {
            "name_ko": name,
            "collection_no": mark,
            "illustrator": None,
            "kind": "카드 종류 : 기본 에너지",
            "goods": f"MEGA 「{kr.SET_NAME}」",
            "image_url": (
                kr.ORIGIN
                + "/public-assets/home/data/cards.image_www/data/wmimages/MEGA/MC/"
                + image_name
                + "?w=512"
            ),
        }
        if not same_basic_energy(parsed, mark, name):
            raise ValueError(f"{card['card_id']} 기본 에너지 기록이 규칙과 맞지 않는다.")
        updated.append(apply_match(card, parsed, accept=True, page_url=kr.page_url(card_num)))
    return updated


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


def jp_identity(rows: list[dict]) -> tuple[str, str] | None:
    """한 컬렉션 번호에 이름과 일러스트가 하나씩일 때만 그 카드를 쓴다."""
    names = {row.get("name") for row in rows if row.get("name")}
    illustrators = {row.get("illustrator") for row in rows if row.get("illustrator")}
    if len(names) != 1 or len(illustrators) != 1:
        return None
    return next(iter(names)), next(iter(illustrators))


def clear_korean(card: dict) -> dict:
    updated = dict(card)
    updated["name_ko"] = None
    updated["image_url"] = None
    updated["image_source"] = None
    updated["image_permission"] = "pending"
    _clear_unconfirmed_category(updated)
    return updated


def apply_numbered_observations(
    cards: list[dict],
    jp_records: list[dict],
    kr_by_number: dict,
) -> tuple[list[dict], list[str]]:
    """번호가 있는 카드만 대조한다. 기본 에너지는 건드리지 않는다.

    맞는 카드는 한국어 이름과 한국 상세 주소만 남긴다. 나머지는 비운다.
    """
    grouped: dict[str, list[dict]] = {}
    for row in jp_records:
        number = row.get("collection_no")
        if number:
            grouped.setdefault(number, []).append(row)
    updated: list[dict] = []
    accepted: list[str] = []
    reasons = {"accepted": 0, "ambiguous": 0, "name": 0, "missing": 0, "different": 0}
    for card in cards:
        number = card.get("collection_no")
        if not number:
            updated.append(card)
            continue
        identity = jp_identity(grouped.get(number, []))
        kr_row = kr_by_number.get(number) if isinstance(kr_by_number, dict) else None
        parsed = kr_row.get("parsed") if isinstance(kr_row, dict) else None
        page_num = kr_row.get("card_num") if isinstance(kr_row, dict) else None
        if identity is None:
            updated.append(clear_korean(card))
            reasons["ambiguous"] += 1
            continue
        if card.get("name_ja") != identity[0]:
            updated.append(clear_korean(card))
            reasons["name"] += 1
            continue
        if not parsed or not page_num:
            updated.append(clear_korean(card))
            reasons["missing"] += 1
            continue
        _jp_name, illustrator = identity
        if not same_card(
            jp_collection_no=number,
            jp_illustrator=illustrator,
            kr_card=parsed,
        ):
            updated.append(clear_korean(card))
            reasons["different"] += 1
            continue
        updated.append(apply_match(card, parsed, accept=True, page_url=kr.page_url(page_num)))
        accepted.append(card["card_id"])
        reasons["accepted"] += 1
    return updated, accepted, reasons


def featured_names(main_card_ids: list[str], cards_by_id: dict[str, dict]) -> list[str]:
    """대표 카드가 모두 한국어 이름을 가질 때만 그 이름을 순서대로 돌려준다."""
    names: list[str] = []
    for card_id in main_card_ids:
        card = cards_by_id.get(card_id) or {}
        name = card.get("name_ko")
        if not name:
            return []
        if name not in names:
            names.append(name)
    return names


def same_basic_energy(kr_card: dict, mark: str, name: str) -> bool:
    """기본 에너지는 분수 번호 대신 카드면의 기호로 맞춘다."""
    if kr_card.get("collection_no") != mark:
        return False
    if kr_card.get("name_ko") != name:
        return False
    if "기본 에너지" not in (kr_card.get("kind") or ""):
        return False
    if kr.SET_NAME not in (kr_card.get("goods") or ""):
        return False
    if kr_card.get("illustrator"):
        return False
    image = kr_card.get("image_url") or ""
    return image.startswith(kr.ORIGIN + "/") and "pokemon-card.com" not in image


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


UNMAPPED_GUIDE_SENTENCE = "한국판 카드명과 기술명은 아직 없어 카드 ID로 적고 미매핑으로 표시한다."
MAPPED_GUIDE_SENTENCE = "확인된 한국판 카드명만 적고, 나머지 카드와 기술명은 미매핑이다."


def refresh_guide_names(root: Path, cards_by_id: dict[str, dict]) -> int:
    """운영 초안 표의 카드명을 확인된 한국어 이름으로 바꾼다."""
    changed = 0
    guide_dir = root / "data" / "guides"
    for path in sorted(guide_dir.glob("[0-9][0-9][0-9].md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        has_name = False
        new_lines: list[str] = []
        dirty = False
        for line in lines:
            if line.startswith("| MC-"):
                cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
                card = cards_by_id.get(cells[0])
                if card and card.get("name_ko"):
                    has_name = True
                    if cells[3] != card["name_ko"]:
                        cells[3] = card["name_ko"]
                        line = "| " + " | ".join(cells) + " |"
                        dirty = True
            new_lines.append(line)
        text = "\n".join(new_lines) + "\n"
        if has_name and UNMAPPED_GUIDE_SENTENCE in text:
            text = text.replace(UNMAPPED_GUIDE_SENTENCE, MAPPED_GUIDE_SENTENCE)
            dirty = True
        if dirty:
            path.write_text(text, encoding="utf-8")
            changed += 1
    return changed


def apply_observation_files(root: Path, jp_path: Path, kr_path: Path) -> dict[str, int]:
    _updated, _accepted, reasons = apply_numbered_observations(
        load_json(root / "data" / "cards.json"),
        load_json(jp_path),
        load_json(kr_path),
    )
    cards = apply_basic_energies(_updated)
    decks = load_json(root / "data" / "decks.json")
    meta = load_json(root / "data" / "jp" / "deck_meta.json")
    cards_by_id = {card["card_id"]: card for card in cards}
    meta_by_no = {row["deck_no"]: row for row in meta["decks"]}
    for deck in decks:
        row = meta_by_no.get(deck["deck_no"])
        if row is None:
            continue
        deck["featured_pokemon"] = featured_names(row["main_card_ids"], cards_by_id)
        deck["kr_deck_code"] = None
        deck["verification_status"] = "pending"
    dump_json(root / "data" / "cards.json", cards)
    dump_json(root / "data" / "decks.json", decks)
    reasons["guides"] = refresh_guide_names(root, cards_by_id)
    reasons["named"] = sum(card["name_ko"] is not None for card in cards)
    return reasons


def main(argv: list[str] | None = None) -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="한국 카드 이름과 상세 페이지를 대조합니다.")
    parser.add_argument("--jp", type=Path, help="일본 공식 상세 파싱 JSON")
    parser.add_argument("--kr", type=Path, help="한국 공식 상세 파싱 JSON")
    args = parser.parse_args(argv)
    if args.jp or args.kr:
        if not args.jp or not args.kr:
            raise SystemExit("일본 기록과 한국 기록을 같이 지정해야 합니다.")
        reasons = apply_observation_files(root, args.jp, args.kr)
        print(reasons)
        return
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
