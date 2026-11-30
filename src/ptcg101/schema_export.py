"""Pydantic 모델에서 data/schema JSON Schema 를 만든다."""

from __future__ import annotations

import json
from pathlib import Path

from ptcg101.models import Card, Deck, DeckCards, DeckCode

SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"
MODELS = {
    "decks.schema.json": ("decks.json", Deck),
    "cards.schema.json": ("cards.json", Card),
    "deck_cards.schema.json": ("deck_cards.json", DeckCards),
    "deck_codes.schema.json": ("deck_codes.json", DeckCode),
}


def schema_documents() -> dict[str, dict[str, object]]:
    documents: dict[str, dict[str, object]] = {}
    for filename, (title, model) in MODELS.items():
        documents[filename] = {
            "$schema": SCHEMA_DIALECT,
            "title": title,
            "type": "array",
            "items": model.model_json_schema(),
        }
    return documents


def write_schemas(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for filename, document in schema_documents().items():
        path = directory / filename
        path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
