from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def deck(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "deck_no": "019",
        "series": "MC",
        "featured_pokemon": [],
        "total_cards": 60,
        "kr_deck_code": None,
        "jp_source": None,
        "verification_status": "pending",
    }
    data.update(overrides)
    return data


def card(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "card_id": "MC-900",
        "collection_no": "900/999",
        "name_ko": "테스트몬 ex",
        "name_ja": None,
        "category": "포켓몬",
        "image_url": None,
        "image_source": None,
        "image_permission": "pending",
    }
    data.update(overrides)
    if "collection_no_basis" not in overrides:
        data["collection_no_basis"] = "none" if data["collection_no"] is None else "id-rule"
    return data


def dataset_payload(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "decks": [deck()],
        "cards": [card()],
        "deck_cards": [{"deck_no": "019", "cards": [{"card_id": "MC-900", "quantity": 1}]}],
        "deck_codes": [],
    }
    data.update(overrides)
    return data
