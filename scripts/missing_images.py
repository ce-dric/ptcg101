"""한국판 이미지가 없는 카드를 docs/missing-images.md로 정리한다.

표시할 수 있는 이미지는 출처가 한국판이고 이용 허락이 끝난 것만이다.
일본판 이미지 주소는 문서에 적지 않는다.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


# 스키마의 image_permission 중 화면에 쓸 수 있는 값. pending·denied는 준비 중이다.
READY_PERMISSIONS = {"granted", "official"}
JP_HOSTS = ("pokemon-card.com", "pokecahack.com")
KO_HOSTS = ("pokemoncard.co.kr", "pokemonkorea.co.kr")
JP_TEXT = ("일본",)
KO_TEXT = ("한국 공식", "국내", "사용자 제보", "실물")
SUBMISSION_NOTE = "일본판 카드 이미지는 제보 대상이 아닙니다."
CATEGORY_KO = {
    "energy": "에너지",
    "pokemon": "포켓몬",
    "trainer": "트레이너스",
    "trainers": "트레이너스",
}
PERMISSION_KO = {
    "pending": "미확정",
    "granted": "허락됨",
    "official": "공식",
    "denied": "거절",
}

SECTION_TITLES = {
    "missing": "이미지 없음",
    "japanese": "일본판 이미지",
    "source_unverified": "출처 미확인",
    "permission_pending": "이용 허락 미확정",
}
SECTION_ORDER = ("missing", "japanese", "source_unverified", "permission_pending")


def classify_card(card: dict) -> str:
    region = source_region(card)
    url = (card.get("image_url") or "").strip()
    permission = (card.get("image_permission") or "").strip().lower()
    if region == "ja":
        return "japanese"
    if not url:
        return "missing"
    if region != "ko":
        return "source_unverified"
    if permission in READY_PERMISSIONS:
        return "ready"
    return "permission_pending"


def source_region(card: dict) -> str:
    url = card.get("image_url") or ""
    source = card.get("image_source") or ""
    blob = f"{url} {source}".lower()
    raw = f"{url} {source}"
    if any(host in blob for host in JP_HOSTS) or any(text in raw for text in JP_TEXT):
        return "ja"
    if any(host in blob for host in KO_HOSTS) or any(text in raw for text in KO_TEXT):
        return "ko"
    if url.strip():
        return "unknown"
    return "none"


def load_cards_payload(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        cards = payload.get("cards")
        if isinstance(cards, list):
            return cards
    raise ValueError("cards.json은 카드 배열이거나 cards 배열을 가진 객체여야 합니다.")


def load_deck_payload(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        if payload.get("deck_no") and isinstance(payload.get("cards"), list):
            return [payload]
        for key in ("decks", "deck_cards"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    raise ValueError("deck_cards.json 형식을 알 수 없습니다.")


def decks_by_card(deck_cards) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    if not deck_cards:
        return found
    for item in load_deck_payload(deck_cards):
        if not isinstance(item, dict):
            continue
        deck_no = str(item.get("deck_no") or "").strip()
        nested = item.get("cards")
        pairs = []
        if isinstance(nested, list):
            pairs = [(deck_no, str(card.get("card_id") or "").strip()) for card in nested if isinstance(card, dict)]
        elif item.get("card_id"):
            pairs = [(deck_no, str(item.get("card_id")).strip())]
        for deck, card_id in pairs:
            if not card_id:
                continue
            decks = found.setdefault(card_id, [])
            if deck and deck not in decks:
                decks.append(deck)
    for decks in found.values():
        decks.sort()
    return found


def render_report(cards, deck_cards, generated_on: str) -> str:
    card_list = load_cards_payload(cards)
    deck_index = decks_by_card(deck_cards)
    grouped = {status: [] for status in ("ready", *SECTION_ORDER)}
    for card in card_list:
        if not isinstance(card, dict):
            continue
        grouped[classify_card(card)].append(card)

    lines = [
        "# 한국판 이미지 미확보 카드",
        "",
        "이 목록은 `data/cards.json`을 읽어 자동으로 만듭니다. 사이트에 보여줄 이미지는 한국판만 씁니다.",
        "카드명이 '카드명 미확인'이면 한국판 이름이 아직 연결되지 않은 카드입니다. 일본판 이름은 적지 않습니다.",
        SUBMISSION_NOTE,
        "한국판 실물 사진을 제보할 때는 카드 번호, 사진, 촬영자, 이용 허락, 출처를 이슈 템플릿에 적어 주세요.",
        "",
        f"- 생성 기준일: {generated_on}",
        f"- 전체 카드: {len(card_list)}",
        f"- 표시 가능: {len(grouped['ready'])}",
        f"- 이미지 없음: {len(grouped['missing'])}",
        f"- 일본판 이미지: {len(grouped['japanese'])}",
        f"- 출처 미확인: {len(grouped['source_unverified'])}",
        f"- 이용 허락 미확정: {len(grouped['permission_pending'])}",
        "",
    ]
    for status in SECTION_ORDER:
        lines.append(f"## {SECTION_TITLES[status]}")
        lines.append("")
        lines.append(_section_intro(status))
        lines.append("")
        rows = sorted(grouped[status], key=lambda card: str(card.get("card_id") or ""))
        if not rows:
            lines.append("해당 카드 없음.")
            lines.append("")
            continue
        lines.extend(_table(rows, deck_index))
        lines.append("")
    lines.extend(
        [
            "## 다시 생성",
            "",
            "```bash",
            "python scripts/missing_images.py",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def generate(cards_path: Path, out_path: Path, generated_on: str, deck_cards_path: Path | None = None) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not cards_path.exists():
        out_path.write_text(_missing_data_report(generated_on), encoding="utf-8")
        return 0
    cards = json.loads(cards_path.read_text(encoding="utf-8"))
    deck_cards = []
    if deck_cards_path is not None and deck_cards_path.exists():
        deck_cards = json.loads(deck_cards_path.read_text(encoding="utf-8"))
    out_path.write_text(render_report(cards, deck_cards, generated_on), encoding="utf-8")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="한국판 이미지가 없는 카드 목록을 만듭니다.")
    parser.add_argument("--cards", default="data/cards.json", help="cards.json 경로")
    parser.add_argument("--deck-cards", default="data/deck_cards.json", help="deck_cards.json 경로")
    parser.add_argument("--out", default="docs/missing-images.md", help="출력 마크다운 경로")
    parser.add_argument("--date", default=None, help="생성 기준일 YYYY-MM-DD")
    args = parser.parse_args(argv)
    generated_on = args.date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return generate(
        cards_path=Path(args.cards),
        out_path=Path(args.out),
        generated_on=generated_on,
        deck_cards_path=Path(args.deck_cards),
    )


def _missing_data_report(generated_on: str) -> str:
    return "\n".join(
        [
            "# 한국판 이미지 미확보 카드",
            "",
            f"- 생성 기준일: {generated_on}",
            "- `data/cards.json` 파일이 없습니다. 카드 데이터가 저장소에 들어온 뒤 이 문서를 다시 만듭니다.",
            "",
            SUBMISSION_NOTE,
            "한국판 실물 사진만 제보할 수 있습니다. 카드 번호, 사진, 촬영자, 이용 허락, 출처가 필요합니다.",
            "",
            "## 다시 생성",
            "",
            "```bash",
            "python scripts/missing_images.py",
            "```",
            "",
        ]
    )


def _section_intro(status: str) -> str:
    if status == "japanese":
        return "일본판 이미지가 기록되어 있어도 한국판 대신 쓰지 않습니다. 화면에는 준비 중으로 두고, 일본판 이미지는 제보로 받지 않습니다."
    if status == "missing":
        return "한국판 이미지 주소가 없습니다."
    if status == "source_unverified":
        return "주소는 있으나 한국판 출처로 확인되지 않았습니다. 확인 전에는 표시하지 않습니다."
    return "한국판 출처로 보이지만 이용 허락이 끝나지 않았습니다. 허락 전에는 표시하지 않습니다."


def _table(cards: list[dict], deck_index: dict[str, list[str]]) -> list[str]:
    lines = [
        "| 카드 ID | 컬렉션 번호 | 카드명 | 분류 | 이용 허락 | 출처 | 사용 덱 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for card in cards:
        card_id = str(card.get("card_id") or "")
        decks = ", ".join(deck_index.get(card_id, [])) or "—"
        lines.append(
            "| {card_id} | {collection_no} | {name_ko} | {category} | {permission} | {source} | {decks} |".format(
                card_id=_cell(card_id),
                collection_no=_cell(card.get("collection_no") or "—"),
                name_ko=_cell((card.get("name_ko") or "").strip() or "카드명 미확인"),
                category=_cell(_category_label(card.get("category"))),
                permission=_cell(_permission_label(card.get("image_permission"))),
                source=_cell(_source_label(card)),
                decks=_cell(decks),
            )
        )
    return lines


def _source_label(card: dict) -> str:
    if source_region(card) == "ja":
        return "일본판 (카드 이미지로 쓰지 않음)"
    source = (card.get("image_source") or "").strip()
    if not source:
        return "없음"
    lowered = source.lower()
    if any(lowered.split("?")[0].endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif")):
        return "이미지 파일 주소"
    return source


def _permission_label(value) -> str:
    text = str(value or "").strip()
    if not text:
        return "—"
    return PERMISSION_KO.get(text.lower(), text)


def _category_label(value) -> str:
    text = str(value or "").strip()
    if not text:
        return "—"
    return CATEGORY_KO.get(text.lower(), text)


def _cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


if __name__ == "__main__":
    raise SystemExit(main())
