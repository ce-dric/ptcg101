"""화면용 JSON은 한국판 공개 필드만 담는다."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "export_web_data.py"

spec = importlib.util.spec_from_file_location("export_web_data", SCRIPT)
assert spec is not None and spec.loader is not None
export_web = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export_web)


def test_export_lists_101_decks_without_japanese(tmp_path: Path) -> None:
    out = tmp_path / "decks.json"
    payload = export_web.build_payload(ROOT / "data")
    export_web.write_payload(payload, out)
    saved = json.loads(out.read_text(encoding="utf-8"))
    numbers = [deck["deck_no"] for deck in saved["decks"]]
    assert numbers == [f"{number:03d}" for number in range(1, 102)]

    hidden = saved["decks"][-1]
    assert hidden["verification_status"] == "source_missing"
    assert hidden["verification_label"] == "미확인"
    assert hidden["cards"] == []
    assert hidden["kr_deck_code"] is None
    assert hidden["image_url"] is None
    assert hidden["image_status"] == "준비 중"
    assert "확인되지 않았습니다" in hidden["summary_ko"]

    deck_019 = next(deck for deck in saved["decks"] if deck["deck_no"] == "019")
    assert sum(card["quantity"] for card in deck_019["cards"]) == 60
    assert deck_019["kr_deck_code"] is None
    assert all(
        card["name_ko"] is None or ("가" <= card["name_ko"][0] <= "힣")
        for card in deck_019["cards"]
    )
    assert all(card["image_url"] is None for card in deck_019["cards"])
    assert "초" in deck_019["types_ko"]
    assert "해피너스 ex" in deck_019["key_cards_ko"]
    assert export_web.korean_types(["psychic", "fairy", "psychic"]) == ["초"]
    assert export_web.korean_key_cards(
        ["MC-1", "MC-2"],
        {"MC-1": "해피너스 ex", "MC-2": "ハピナスex"},
    ) == ["해피너스 ex"]
    allowed = set(export_web.TYPE_KO.values())
    for deck in saved["decks"]:
        assert set(deck["types_ko"]) <= allowed
        assert deck["image_url"] is None or "pokemon-card.com" not in deck["image_url"]
    assert "i5gN-4zgN-7UdU-lpVO" not in out.read_text(encoding="utf-8")
