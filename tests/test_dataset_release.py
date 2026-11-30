"""데이터셋 공개 문서는 저장소 공개나 확정 예시를 넣지 않는다."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "dataset-release.md"
KANA = re.compile(r"[\u3040-\u30ff\uff66-\uff9d\u4e00-\u9fff]")


def test_dataset_release_note_states_limits() -> None:
    text = DOC.read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "docs/dataset-release.md" in readme
    assert "저장소는 공개되어 있고" in text
    assert "https://ce-dric.github.io/ptcg101/" in text
    assert "사용자 도메인은 붙이지 않았다" in text
    assert "비공식" in text
    assert "카드 이미지 파일은 커밋하지 않는다" in text
    for status in ("pending", "verified", "mismatch", "source_missing"):
        assert status in text
    assert "i5gN-4zgN-7UdU-lpVO" not in text
    assert "22/19/19" not in text
    assert KANA.search(text) is None
    assert "pokemon-card.com" not in text
