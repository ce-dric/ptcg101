from __future__ import annotations

import json

from ptcg101.dataset import load_dataset
from ptcg101.models import Dataset
from ptcg101.public import to_public_dataset
from tests.conftest import ROOT, card, dataset_payload, deck


def test_public_view_hides_japanese_name_and_marks_missing_image() -> None:
    dataset = Dataset.model_validate(
        dataset_payload(cards=[card(name_ja="ハピナスex", name_ko="테스트몬 ex")])
    )
    public = to_public_dataset(dataset)
    encoded = json.dumps(public, ensure_ascii=False)
    assert "name_ja" not in encoded
    assert "ハピナスex" not in encoded
    assert "테스트몬 ex" in encoded
    shown = public["decks"][0]["cards"][0]
    assert shown["image_url"] is None
    assert shown["image_status"] == "준비 중"
    assert shown["name_status"] is None


def test_committed_public_view_drops_japanese_names() -> None:
    dataset = load_dataset(ROOT / "data")
    public = to_public_dataset(dataset)
    encoded = json.dumps(public, ensure_ascii=False)
    assert "name_ja" not in encoded
    japanese_names = [card.name_ja for card in dataset.cards if card.name_ja]
    assert japanese_names
    assert all(name not in encoded for name in japanese_names)
    assert all(card["image_url"] is None for deck in public["decks"] for card in deck["cards"])
    assert all(
        card["image_status"] == "준비 중" for deck in public["decks"] for card in deck["cards"]
    )


def test_missing_korean_name_is_preparing() -> None:
    dataset = Dataset.model_validate(dataset_payload(cards=[card(name_ko=None)]))
    shown = to_public_dataset(dataset)["decks"][0]["cards"][0]
    assert shown["name_ko"] is None
    assert shown["name_status"] == "준비 중"


def test_category_counts_are_derived() -> None:
    payload = dataset_payload(
        cards=[
            card(),
            card(
                card_id="MC-PSY",
                collection_no=None,
                name_ko="테스트 에너지",
                category="energy",
            ),
        ],
        deck_cards=[
            {
                "deck_no": "019",
                "cards": [
                    {"card_id": "MC-900", "quantity": 2},
                    {"card_id": "MC-PSY", "quantity": 3},
                ],
            }
        ],
    )
    dataset = Dataset.model_validate(payload)
    deck_view = to_public_dataset(dataset)["decks"][0]
    assert deck_view["category_counts"] == {"포켓몬": 2, "트레이너스": 0, "에너지": 3, "미분류": 0}
    assert deck_view["cards"][1]["category"] == "에너지"
    assert deck_view["kr_deck_code"] is None
    assert deck_view["verification_label"] == "검증 전"


def test_verified_korean_image_is_kept() -> None:
    dataset = Dataset.model_validate(
        dataset_payload(
            decks=[
                deck(
                    deck_no="001",
                    featured_pokemon=["테스트몬 ex"],
                    jp_source="https://www.pokemon-card.com/ex/mc/list/001",
                    verification_status="verified",
                    kr_deck_code="TEST-not-real",
                )
            ],
            cards=[
                card(
                    image_url="https://pokemoncard.co.kr/cards/example.png",
                    image_source="한국 공식 카드 DB 예시. 실제 카드가 아님.",
                    image_permission="official",
                )
            ],
            deck_cards=[{"deck_no": "001", "cards": [{"card_id": "MC-900", "quantity": 60}]}],
            deck_codes=[
                {
                    "deck_no": "001",
                    "kr_deck_code": "TEST-not-real",
                    "verification_status": "verified",
                    "verified_at": "2026-11-30T00:00:00Z",
                }
            ],
        )
    )
    shown = to_public_dataset(dataset)["decks"][0]
    assert shown["cards"][0]["image_status"] is None
    assert shown["cards"][0]["image_url"] == "https://pokemoncard.co.kr/cards/example.png"
    assert shown["kr_deck_code"] == "TEST-not-real"
    assert shown["verification_label"] == "검증됨"
