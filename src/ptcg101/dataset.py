"""data/ 아래 네 JSON 파일을 읽는다."""

from __future__ import annotations

import json
from pathlib import Path

from ptcg101.models import Dataset

FILE_FIELDS = (
    ("decks", "decks.json"),
    ("cards", "cards.json"),
    ("deck_cards", "deck_cards.json"),
    ("deck_codes", "deck_codes.json"),
)


def load_dataset(data_dir: Path) -> Dataset:
    payload: dict[str, object] = {}
    for field, filename in FILE_FIELDS:
        path = data_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"{path} 파일이 없습니다.")
        with path.open(encoding="utf-8-sig") as handle:
            data = json.load(handle)
        if not isinstance(data, list):
            raise ValueError(f"{filename}은 JSON 배열이어야 합니다.")
        payload[field] = data
    return Dataset.model_validate(payload)
