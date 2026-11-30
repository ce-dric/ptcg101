"""한국 덱 코드는 확인 전에 저장하지 않는다."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "generate_deck_codes.py"
DOC = ROOT / "docs" / "deck-code.md"

spec = importlib.util.spec_from_file_location("generate_deck_codes", SCRIPT)
assert spec is not None and spec.loader is not None
deck_code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deck_code)


def test_shape_matches_the_official_success_check() -> None:
    assert deck_code.is_deck_code_shape("vqvQ-LtHf-zBuI-kt8B")
    assert not deck_code.is_deck_code_shape("vqvQ-LtHf-zBuI")
    assert not deck_code.is_deck_code_shape("vqvQ-LtHf-zBuI-kt8B-extra")
    assert not deck_code.is_deck_code_shape("vqvq_lthf_zbui_kt8b")


def test_stored_code_keeps_case() -> None:
    shown = "vqvQ-LtHf-zBuI-kt8B"
    assert deck_code.same_stored_code(shown, shown)
    assert not deck_code.same_stored_code(shown, shown.lower())


def test_code_is_stored_only_after_composition_matches() -> None:
    shown = "vqvQ-LtHf-zBuI-kt8B"
    assert deck_code.code_to_store(shown, composition_matches=False) is None
    assert deck_code.code_to_store(None, composition_matches=True) is None
    assert deck_code.code_to_store("not-a-code", composition_matches=True) is None
    assert deck_code.code_to_store(shown.lower(), composition_matches=True) == shown.lower()
    assert deck_code.code_to_store(shown, composition_matches=True) == shown


def test_script_does_not_call_the_network_and_exits_2() -> None:
    source = SCRIPT.read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "httpx", "socket", "save_dec_recipe"):
        assert banned not in source
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "자동 등록은 하지 않았고" in result.stderr


def test_deck_code_doc_records_the_manual_conclusion() -> None:
    text = DOC.read_text(encoding="utf-8")
    assert "결론은 **수동**이다." in text
    assert "접근불가" in text
    assert "No.019" in text
    assert "i5gN-4zgN-7UdU-lpVO" in text
    assert "data/" in text
