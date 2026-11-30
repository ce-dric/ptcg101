"""덱 운영 가이드는 한국어 초안이고, 일본어 원문과 일본판 이미지를 담지 않는다."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE_DIR = ROOT / "data" / "guides"
DECKS = ("001", "002", "004", "010", "016", "019", "022", "028", "036", "040")
JAPANESE_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9d]")
CARD_ID_RE = re.compile(r"MC-[A-Z0-9]+(?:-[A-Za-z0-9]+)*")


def load_json(name: str):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def guide_text(deck_no: str) -> str:
    return (GUIDE_DIR / f"{deck_no}.md").read_text(encoding="utf-8")


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("| MC-"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


class DeckGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = {card["card_id"]: card for card in load_json("cards.json")}
        cls.decks = {
            deck["deck_no"]: {line["card_id"]: line["quantity"] for line in deck["cards"]}
            for deck in load_json("deck_cards.json")
        }
        cls.japanese_names = [
            card["name_ja"]
            for card in cls.cards.values()
            if card.get("name_ja") and len(card["name_ja"]) >= 2
        ]

    def test_ten_guides_include_019(self):
        found = sorted(path.stem for path in GUIDE_DIR.glob("[0-9][0-9][0-9].md"))
        self.assertEqual(found, sorted(DECKS))
        self.assertIn("019", found)

    def test_each_guide_is_korean_and_marks_unmapped_cards(self):
        for deck_no in DECKS:
            text = guide_text(deck_no)
            with self.subTest(deck_no=deck_no):
                self.assertTrue(text.startswith(f"# No.{deck_no} "))
                self.assertIn("unverified", text)
                self.assertIn("미매핑", text)
                self.assertIn("준비 중", text)
                self.assertIn("일본판 이미지는 쓰지 않는다", text)
                self.assertIn(
                    f"https://www.pokemon-card.com/ex/mc/list/{deck_no}",
                    text,
                )
                self.assertIsNone(JAPANESE_RE.search(text))
                self.assertNotIn("assets.pokemon-card.com", text)
                self.assertNotIn(".png", text)
                self.assertNotIn(".jpg", text)
                for name_ja in self.japanese_names:
                    self.assertNotIn(name_ja, text)

    def test_table_matches_deck_list_and_stored_korean_name(self):
        for deck_no in DECKS:
            text = guide_text(deck_no)
            rows = table_rows(text)
            with self.subTest(deck_no=deck_no):
                self.assertGreaterEqual(len(rows), 4)
                seen = set()
                for cells in rows:
                    self.assertEqual(len(cells), 5)
                    card_id, collection_no, quantity, name_ko, _role = cells
                    self.assertNotIn(card_id, seen)
                    seen.add(card_id)
                    card = self.cards[card_id]
                    self.assertEqual(name_ko, card["name_ko"] or "미매핑")
                    self.assertIn(card_id, self.decks[deck_no])
                    self.assertEqual(int(quantity), self.decks[deck_no][card_id])
                    expected = card["collection_no"] or "없음"
                    self.assertEqual(collection_no, expected)
                for card_id in CARD_ID_RE.findall(text):
                    self.assertIn(card_id, self.decks[deck_no])


if __name__ == "__main__":
    unittest.main()
