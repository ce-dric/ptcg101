"""한국판 이미지가 없는 카드 목록과 제보 템플릿."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "missing_images.py"


def load_module():
    spec = importlib.util.spec_from_file_location("missing_images", SCRIPT)
    if spec is None or spec.loader is None:
        raise AssertionError(f"스크립트를 불러올 수 없습니다: {SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ClassifyCardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_empty_image_url_is_missing(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "collection_no": "562/742",
                "name_ko": "해피너스 ex",
                "image_url": "  ",
                "image_source": "",
                "image_permission": "pending",
            }
        )
        self.assertEqual(status, "missing")

    def test_japanese_official_image_is_rejected(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://www.pokemon-card.com/assets/images/card/mc/562.png",
                "image_source": "https://www.pokemon-card.com/ex/mc/list/019",
                "image_permission": "granted",
            }
        )
        self.assertEqual(status, "japanese")

    def test_japanese_unofficial_database_is_rejected(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://pokecahack.com/mc/562.png",
                "image_source": "pokecahack",
                "image_permission": "pending",
            }
        )
        self.assertEqual(status, "japanese")

    def test_source_text_marked_japanese_is_rejected(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://example.com/card.png",
                "image_source": "일본 공식 카드 페이지",
                "image_permission": "pending",
            }
        )
        self.assertEqual(status, "japanese")

    def test_korean_official_image_with_permission_is_ready(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://pokemoncard.co.kr/cards/MC-562.png",
                "image_source": "https://pokemoncard.co.kr/card/detail/MC-562",
                "image_permission": "granted",
            }
        )
        self.assertEqual(status, "ready")

    def test_pokemonkorea_host_is_korean(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://new.pokemonkorea.co.kr/card/images/MC-562.png",
                "image_source": "한국 공식 제품 페이지",
                "image_permission": "official",
            }
        )
        self.assertEqual(status, "ready")

    def test_unknown_permission_is_not_ready(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://pokemoncard.co.kr/cards/MC-562.png",
                "image_source": "한국 공식 카드 DB",
                "image_permission": "allowed",
            }
        )
        self.assertEqual(status, "permission_pending")

    def test_user_report_with_permission_is_ready(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://example.com/happy.png",
                "image_source": "사용자 제보",
                "image_permission": "granted",
            }
        )
        self.assertEqual(status, "ready")

    def test_korean_url_pending_permission_is_not_ready(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://pokemoncard.co.kr/cards/MC-562.png",
                "image_source": "한국 공식 카드 DB",
                "image_permission": "pending",
            }
        )
        self.assertEqual(status, "permission_pending")

    def test_unknown_source_is_not_treated_as_korean(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://example.com/card.png",
                "image_source": "https://example.com/card.png",
                "image_permission": "granted",
            }
        )
        self.assertEqual(status, "source_unverified")

    def test_denied_permission_stays_unusable(self):
        status = self.mod.classify_card(
            {
                "card_id": "MC-562",
                "image_url": "https://pokemoncard.co.kr/cards/MC-562.png",
                "image_source": "한국 공식 카드 DB",
                "image_permission": "denied",
            }
        )
        self.assertEqual(status, "permission_pending")


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_report_lists_gaps_in_korean_and_hides_japanese_names(self):
        cards = [
            {
                "card_id": "MC-010",
                "collection_no": "010/742",
                "name_ko": "",
                "name_ja": "ピカチュウex",
                "category": "포켓몬",
                "image_url": "",
                "image_source": "",
                "image_permission": "pending",
            },
            {
                "card_id": "MC-562",
                "collection_no": "562/742",
                "name_ko": "해피너스 ex",
                "name_ja": "ハピナスex",
                "category": "포켓몬",
                "image_url": "https://www.pokemon-card.com/assets/562.png",
                "image_source": "https://www.pokemon-card.com/ex/mc/list/019",
                "image_permission": "pending",
            },
        ]
        deck_cards = [
            {"deck_no": "019", "card_id": "MC-562", "quantity": 1},
            {"deck_no": "003", "cards": [{"card_id": "MC-010", "quantity": 2}]},
        ]
        report = self.mod.render_report(cards, deck_cards, generated_on="2026-11-30")

        self.assertIn("한국판 이미지 미확보 카드", report)
        self.assertIn("일본판 카드 이미지는 제보 대상이 아닙니다", report)
        self.assertIn("카드명 미확인", report)
        self.assertIn("MC-010", report)
        self.assertIn("003", report)
        self.assertIn("019", report)
        self.assertIn("해피너스 ex", report)
        self.assertNotIn("ピカチュウex", report)
        self.assertNotIn("ハピナスex", report)
        self.assertIn("이미지 없음", report)
        self.assertIn("일본판 이미지", report)
        japanese_section = report.split("## 일본판 이미지", 1)[1]
        self.assertIn("MC-562", japanese_section)
        self.assertNotIn("https://www.pokemon-card.com/assets/562.png", report)

    def test_nested_and_flat_card_files(self):
        mod = self.mod
        self.assertEqual(
            mod.load_cards_payload({"cards": [{"card_id": "MC-1"}]}),
            [{"card_id": "MC-1"}],
        )
        self.assertEqual(mod.load_cards_payload([{"card_id": "MC-2"}]), [{"card_id": "MC-2"}])

    def test_single_deck_object_is_indexed(self):
        index = self.mod.decks_by_card({"deck_no": "019", "cards": [{"card_id": "MC-562", "quantity": 1}]})
        self.assertEqual(index["MC-562"], ["019"])

    def test_null_korean_name_and_energy_category_stay_korean(self):
        card = {
            "card_id": "MC-DAR",
            "collection_no": None,
            "name_ko": None,
            "name_ja": "基本【悪】エネルギー",
            "category": "energy",
            "image_url": None,
            "image_source": None,
            "image_permission": "pending",
        }
        self.assertEqual(self.mod.classify_card(card), "missing")
        report = self.mod.render_report([card], [], "2026-11-30")
        self.assertIn("카드명 미확인", report)
        self.assertIn("| 에너지 |", report)
        self.assertIn("| 미확정 |", report)
        self.assertNotIn("energy", report)
        self.assertNotIn("pending", report)
        self.assertNotIn("基本", report)
        self.assertNotIn("エネルギー", report)

    def test_missing_data_file_writes_placeholder(self):
        mod = self.mod
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "docs" / "missing-images.md"
            code = mod.generate(cards_path=root / "data" / "cards.json", out_path=out, generated_on="2026-11-30")
            text = out.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("data/cards.json", text)
        self.assertIn("없습니다", text)
        self.assertIn("일본판 카드 이미지는 제보 대상이 아닙니다", text)

    def test_cli_writes_report_from_cards_json(self):
        mod = self.mod
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cards_path = root / "cards.json"
            cards_path.write_text(
                json.dumps(
                    [
                        {
                            "card_id": "MC-001",
                            "collection_no": "001/742",
                            "name_ko": "테스트몬",
                            "category": "포켓몬",
                            "image_url": "",
                            "image_source": "",
                            "image_permission": "pending",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            out = root / "missing-images.md"
            code = mod.main(["--cards", str(cards_path), "--out", str(out), "--date", "2026-11-30"])
            text = out.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("MC-001", text)
        self.assertIn("테스트몬", text)
        self.assertIn("이미지 없음", text)


class RealDatasetTests(unittest.TestCase):
    def test_checked_in_report_matches_cards_and_hides_japanese(self):
        cards_path = ROOT / "data" / "cards.json"
        report_path = ROOT / "docs" / "missing-images.md"
        if not cards_path.exists():
            self.skipTest("data/cards.json 없음")
        mod = load_module()
        cards = json.loads(cards_path.read_text(encoding="utf-8"))
        deck_path = ROOT / "data" / "deck_cards.json"
        deck_cards = json.loads(deck_path.read_text(encoding="utf-8")) if deck_path.exists() else []
        expected = mod.render_report(cards, deck_cards, "2026-11-30")
        self.assertEqual(report_path.read_text(encoding="utf-8"), expected)
        self.assertIsNone(re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", expected))
        self.assertNotIn("pokemon-card.com", expected)
        self.assertNotIn("pokecahack.com", expected)
        self.assertIn(mod.SUBMISSION_NOTE, expected)


class IssueTemplateTests(unittest.TestCase):
    def test_card_photo_template_rejects_japanese_images(self):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / "card-photo-report.yml").read_text(encoding="utf-8")
        self.assertIn("카드 번호", text)
        self.assertIn("사진", text)
        self.assertIn("촬영자", text)
        self.assertIn("이용 허락", text)
        self.assertIn("출처", text)
        self.assertIn("일본판", text)
        self.assertIn("required: true", text)

    def test_error_report_template_is_korean(self):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / "error-report.yml").read_text(encoding="utf-8")
        self.assertIn("오류", text)
        self.assertIn("덱 번호", text)
        self.assertIn("한국판", text)
        self.assertIn("일본판", text)


if __name__ == "__main__":
    unittest.main()
