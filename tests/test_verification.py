"""60장, 이미지 허락, 한일 구성, 화면용 보내기 검사."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError
from scripts.validate_dataset import main

from ptcg101.dataset import load_dataset
from ptcg101.models import Dataset
from ptcg101.verify import audit, export_public, render_report
from tests.conftest import ROOT, card, dataset_payload, deck

JAPANESE_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9d]")
REPORT = ROOT / "docs" / "verification-report.md"
PUBLIC_JSON = ROOT / "web" / "data" / "decks.json"
PUBLIC_CSV = ROOT / "web" / "data" / "decks.csv"


def test_pending_deck_shorter_than_sixty_is_an_error() -> None:
    dataset = Dataset.model_validate(dataset_payload())
    result = audit(dataset)
    assert any("019" in item and "60" in item for item in result.errors)


def test_full_sixty_has_no_count_error() -> None:
    payload = dataset_payload(
        deck_cards=[{"deck_no": "019", "cards": [{"card_id": "MC-900", "quantity": 60}]}]
    )
    result = audit(Dataset.model_validate(payload))
    assert result.errors == []


def test_source_missing_deck_without_a_list_is_not_a_count_error() -> None:
    payload = dataset_payload(
        decks=[deck(deck_no="101", verification_status="source_missing")],
        cards=[],
        deck_cards=[],
    )
    result = audit(Dataset.model_validate(payload))
    assert result.errors == []
    assert any("101" in item for item in result.gaps)


def test_cli_writes_failure_and_exits_nonzero(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    payload = dataset_payload()
    for name in ("decks", "cards", "deck_cards", "deck_codes"):
        (data_dir / f"{name}.json").write_text(
            json.dumps(payload[name], ensure_ascii=False),
            encoding="utf-8",
        )
    report = tmp_path / "report.md"
    code = main(
        [
            "--data-dir",
            str(data_dir),
            "--report",
            str(report),
            "--json",
            str(tmp_path / "decks.json"),
            "--csv",
            str(tmp_path / "decks.csv"),
            "--date",
            "2026-11-30",
        ]
    )
    text = report.read_text(encoding="utf-8")
    assert code == 1
    assert "60" in text
    assert "한일" in text
    assert JAPANESE_RE.search(text) is None


def test_checked_in_report_and_export_match_the_dataset() -> None:
    dataset = load_dataset(ROOT / "data")
    result = audit(dataset)
    assert result.errors == []
    report = render_report(dataset, generated_on="2026-11-30")
    public_json, public_csv = export_public(dataset)
    assert REPORT.read_text(encoding="utf-8") == report
    assert PUBLIC_JSON.read_text(encoding="utf-8") == public_json
    assert PUBLIC_CSV.read_text(encoding="utf-8") == public_csv
    assert "한일" in report
    assert "확인 전" in report
    assert "준비 중" in report
    assert "name_ja" not in report
    assert "name_ja" not in public_json
    assert "assets.pokemon-card.com" not in public_json
    assert JAPANESE_RE.search(report) is None
    assert JAPANESE_RE.search(public_json) is None
    assert JAPANESE_RE.search(public_csv) is None
    header = public_csv.splitlines()[0]
    assert header.startswith("deck_no,card_id,")
    public = json.loads(public_json)
    assert len(public["decks"]) == 100
    assert all(sum(deck["category_counts"].values()) == 60 for deck in public["decks"])


def test_schema_still_rejects_a_japanese_image_url() -> None:
    with pytest.raises(ValidationError):
        Dataset.model_validate(
            dataset_payload(
                cards=[
                    card(
                        image_url="https://www.pokemon-card.com/assets/card.png",
                        image_source="https://www.pokemon-card.com/assets/card.png",
                        image_permission="granted",
                    )
                ]
            )
        )
