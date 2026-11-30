"""collect_jp_decks 변환 규칙과 커밋된 데이터셋을 검사한다."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import collect_jp_decks as collector  # noqa: E402


def card_row(official_id: str, name: str, count: int) -> dict:
    return {
        "card": {
            "id": official_id,
            "name": name,
            "image": {"url": "https://example.invalid/cards/" + official_id + ".png"},
        },
        "count": count,
    }


def feed_entry(deck_no: str, rows: list[dict], main_ids: list[str] | None = None) -> dict:
    number = int(deck_no)
    return {
        "id": deck_no,
        "deckNum": number,
        "deckType": [
            {"id": "psychic", "name": "超"},
            {"id": "psychic", "name": "超"},
        ],
        "mainCards": [{"id": official_id} for official_id in (main_ids or [])],
        "cards": rows,
    }


def one_full_deck(deck_no: str = "019") -> dict:
    """60장이 되는 최소 구성. 이미지 주소가 있어도 결과에 남으면 안 된다."""
    rows = [
        card_row("MC_562_Normal", "ハピナスex", 40),
        card_row("MC_639_Normal", "エネルギー転送", 4),
        card_row("MC_PSY_Normal", "基本【超】エネルギー", 16),
    ]
    return feed_entry(deck_no, rows, ["MC_562_Normal"])


class TransformTests(unittest.TestCase):
    def test_card_ids_and_collection_numbers(self) -> None:
        self.assertEqual(collector.card_id_from_official("MC_562_Normal"), "MC-562")
        self.assertEqual(collector.collection_no_for("MC-562"), "562/742")
        self.assertEqual(collector.card_id_from_official("MC_001_Normal"), "MC-001")
        self.assertEqual(collector.collection_no_for("MC-001"), "001/742")
        self.assertEqual(collector.card_id_from_official("MC_085_Alumi"), "MC-085-Alumi")
        self.assertEqual(collector.collection_no_for("MC-085-Alumi"), "085/742")
        self.assertEqual(collector.card_id_from_official("MC_750_YWG135N"), "MC-750-YWG135N")
        self.assertEqual(collector.collection_no_for("MC-750-YWG135N"), "750/742")
        self.assertEqual(collector.card_id_from_official("MC_765_K254"), "MC-765-K254")
        self.assertIsNone(collector.collection_no_for("MC-PSY"))
        self.assertIsNone(collector.collection_no_for("MC-PSY-Alumi"))
        self.assertEqual(collector.category_for("MC-PSY"), "energy")
        self.assertEqual(collector.category_for("MC-FIR-Alumi"), "energy")
        self.assertIsNone(collector.category_for("MC-639"))

    def test_feed_drops_images_codes_and_japanese_display_names(self) -> None:
        raw = [one_full_deck(f"{number:03d}") for number in range(1, 101)]
        # 019만 대표 카드가 있는 구성으로 두고, 나머지는 같은 60장 구성이다.
        decks, cards, deck_cards, meta = collector.transform_feed(raw)
        blob = json.dumps(
            {"decks": decks, "cards": cards, "deck_cards": deck_cards},
            ensure_ascii=False,
        )
        self.assertNotIn("example.invalid", blob)
        self.assertNotIn(".png", blob)
        self.assertNotIn(collector.MOCK_DECK_CODE, blob)
        self.assertNotIn("assets.pokemon-card.com", blob)
        self.assertEqual(meta["jp_feed_url"], collector.FEED_URL)
        deck = next(item for item in decks if item["deck_no"] == "019")
        self.assertEqual(deck["featured_pokemon"], [])
        self.assertIsNone(deck["kr_deck_code"])
        self.assertEqual(deck["verification_status"], "pending")
        self.assertEqual(deck["total_cards"], 60)
        self.assertEqual(deck["jp_source"], "https://www.pokemon-card.com/ex/mc/list/019")
        self.assertNotIn("pokemon_count", deck)
        by_id = {card["card_id"]: card for card in cards}
        self.assertIsNone(by_id["MC-562"]["name_ko"])
        self.assertEqual(by_id["MC-562"]["name_ja"], "ハピナスex")
        self.assertIsNone(by_id["MC-562"]["image_url"])
        self.assertIsNone(by_id["MC-562"]["category"])
        self.assertEqual(by_id["MC-562"]["collection_no"], "562/742")
        self.assertIsNone(by_id["MC-639"]["category"])
        self.assertEqual(by_id["MC-PSY"]["category"], "energy")
        self.assertIsNone(by_id["MC-PSY"]["collection_no"])
        self.assertEqual(meta["decks"][18]["main_card_ids"], ["MC-562"])
        self.assertEqual(meta["decks"][18]["deck_type_ids"], ["psychic"])
        quantities = {row["card_id"]: row["quantity"] for row in deck_cards[18]["cards"]}
        self.assertEqual(quantities, {"MC-562": 40, "MC-639": 4, "MC-PSY": 16})

    def test_same_number_variants_stay_separate_cards(self) -> None:
        rows = [
            card_row("MC_085_Normal", "メガリザードンYex", 30),
            card_row("MC_085_Alumi", "メガリザードンYex", 30),
        ]
        raw = [one_full_deck(f"{number:03d}") for number in range(1, 101)]
        raw[0] = feed_entry("001", rows, ["MC_085_Alumi", "MC_085_Alumi"])
        _decks, cards, deck_cards, meta = collector.transform_feed(raw)
        ids = {card["card_id"] for card in cards}
        self.assertIn("MC-085", ids)
        self.assertIn("MC-085-Alumi", ids)
        self.assertEqual(
            [row["card_id"] for row in deck_cards[0]["cards"]],
            ["MC-085", "MC-085-Alumi"],
        )
        self.assertEqual(meta["decks"][0]["main_card_ids"], ["MC-085-Alumi"])

    def test_rejects_deck_that_is_not_sixty_cards(self) -> None:
        raw = [one_full_deck(f"{number:03d}") for number in range(1, 101)]
        raw[4]["cards"][0]["count"] = 39
        with self.assertRaises(ValueError):
            collector.transform_feed(raw)

    def test_html_parser_reads_deck_section_without_keeping_image_url(self) -> None:
        html = """
        <section id="deck">
          <ul>
            <li class="detail_deck_item">
              <img src="https://example.invalid/MC_562_Normal.png" alt="ハピナスex">
              <p class="detail_deck_item_number">1枚</p>
            </li>
            <li class="detail_deck_item">
              <img src="https://example.invalid/MC_PSY_Normal.png" alt="基本【超】エネルギー">
              <p class="detail_deck_item_number">19枚</p>
            </li>
          </ul>
        </section>
        """
        parsed = collector.parse_deck_html(html)
        self.assertEqual(
            parsed,
            [
                ("MC_562_Normal", 1, "ハピナスex"),
                ("MC_PSY_Normal", 19, "基本【超】エネルギー"),
            ],
        )
        rows = collector.html_rows_as_deck_cards(parsed)
        blob = json.dumps(rows, ensure_ascii=False)
        self.assertNotIn("example.invalid", blob)
        self.assertEqual(rows[0]["card_id"], "MC-562")
        self.assertEqual(rows[1]["quantity"], 19)


class PreserveKoreanFieldsTests(unittest.TestCase):
    def test_keeps_korean_name_and_drops_image_file_url(self) -> None:
        cards = [collector.blank_card("MC-562", "ハピナスex")]
        decks = [{"deck_no": "019", "featured_pokemon": []}]
        deck_cards = [
            {"deck_no": "019", "cards": [{"card_id": "MC-562", "quantity": 1}]}
        ]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "cards.json").write_text(
                json.dumps(
                    [
                        {
                            "card_id": "MC-562",
                            "name_ja": "ハピナスex",
                            "name_ko": "해피너스 ex",
                            "category": "포켓몬",
                            "image_url": "https://pokemoncard.co.kr/cards/MC_562.webp",
                            "image_source": "https://pokemoncard.co.kr/cards/detail/BS2026001562",
                            "image_permission": "pending",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            (out / "decks.json").write_text(
                json.dumps([{"deck_no": "019", "featured_pokemon": ["해피너스 ex"]}]),
                encoding="utf-8",
            )
            collector.preserve_korean_fields(cards, decks, deck_cards, out)
        self.assertEqual(cards[0]["name_ko"], "해피너스 ex")
        self.assertEqual(cards[0]["category"], "포켓몬")
        self.assertIsNone(cards[0]["image_url"])
        self.assertEqual(
            cards[0]["image_source"],
            "https://pokemoncard.co.kr/cards/detail/BS2026001562",
        )
        self.assertEqual(decks[0]["featured_pokemon"], ["해피너스 ex"])

    def test_drops_korean_name_when_mapping_key_changes(self) -> None:
        cards = [collector.blank_card("MC-562", "다른이름")]
        decks = [{"deck_no": "019", "featured_pokemon": []}]
        deck_cards = [
            {"deck_no": "019", "cards": [{"card_id": "MC-562", "quantity": 1}]}
        ]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "cards.json").write_text(
                json.dumps(
                    [
                        {
                            "card_id": "MC-562",
                            "name_ja": "ハピナスex",
                            "name_ko": "해피너스 ex",
                            "category": "포켓몬",
                            "image_source": "https://pokemoncard.co.kr/cards/detail/BS2026001562",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            (out / "decks.json").write_text(
                json.dumps([{"deck_no": "019", "featured_pokemon": ["해피너스 ex"]}]),
                encoding="utf-8",
            )
            collector.preserve_korean_fields(cards, decks, deck_cards, out)
        self.assertIsNone(cards[0]["name_ko"])
        self.assertEqual(decks[0]["featured_pokemon"], [])


class CommittedDatasetTests(unittest.TestCase):
    def test_committed_files_match_rules(self) -> None:
        decks = json.loads((ROOT / "data" / "decks.json").read_text(encoding="utf-8"))
        cards = json.loads((ROOT / "data" / "cards.json").read_text(encoding="utf-8"))
        deck_cards = json.loads((ROOT / "data" / "deck_cards.json").read_text(encoding="utf-8"))
        meta = json.loads((ROOT / "data" / "jp" / "deck_meta.json").read_text(encoding="utf-8"))
        collector.validate_dataset(decks, cards, deck_cards)
        self.assertEqual(len(decks), 100)
        self.assertEqual(len(meta["decks"]), 100)
        self.assertEqual(meta["collection_denominator"], 742)
        main_counts = [len(item["main_card_ids"]) for item in meta["decks"]]
        self.assertEqual(main_counts.count(2), 97)
        self.assertEqual(main_counts.count(1), 3)
        single = [item["deck_no"] for item in meta["decks"] if len(item["main_card_ids"]) == 1]
        self.assertEqual(single, ["041", "083", "100"])
        energy = [card for card in cards if card["category"] == "energy"]
        numbered = [card for card in cards if card["collection_no"]]
        self.assertEqual(len(energy), 16)
        self.assertEqual(len(numbered), len(cards) - 16)
        self.assertTrue(all(card["collection_no"].endswith("/742") for card in numbered))
        # 시안에 있던 분류별 장수를 확정값으로 넣지 않는다.
        blob = (ROOT / "data" / "decks.json").read_text(encoding="utf-8")
        self.assertNotIn("포켓몬", blob)
        self.assertNotIn(collector.MOCK_DECK_CODE, blob)


if __name__ == "__main__":
    unittest.main()
