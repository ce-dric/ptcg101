"""출시 전 점검 문서는 현재 데이터와 모순되지 않는다."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "docs" / "qa.md"
KANA = re.compile(r"[\u3040-\u30ff\uff66-\uff9d\u4e00-\u9fff]")


def test_qa_checklist_matches_the_dataset() -> None:
    text = QA.read_text(encoding="utf-8")
    cards = json.loads((ROOT / "data" / "cards.json").read_text(encoding="utf-8"))
    rows = cards["cards"] if isinstance(cards, dict) else cards
    named = sum(1 for card in rows if card.get("name_ko"))
    missing = len(rows) - named

    assert str(named) in text
    assert str(missing) in text
    assert "docs/qa.md" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert "저장소는 공개되어 있고" in text
    assert "https://ce-dric.github.io/ptcg101/" in text
    assert "사용자 도메인은 붙이지 않았다" in text
    assert "i5gN-4zgN-7UdU-lpVO" not in text
    assert "22/19/19" not in text
    assert KANA.search(text) is None
    assert "pokemon-card.com" not in text
    for marker in ("#34", "#35", "#36", "#38", "pending", "준비 중"):
        assert marker in text
