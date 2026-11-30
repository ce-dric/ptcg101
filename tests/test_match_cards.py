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
    def test_kind_maps_tools_to_trainers_and_refuses_unknown(self) -> None:
        self.assertEqual(matcher.category_from_kind("카드 종류 : 기본 포켓몬"), "포켓몬")
        self.assertEqual(
            matcher.category_from_kind("카드 종류 : 1진화 포켓몬 | 포켓몬 ex"),
            "포켓몬",
        )
        self.assertEqual(matcher.category_from_kind("카드 종류 : 포켓몬의 도구"), "트레이너스")
        self.assertEqual(matcher.category_from_kind("카드 종류 : 아이템 | 고대"), "트레이너스")
        self.assertEqual(matcher.category_from_kind("카드 종류 : 특수 에너지"), "에너지")
        with self.assertRaises(ValueError):
            matcher.category_from_kind("카드 종류 : 알 수 없음")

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
        self.assertIsNone(updated["category"])
        self.assertNotIn("에너지 리사이클", json.dumps(updated, ensure_ascii=False))
        self.assertNotIn("트레이너스", json.dumps(updated, ensure_ascii=False))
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


class NumberedObservationTests(unittest.TestCase):
    def test_accepts_one_illustrator_and_rejects_a_different_one(self) -> None:
        parsed = kr.parse_detail_html(BLISSEY_HTML)
        jp_records = [
            {"name": "ハピナスex", "collection_no": "562/742", "illustrator": "Iwamoto05"}
        ]
        kr_by_number = {
            "562/742": {"card_num": "BS2026001562", "parsed": parsed},
            "651/742": {"card_num": "BS2026001651", "parsed": kr.parse_detail_html(RECYCLER_HTML)},
        }
        cards = [
            {
                "card_id": "MC-562",
                "collection_no": "562/742",
                "name_ko": None,
                "name_ja": "ハピナスex",
                "category": None,
                "image_url": None,
                "image_source": None,
                "image_permission": "pending",
            },
            {
                "card_id": "MC-562-Alumi",
                "collection_no": "562/742",
                "name_ko": None,
                "name_ja": "ハピナスex",
                "category": None,
                "image_url": None,
                "image_source": None,
                "image_permission": "pending",
            },
            {
                "card_id": "MC-651",
                "collection_no": "651/742",
                "name_ko": None,
                "name_ja": "ハイパーボール",
                "category": None,
                "image_url": None,
                "image_source": None,
                "image_permission": "pending",
            },
        ]
        updated, accepted, _reasons = matcher.apply_numbered_observations(
            cards, jp_records, kr_by_number
        )
        by_id = {card["card_id"]: card for card in updated}
        self.assertEqual(accepted, ["MC-562", "MC-562-Alumi"])
        self.assertEqual(by_id["MC-562"]["name_ko"], "해피너스 ex")
        self.assertEqual(by_id["MC-562"]["category"], "포켓몬")
        self.assertIsNone(by_id["MC-562"]["image_url"])
        self.assertEqual(by_id["MC-562-Alumi"]["name_ko"], "해피너스 ex")
        self.assertEqual(by_id["MC-562-Alumi"]["category"], "포켓몬")
        self.assertIsNone(by_id["MC-651"]["name_ko"])
        self.assertIsNone(by_id["MC-651"]["category"])
        self.assertIsNone(by_id["MC-651"]["image_source"])

    def test_two_illustrators_for_one_number_are_not_used(self) -> None:
        parsed = kr.parse_detail_html(BLISSEY_HTML)
        jp_records = [
            {"name": "ハピナスex", "collection_no": "562/742", "illustrator": "Iwamoto05"},
            {"name": "ハピナスex", "collection_no": "562/742", "illustrator": "Other"},
        ]
        cards = [
            {
                "card_id": "MC-562",
                "collection_no": "562/742",
                "name_ko": "해피너스 ex",
                "name_ja": "ハピ너스ex",
                "category": "포켓몬",
                "image_url": None,
                "image_source": "https://pokemoncard.co.kr/cards/detail/BS2026001562",
                "image_permission": "pending",
            }
        ]
        updated, accepted, reasons = matcher.apply_numbered_observations(
            cards,
            jp_records,
            {"562/742": {"card_num": "BS2026001562", "parsed": parsed}},
        )
        self.assertEqual(reasons["ambiguous"], 1)
        self.assertEqual(accepted, [])
        self.assertIsNone(updated[0]["name_ko"])
        self.assertIsNone(updated[0]["category"])
        self.assertIsNone(updated[0]["image_source"])

    def test_basic_energy_uses_face_mark_and_close_alumi_art(self) -> None:
        blank = {
            "collection_no": None,
            "name_ko": None,
            "name_ja": "基本【草】エネルギー",
            "category": "energy",
            "image_url": None,
            "image_source": None,
            "image_permission": "pending",
        }
        cards = [
            {"card_id": "MC-GRA", **blank},
            {"card_id": "MC-GRA-Alumi", **blank},
        ]
        updated = matcher.apply_basic_energies(cards)
        self.assertEqual(updated[0]["name_ko"], "기본 풀 에너지")
        self.assertEqual(updated[0]["category"], "energy")
        self.assertIsNone(updated[0]["collection_no"])
        self.assertIsNone(updated[0]["image_url"])
        self.assertIn("BS2026001767", updated[0]["image_source"])
        self.assertEqual(updated[1]["name_ko"], "기본 풀 에너지")
        self.assertEqual(updated[1]["category"], "energy")
        self.assertIn("BS2026001767", updated[1]["image_source"])
        far = {"card_id": "MC-PSY-Alumi", **blank}
        skipped = matcher.apply_basic_energies([far])
        self.assertIsNone(skipped[0]["name_ko"])
        self.assertIsNone(skipped[0]["image_source"])

    def test_featured_names_wait_until_every_main_card_is_named(self) -> None:
        cards = {
            "MC-353": {"name_ko": "우렁찬꼬리 ex"},
            "MC-562": {"name_ko": None},
        }
        self.assertEqual(matcher.featured_names(["MC-353", "MC-562"], cards), [])
        cards["MC-562"] = {"name_ko": "해피너스 ex"}
        self.assertEqual(
            matcher.featured_names(["MC-353", "MC-562"], cards),
            ["우렁찬꼬리 ex", "해피너스 ex"],
        )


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
        self.assertIsNone(by_id["MC-651"]["category"])
        self.assertIsNone(by_id["MC-651"]["image_url"])
        self.assertIsNone(by_id["MC-651"]["image_source"])
        self.assertEqual(by_id["MC-562"]["category"], "포켓몬")
        self.assertEqual(by_id["MC-PSY"]["category"], "energy")
        self.assertEqual(by_id["MC-GRA-Alumi"]["category"], "energy")
        self.assertEqual(by_id["MC-GRA-Alumi"]["name_ko"], "기본 풀 에너지")
        self.assertIsNone(by_id["MC-PSY-Alumi"]["name_ko"])
        for number in range(736, 743):
            special = by_id[f"MC-{number}"]
            self.assertIsNone(special["name_ko"], special["card_id"])
            self.assertIsNone(special["category"], special["card_id"])
        korean = {"포켓몬", "트레이너스", "에너지"}
        for card in cards:
            if card["name_ko"] and card["collection_no"]:
                self.assertIn(card["category"], korean, card["card_id"])
            elif card["collection_no"]:
                self.assertIsNone(card["category"], card["card_id"])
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


if __name__ == "__main__":
    unittest.main()
