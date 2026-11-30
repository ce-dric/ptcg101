import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import no101_exception as hidden  # noqa: E402


class HiddenDeckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = hidden.load_record()

    def test_record_is_valid_exception(self):
        self.assertEqual(hidden.validate(self.record), [])

    def test_public_view_hides_unconfirmed_composition(self):
        view = hidden.public_view(self.record)
        self.assertEqual(view["display_status"], "미확인")
        self.assertEqual(view["verification_status"], "source_missing")
        self.assertEqual(view["verification_label"], "미확인")
        self.assertEqual(view["cards"], [])
        self.assertEqual(view["featured_pokemon"], [])
        self.assertEqual(view["total_cards"], 60)
        self.assertIsNone(view["kr_deck_code"])
        self.assertIsNone(view["jp_source"])
        self.assertIsNone(view["image_url"])
        self.assertEqual(view["image_status"], "준비 중")
        self.assertEqual(view["image_display"], "준비 중")
        rendered = json.dumps(view, ensure_ascii=False)
        self.assertNotIn("チコリータ", rendered)
        self.assertNotIn("メガ", rendered)
        self.assertNotIn("pokecahack", rendered)
        self.assertNotIn(".png", rendered)

    def test_conflicts_are_only_the_three_mega_cards(self):
        conflicts = hidden.collection_conflicts(self.record)
        self.assertEqual(
            conflicts,
            {
                "meganium-ex": ("018/742", "761/742"),
                "emboar-ex": ("113/742", "762/742"),
                "feraligatr-ex": ("169/742", "763/742"),
            },
        )

    def test_quantities_match_the_checked_sources(self):
        expected = {
            "chikorita": 2,
            "bayleef": 2,
            "tepig": 2,
            "pignite": 2,
            "totodile": 2,
            "croconaw": 2,
            "chatot": 2,
            "drampa": 2,
            "meganium-ex": 1,
            "emboar-ex": 1,
            "feraligatr-ex": 1,
            "ultra-ball": 2,
            "rare-candy": 1,
            "poke-pad": 4,
            "switch": 2,
            "iris": 2,
            "waitress": 2,
            "guy": 4,
            "judge": 1,
            "boss-orders": 1,
            "lillie": 4,
            "grass": 6,
            "fire": 6,
            "water": 6,
        }
        got = {line["line_id"]: line["code_contents"]["quantity"] for line in self.record["lines"]}
        self.assertEqual(got, expected)
        self.assertEqual(sum(expected.values()), 60)

    def test_agreed_pokemon_numbers_stay_inside_candidate_blocks(self):
        chikorita = next(line for line in self.record["lines"] if line["line_id"] == "chikorita")
        self.assertEqual(chikorita["code_contents"]["collection_no"], "016/742")
        self.assertEqual(chikorita["secondary"]["collection_no"], "016/742")
        self.assertIsNone(chikorita["name_ko"])
        self.assertEqual(chikorita["secondary"]["verification_status"], "source_missing")

    def test_japanese_deck_code_is_not_the_korean_code(self):
        code = self.record["jp_deck_code"]
        self.assertEqual(code["code"], "xx8DcJ-nD0gTO-88Y8ac")
        self.assertEqual(code["attribution_to_deck_101"], "source_missing")
        self.assertFalse(code["is_korean_deck_code"])
        self.assertIsNone(self.record["kr_deck_code"])

    def test_exception_deck_matches_shared_schema(self):
        from ptcg101.models import Deck
        from ptcg101.policy import PREPARING_LABEL, VERIFICATION_LABELS

        deck = Deck.model_validate(hidden.exception_deck())
        self.assertEqual(deck.deck_no, "101")
        self.assertEqual(deck.verification_status.value, "source_missing")
        self.assertIsNone(deck.jp_source)
        self.assertIsNone(deck.kr_deck_code)
        self.assertEqual(deck.total_cards, 60)
        self.assertEqual(deck.featured_pokemon, [])
        view = hidden.public_view(self.record)
        self.assertEqual(view["verification_label"], VERIFICATION_LABELS["source_missing"])
        self.assertEqual(view["image_status"], PREPARING_LABEL)

    def test_standard_checks_skip_only_a_valid_exception(self):
        self.assertTrue(hidden.standard_checks_apply("019"))
        self.assertTrue(hidden.standard_checks_apply("101"))
        self.assertFalse(hidden.standard_checks_apply("101", self.record))
        broken = json.loads(json.dumps(self.record))
        broken["verification_status"] = "verified"
        self.assertTrue(hidden.validate(broken))
        self.assertTrue(hidden.standard_checks_apply("101", broken))

    def test_japanese_image_url_is_rejected(self):
        broken = json.loads(json.dumps(self.record))
        broken["lines"][0]["image_url"] = "https://pokecahack.com/wp-content/uploads/2025/12/mc_761.png"
        errors = hidden.validate(broken)
        self.assertTrue(errors)
        self.assertTrue(any("이미지" in error for error in errors))

    def test_promoting_a_korean_name_without_a_source_is_rejected(self):
        broken = json.loads(json.dumps(self.record))
        broken["lines"][0]["name_ko"] = "チコリータ"
        self.assertTrue(hidden.validate(broken))

    def test_numbered_dataset_does_not_absorb_unconfirmed_101(self):
        decks_path = ROOT / "data" / "decks.json"
        cards_path = ROOT / "data" / "cards.json"
        if not decks_path.exists() or not cards_path.exists():
            self.skipTest("No.001~100 데이터셋이 아직 없다")
        decks = json.loads(decks_path.read_text(encoding="utf-8"))
        cards = json.loads(cards_path.read_text(encoding="utf-8"))
        self.assertFalse(any(deck["deck_no"] == "101" for deck in decks))
        numbers = {card.get("collection_no") for card in cards}
        self.assertNotIn("761/742", numbers)
        self.assertNotIn("762/742", numbers)
        self.assertNotIn("763/742", numbers)
        self.assertIn("018/742", numbers)

    def test_official_facts_are_present_and_product_list_is_not(self):
        facts = {item["id"]: item for item in self.record["official_facts"]}
        self.assertEqual(facts["guy_holo_four"]["verification_status"], "verified")
        self.assertIn("4", facts["guy_holo_four"]["statement_ko"])
        self.assertEqual(facts["list_page_missing"]["http_status"], 200)
        self.assertEqual(facts["list_page_missing"]["http_body"], "404")
        self.assertEqual(facts["list_json_omits_101"]["deck_count"], 100)
        self.assertIsNone(self.record["kr_product"]["mentions_deck_101"])
        self.assertEqual(self.record["kr_product"]["verification_status"], "source_missing")
        self.assertFalse(self.record["composition_confirmed"])


if __name__ == "__main__":
    unittest.main()
