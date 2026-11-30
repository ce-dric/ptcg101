"""No.019 한국 카드 DB 매핑. 번호가 다르거나 일본판 이미지면 넣지 않는다."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import collect_jp_decks as collector  # noqa: E402
import collect_kr_cards as kr  # noqa: E402

SET_NAME = "MEGA 「스타트 덱 100 배틀컬렉션」"


def detail_html(
    *,
    name: str = "해피너스 ex",
    number: str = "562/742",
    kind: str = "카드 종류 : 1진화 포켓몬 | 포켓몬 ex",
    illustrator: str = "Iwamoto05",
    goods: str = SET_NAME,
    image: str = "/public-assets/home/data/wmimages/MEGA/MC/MC_562.webp?w=512",
) -> str:
    illustrator_html = ""
    if illustrator:
        illustrator_html = f'<p class="illustrator">일러스트<br />{illustrator}</p>'
    return f"""
    <img src="{image}" class="feature_image">
    <span class="p_num">{number}</span>
    {illustrator_html}
    <span class="card-hp title">{name}</span>
    <div class="pokemon-info">{kind}</div>
    <a class="search_href">{goods}</a>
    """


class ParseTests(unittest.TestCase):
    def test_same_number_and_illustrator_match(self) -> None:
        parsed = kr.parse_detail(detail_html())
        expected = {
            "collection_no": "562/742",
            "name_ko": "해피너스 ex",
            "illustrator": "Iwamoto05",
        }
        self.assertTrue(kr.same_numbered_card(expected, parsed))
        self.assertEqual(kr.category_from_kind(parsed["kind"]), "포켓몬")

    def test_same_number_with_different_illustrator_is_rejected(self) -> None:
        parsed = kr.parse_detail(
            detail_html(
                name="에너지 리사이클",
                number="651/742",
                kind="카드 종류 : 아이템",
                illustrator="Toyste Beach",
            )
        )
        expected = {
            "collection_no": "651/742",
            "name_ko": "하이퍼볼",
            "illustrator": "Ayaka Yoshida",
        }
        self.assertFalse(kr.same_numbered_card(expected, parsed))
        self.assertEqual(kr.category_from_kind(parsed["kind"]), "트레이너스")

    def test_japanese_image_is_rejected(self) -> None:
        parsed = kr.parse_detail(
            detail_html(image="https://www.pokemon-card.com/assets/MC_562_Normal.png")
        )
        expected = {
            "collection_no": "562/742",
            "name_ko": "해피너스 ex",
            "illustrator": "Iwamoto05",
        }
        self.assertFalse(kr.same_numbered_card(expected, parsed))

    def test_basic_psychic_energy_has_no_fraction(self) -> None:
        parsed = kr.parse_detail(
            detail_html(
                name="기본 초 에너지",
                number="PSY",
                kind="카드 종류 : 기본 에너지",
                illustrator="",
                image="/public-assets/home/data/wmimages/MEGA/MC/MC_771.webp?w=512",
            )
        )
        self.assertTrue(kr.same_basic_psychic(parsed))
        self.assertNotIn("/", parsed["collection_no"] or "")


class ApplyTests(unittest.TestCase):
    def test_apply_fills_korean_names_and_leaves_images_empty(self) -> None:
        cards = [collector.blank_card(card_id, "내부키") for card_id, *_rest in kr.VERIFIED_POKEMON]
        cards.append(collector.blank_card("MC-PSY", "내부에너지"))
        cards.append(collector.blank_card("MC-651", "내부트레이너"))
        decks = [
            {
                "deck_no": "019",
                "featured_pokemon": [],
                "kr_deck_code": None,
                "verification_status": "pending",
            }
        ]
        kr.apply_019(cards, decks)
        by_id = {card["card_id"]: card for card in cards}
        happiny = by_id["MC-562"]
        self.assertEqual(happiny["name_ko"], "해피너스 ex")
        self.assertEqual(happiny["name_ja"], "내부키")
        self.assertEqual(happiny["category"], "포켓몬")
        self.assertIsNone(happiny["image_url"])
        self.assertEqual(happiny["image_permission"], "pending")
        self.assertEqual(
            happiny["image_source"],
            "https://pokemoncard.co.kr/cards/detail/BS2026001562",
        )
        self.assertNotIn(".webp", happiny["image_source"])
        self.assertNotIn("pokemon-card.com", happiny["image_source"])
        self.assertIsNone(by_id["MC-651"]["name_ko"])
        self.assertIsNone(by_id["MC-651"]["image_source"])
        energy = by_id["MC-PSY"]
        self.assertEqual(energy["name_ko"], "기본 초 에너지")
        self.assertIsNone(energy["collection_no"])
        self.assertEqual(energy["category"], "energy")
        self.assertIsNone(energy["image_url"])
        self.assertEqual(decks[0]["featured_pokemon"], ["우렁찬꼬리 ex", "해피너스 ex"])
        self.assertIsNone(decks[0]["kr_deck_code"])
        self.assertEqual(decks[0]["verification_status"], "pending")
        blob = json.dumps({"cards": cards, "decks": decks}, ensure_ascii=False)
        self.assertNotIn(collector.MOCK_DECK_CODE, blob)
        self.assertNotIn("assets.pokemon-card.com", blob)

    def test_detail_ids_follow_the_collection_number(self) -> None:
        for card_id, card_num, _name, _illustrator in kr.VERIFIED_POKEMON:
            collection_no = collector.collection_no_for(card_id)
            self.assertEqual(card_num, kr.detail_id(collection_no or ""))


class CommittedMappingTests(unittest.TestCase):
    def test_deck_019_names_are_korean_and_images_are_preparing(self) -> None:
        cards = json.loads((ROOT / "data" / "cards.json").read_text(encoding="utf-8"))
        decks = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))
        deck_cards = json.loads((ROOT / "data" / "deck_cards.json").read_text(encoding="utf-8"))
        by_id = {card["card_id"]: card for card in cards}
        expected = {card_id: name for card_id, _num, name, _ill in kr.VERIFIED_POKEMON}
        expected[kr.ENERGY_CARD_ID] = kr.ENERGY_NAME
        for card_id, name in expected.items():
            card = by_id[card_id]
            self.assertEqual(card["name_ko"], name)
            self.assertIsNone(card["image_url"])
            self.assertEqual(card["image_permission"], "pending")
            self.assertTrue(card["image_source"].startswith("https://pokemoncard.co.kr/cards/detail/"))
            self.assertNotIn("pokemon-card.com", card["image_source"])
        self.assertIsNone(by_id["MC-651"]["name_ko"])
        self.assertIsNone(by_id["MC-651"]["image_url"])
        self.assertTrue(all(card["name_ko"] != "하이퍼볼" for card in cards))
        self.assertEqual(by_id["MC-334"]["name_ko"], "나루림")
        self.assertEqual(by_id["MC-750-YWG135N"]["name_ko"], "나루림")
        self.assertNotEqual(
            by_id["MC-334"]["image_source"],
            by_id["MC-750-YWG135N"]["image_source"],
        )
        unnamed = [card["card_id"] for card in cards if card["card_id"] not in expected]
        self.assertTrue(all(by_id[card_id]["name_ko"] is None for card_id in unnamed))
        deck = next(item for item in decks if item["deck_no"] == "019")
        self.assertEqual(deck["featured_pokemon"], ["우렁찬꼬리 ex", "해피너스 ex"])
        self.assertIsNone(deck["kr_deck_code"])
        self.assertEqual(deck["verification_status"], "pending")
        others = [item for item in decks if item["deck_no"] != "019"]
        self.assertTrue(all(item["featured_pokemon"] == [] for item in others))
        group = next(item for item in deck_cards if item["deck_no"] == "019")
        quantities = {row["card_id"]: row["quantity"] for row in group["cards"]}
        self.assertEqual(sum(quantities.values()), 60)
        self.assertEqual(quantities["MC-562"], 1)
        self.assertEqual(quantities["MC-PSY"], 19)
        self.assertNotIn("pokemon_count", deck)
        self.assertNotIn(collector.MOCK_DECK_CODE, json.dumps(decks))


if __name__ == "__main__":
    unittest.main()
