"""No.019 한국 카드 매핑 규칙.

컬렉션 번호만 같다고 한국 카드를 붙이지 않는다.
일러스트가 다르면 다른 카드이므로 이름과 이미지를 비우고 화면에는 준비 중을 쓴다.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import collect_kr_cards as kr  # noqa: E402
import match_cards as matcher  # noqa: E402

BLISSEY_HTML = """
<img src="/public-assets/MC/MC_562.webp?w=512" class="feature_image">
<span class="p_num">562/742<span id="no_wrap_by_admin">  </span> </span>
<span class="card-hp title">해피너스 ex</span>
<div class="pokemon-info"> 카드 종류 : 1진화 포켓몬 | 포켓몬 ex</div>
<p class="illustrator">일러스트<br />Iwamoto05</p>
<a class="search_href">MEGA 「스타트 덱 100 배틀컬렉션」</a>
"""

RECYCLER_HTML = """
<img src="/public-assets/MC/MC_651.webp?w=512" class="feature_image">
<span class="p_num">651/742</span>
<span class="card-hp title">에너지 리사이클</span>
<div class="pokemon-info"> 카드 종류 : 아이템</div>
<p class="illustrator">일러스트<br />Toyste Beach</p>
<a class="search_href">MEGA 「스타트 덱 100 배틀컬렉션」</a>
"""

ENERGY_HTML = """
<img src="/public-assets/MC/MC_771.webp?w=512" class="feature_image">
<span class="p_num">PSY</span>
<span class="card-hp title">기본 초 에너지</span>
<div class="pokemon-info"> 카드 종류 : 기본 에너지</div>
<a class="search_href">MEGA 「스타트 덱 100 배틀컬렉션」</a>
"""

HYPER_OTHER_NUMBER_HTML = """
<img src="/public-assets/MC/MC_673.webp?w=512" class="feature_image">
<span class="p_num">673/742</span>
<span class="card-hp title">하이퍼볼</span>
<div class="pokemon-info"> 카드 종류 : 아이템</div>
<p class="illustrator">일러스트<br />Ayaka Yoshida</p>
<a class="search_href">MEGA 「스타트 덱 100 배틀컬렉션」</a>
"""


class ParseTests(unittest.TestCase):
    def test_parses_korean_blissey_detail(self) -> None:
        parsed = kr.parse_detail_html(BLISSEY_HTML)
        self.assertEqual(parsed["name_ko"], "해피너스 ex")
        self.assertEqual(parsed["collection_no"], "562/742")
        self.assertEqual(parsed["illustrator"], "Iwamoto05")
        self.assertEqual(parsed["kind"], "카드 종류 : 1진화 포켓몬 | 포켓몬 ex")
        self.assertIn("스타트 덱 100 배틀컬렉션", parsed["goods"])
        self.assertTrue(parsed["image_url"].startswith("https://pokemoncard.co.kr/"))
        self.assertIn("MC_562.webp", parsed["image_url"])
        self.assertNotIn("pokemon-card.com", parsed["image_url"])

    def test_parses_basic_energy_mark_without_fraction(self) -> None:
        parsed = kr.parse_detail_html(ENERGY_HTML)
        self.assertEqual(parsed["name_ko"], "기본 초 에너지")
        self.assertEqual(parsed["collection_no"], "PSY")
        self.assertIsNone(parsed["illustrator"])
        self.assertIn("MC_771.webp", parsed["image_url"])


class MatchTests(unittest.TestCase):
    def test_accepts_same_number_and_illustrator(self) -> None:
        parsed = kr.parse_detail_html(BLISSEY_HTML)
        self.assertTrue(
            matcher.same_card(
                jp_collection_no="562/742",
                jp_illustrator="Iwamoto05",
                kr_card=parsed,
            )
        )

    def test_rejects_same_number_when_illustrator_differs(self) -> None:
        parsed = kr.parse_detail_html(RECYCLER_HTML)
        self.assertFalse(
            matcher.same_card(
                jp_collection_no="651/742",
                jp_illustrator="Ayaka Yoshida",
                kr_card=parsed,
            )
        )
        card = {
            "card_id": "MC-651",
            "collection_no": "651/742",
            "name_ko": None,
            "name_ja": "ハイパーボール",
            "category": None,
            "image_url": None,
            "image_source": None,
            "image_permission": "pending",
        }
        updated = matcher.apply_match(card, parsed, accept=False)
        self.assertIsNone(updated["name_ko"])
        self.assertIsNone(updated["image_url"])
        self.assertNotIn("에너지 리사이클", json.dumps(updated, ensure_ascii=False))
        self.assertEqual(matcher.display_name(updated), "준비 중")
        self.assertIsNone(matcher.display_image(updated))

    def test_does_not_use_same_card_printed_with_a_different_number(self) -> None:
        parsed = kr.parse_detail_html(HYPER_OTHER_NUMBER_HTML)
        self.assertFalse(
            matcher.same_card(
                jp_collection_no="651/742",
                jp_illustrator="Ayaka Yoshida",
                kr_card=parsed,
            )
        )

    def test_accepts_basic_psychic_energy_by_face_mark(self) -> None:
        parsed = kr.parse_detail_html(ENERGY_HTML)
        self.assertTrue(matcher.same_basic_psychic_energy(parsed))
        card = {
            "card_id": "MC-PSY",
            "collection_no": None,
            "name_ko": None,
            "name_ja": "基本【超】エネルギー",
            "category": "energy",
            "image_url": None,
            "image_source": None,
            "image_permission": "pending",
        }
        updated = matcher.apply_match(
            card, parsed, accept=True, page_url=kr.page_url("BS2026001771")
        )
        self.assertEqual(updated["name_ko"], "기본 초 에너지")
        self.assertIsNone(updated["collection_no"])
        self.assertEqual(updated["category"], "energy")
        self.assertIsNone(updated["image_url"])
        self.assertEqual(updated["image_permission"], "pending")
        self.assertEqual(updated["image_source"], kr.page_url("BS2026001771"))
        self.assertIsNone(matcher.display_image(updated))
        self.assertEqual(matcher.display_name(updated), "기본 초 에너지")
        self.assertNotIn("基本", matcher.display_name(updated))

    def test_display_image_refuses_japanese_host(self) -> None:
        card = {
            "name_ko": "해피너스 ex",
            "image_url": "https://www.pokemon-card.com/assets/images/card/MC_562.jpg",
        }
        with self.assertRaises(ValueError):
            matcher.display_image(card)

    def test_public_card_hides_japanese_name(self) -> None:
        card = {
            "card_id": "MC-562",
            "name_ko": "해피너스 ex",
            "name_ja": "ハピナスex",
            "image_url": kr.absolute_image_url("/public-assets/MC/MC_562.webp?w=512"),
        }
        public = matcher.public_card(card)
        self.assertEqual(public["name"], "해피너스 ex")
        self.assertNotIn("name_ja", public)
        self.assertNotIn("ハピナス", json.dumps(public, ensure_ascii=False))


class DatasetTests(unittest.TestCase):
    def test_deck_019_korean_names_and_no_japanese_images(self) -> None:
        cards = json.loads((ROOT / "data" / "cards.json").read_text(encoding="utf-8"))
        decks = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))
        by_id = {card["card_id"]: card for card in cards}
        blob = json.dumps(cards, ensure_ascii=False)
        self.assertNotIn("pokemon-card.com", blob)
        self.assertNotIn("i5gN-4zgN-7UdU-lpVO", blob)
        self.assertEqual(by_id["MC-562"]["name_ko"], "해피너스 ex")
        self.assertEqual(by_id["MC-562"]["name_ja"], "ハピナスex")
        self.assertEqual(by_id["MC-353"]["name_ko"], "우렁찬꼬리 ex")
        self.assertEqual(by_id["MC-750-YWG135N"]["name_ko"], "나루림")
        self.assertEqual(by_id["MC-334"]["name_ko"], "나루림")
        self.assertIsNone(by_id["MC-334"]["image_url"])
        self.assertIsNone(by_id["MC-750-YWG135N"]["image_url"])
        self.assertIn("BS2026001334", by_id["MC-334"]["image_source"])
        self.assertIn("BS2026001750", by_id["MC-750-YWG135N"]["image_source"])
        self.assertIsNone(matcher.display_image(by_id["MC-562"]))
        self.assertEqual(by_id["MC-PSY"]["name_ko"], "기본 초 에너지")
        self.assertIsNone(by_id["MC-PSY"]["collection_no"])
        self.assertIsNone(by_id["MC-PSY"]["image_url"])
        self.assertIsNone(by_id["MC-651"]["name_ko"])
        self.assertIsNone(by_id["MC-651"]["image_url"])
        self.assertEqual(by_id["MC-001"]["name_ko"], "민화의 뚜벅쵸")
        self.assertEqual(by_id["MC-FIR"]["name_ko"], "기본 불꽃 에너지")
        self.assertIsNone(by_id["MC-FIR"]["collection_no"])
        self.assertIsNone(by_id["MC-PSY-Alumi"]["name_ko"])
        self.assertIsNone(by_id["MC-673"]["name_ko"])
        self.assertIsNone(by_id["MC-651"]["image_source"])
        self.assertEqual(matcher.display_name(by_id["MC-651"]), "준비 중")
        for card_id in (
            "MC-662",
            "MC-663",
            "MC-688",
            "MC-694",
            "MC-700",
            "MC-702",
            "MC-711",
            "MC-716",
            "MC-724",
            "MC-729",
        ):
            self.assertIsNone(by_id[card_id]["name_ko"], card_id)
            self.assertIsNone(by_id[card_id]["image_url"], card_id)
        deck = next(item for item in decks if item["deck_no"] == "019")
        self.assertEqual(deck["featured_pokemon"], ["우렁찬꼬리 ex", "해피너스 ex"])
        self.assertIsNone(deck["kr_deck_code"])
        self.assertEqual(deck["verification_status"], "pending")
        self.assertNotIn("pokemon_count", deck)


class ConfirmedArtTests(unittest.TestCase):
    def card(self) -> dict:
        return {
            "card_id": "MC-011",
            "collection_no": "011/742",
            "collection_no_basis": "id-rule",
            "name_ko": None,
            "name_ja": "ナッシー",
            "category": None,
            "image_url": None,
            "image_source": None,
            "image_permission": "pending",
        }

    def record(self, **overrides) -> dict:
        payload = {
            "card_id": "MC-011",
            "detail_id": "BS2026001011",
            "name_ko": "나시",
            "illustrator": "Ken Sugimori",
            "art_distance": 20,
        }
        payload.update(overrides)
        return payload

    def test_close_art_and_same_number_fills_korean_name_only(self) -> None:
        updated = matcher.apply_confirmed_records([self.card()], [self.record()])[0]
        self.assertEqual(updated["name_ko"], "나시")
        self.assertIsNone(updated["image_url"])
        self.assertEqual(updated["image_permission"], "pending")
        self.assertEqual(
            updated["image_source"],
            "https://pokemoncard.co.kr/cards/detail/BS2026001011",
        )
        self.assertEqual(updated["name_ja"], "ナッシー")
        self.assertIsNone(updated["category"])
        self.assertEqual(updated["collection_no_basis"], "id-rule")
        public = matcher.public_card(updated)
        self.assertEqual(public["name"], "나시")
        self.assertNotIn("name_ja", public)
        self.assertNotIn("ナッシー", json.dumps(public, ensure_ascii=False))

    def test_far_art_is_rejected(self) -> None:
        matcher.apply_confirmed_records([self.card()], [self.record(art_distance=60)])
        with self.assertRaises(ValueError):
            matcher.apply_confirmed_records([self.card()], [self.record(art_distance=61)])

    def test_detail_id_must_follow_the_collection_number(self) -> None:
        with self.assertRaises(ValueError):
            matcher.apply_confirmed_records(
                [self.card()],
                [self.record(detail_id="BS2026001999")],
            )

    def test_featured_names_skip_unmapped_main_cards(self) -> None:
        cards = {
            "MC-011": {"name_ko": "나시", "name_ja": "ナッシー"},
            "MC-012": {"name_ko": None, "name_ja": "カイリュー"},
        }
        self.assertEqual(matcher.featured_names(["MC-012", "MC-011"], cards), ["나시"])
        cards["MC-013"] = {"name_ko": "나시", "name_ja": "ナッシー"}
        self.assertEqual(matcher.featured_names(["MC-011", "MC-013"], cards), ["나시"])


if __name__ == "__main__":
    unittest.main()
