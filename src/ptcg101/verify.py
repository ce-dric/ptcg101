"""60장, 이미지 이용, 한일 구성, 화면용 보내기를 검사한다."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from dataclasses import dataclass, field

from ptcg101.models import Dataset, VerificationStatus
from ptcg101.public import to_public_dataset

PERMISSION_LABELS = {
    "pending": "미확정",
    "official": "공식",
    "granted": "허락됨",
    "denied": "거절",
}
CSV_COLUMNS = (
    "deck_no",
    "card_id",
    "collection_no",
    "name_ko",
    "name_status",
    "category",
    "quantity",
    "image_url",
    "image_status",
    "image_source",
    "image_permission",
)


@dataclass
class Audit:
    errors: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)


def audit(dataset: Dataset) -> Audit:
    result = Audit()
    groups = {group.deck_no: group for group in dataset.deck_cards}
    for deck in dataset.decks:
        if deck.verification_status is VerificationStatus.SOURCE_MISSING:
            result.gaps.append(
                f"덱 {deck.deck_no}은 출처가 미확인이라 60장 목록을 요구하지 않는다."
            )
            continue
        group = groups.get(deck.deck_no)
        total = 0 if group is None else sum(line.quantity for line in group.cards)
        if total != 60:
            result.errors.append(
                f"덱 {deck.deck_no}의 장수 합이 {total}장이다. 60장이어야 한다."
            )
    if not _has_korean_composition(dataset):
        result.gaps.append(
            "한국판 덱 구성이 따로 없어 한일 차이를 비교하지 못했다. 이 항목은 확인 전이다."
        )
    verified_codes = [
        row.deck_no
        for row in dataset.deck_codes
        if row.verification_status is VerificationStatus.VERIFIED and row.kr_deck_code
    ]
    if not verified_codes:
        result.gaps.append("검증된 한국 덱 코드가 없다.")
    missing_names = sum(card.name_ko is None for card in dataset.cards)
    if missing_names:
        result.gaps.append(f"한국판 카드명이 없는 카드가 {missing_names}장이다.")
    preparing = sum(card.image_url is None for card in dataset.cards)
    if preparing:
        result.gaps.append(f"표시할 한국판 이미지가 없는 카드가 {preparing}장이다.")
    return result


def render_report(dataset: Dataset, generated_on: str) -> str:
    result = audit(dataset)
    groups = {group.deck_no: group for group in dataset.deck_cards}
    short = []
    for deck in dataset.decks:
        if deck.verification_status is VerificationStatus.SOURCE_MISSING:
            continue
        group = groups.get(deck.deck_no)
        total = 0 if group is None else sum(line.quantity for line in group.cards)
        if total != 60:
            short.append(deck.deck_no)
    names_ready = sum(card.name_ko is not None for card in dataset.cards)
    images_ready = sum(card.image_url is not None for card in dataset.cards)
    unclassified = sum(card.category is None for card in dataset.cards)
    permissions = Counter(card.image_permission.value for card in dataset.cards)
    permission_text = ", ".join(
        f"{PERMISSION_LABELS.get(key, key)} {permissions[key]}장"
        for key in sorted(permissions)
    ) or "없음"
    verified_codes = sum(
        row.verification_status is VerificationStatus.VERIFIED and bool(row.kr_deck_code)
        for row in dataset.deck_codes
    )
    error_lines = "\n".join(f"- {item}" for item in result.errors) or "없음."
    short_text = ", ".join(short) if short else "없다"
    return "\n".join(
        [
            "# 데이터 검증 리포트",
            "",
            f"- 생성 기준일: {generated_on}",
            "- 스키마를 통과한 뒤 덱별 60장, 이미지 이용, 한일 구성, 화면용 보내기를 검사했다.",
            "",
            "## 요약",
            "",
            "| 항목 | 값 |",
            "| --- | --- |",
            f"| 덱 | {len(dataset.decks)} |",
            f"| 카드 | {len(dataset.cards)} |",
            f"| 60장이 아닌 덱 | {len(short)} |",
            f"| 한국판 카드명 있음 | {names_ready} |",
            f"| 한국판 카드명 없음 | {len(dataset.cards) - names_ready} |",
            f"| 표시 가능한 이미지 | {images_ready} |",
            f"| 이미지 준비 중 | {len(dataset.cards) - images_ready} |",
            f"| 분류 없음 | {unclassified} |",
            f"| 검증된 한국 덱 코드 | {verified_codes} |",
            "",
            "## 60장",
            "",
            "카드 목록이 있는 덱은 장수 합이 60이어야 한다. "
            f"60장이 아닌 덱은 {short_text}.",
            "출처가 미확인인 덱은 60장 목록을 요구하지 않는다. "
            "No.101은 이 네 JSON 밖에 있고, 구성은 미확인이다.",
            "분류별 장수는 저장된 시안 숫자가 아니라 카드 장수를 합친 값이다.",
            "",
            "## 이미지 이용",
            "",
            "이미지 주소는 이용을 확인한 뒤에만 둔다. 그 외에는 화면에서 준비 중이다.",
            "일본판 이미지 호스트는 스키마가 거부한다. 이미지 파일은 저장하지 않는다.",
            f"이용 상태: {permission_text}.",
            "",
            "## 덱 코드",
            "",
            "발급은 공식 서버가 한다. 이 저장소에서 코드를 계산하지 않는다.",
            "절차는 `docs/deck-code.md`에 있다. 검증된 코드는 데이터에 없다.",
            "",
            "## 한일 구성",
            "",
            "한국판 덱 구성이 따로 없어 한일 차이를 비교하지 못했다. "
            "차이가 없다고 적지 않는다. 이 항목은 확인 전이다.",
            "",
            "## 화면용 파일",
            "",
            "사이트는 화면용 변환 결과만 쓴다. 일본어 카드명은 넣지 않았다.",
            "한국판 카드명이 없으면 이름 상태가 준비 중이다. "
            "이미지가 없으면 이미지 상태가 준비 중이다.",
            "",
            "- `web/data/decks.json`",
            "- `web/data/decks.csv`",
            "",
            "## 하드 오류",
            "",
            error_lines,
            "",
            "## 다시 생성",
            "",
            "```bash",
            "python scripts/validate_dataset.py",
            "```",
            "",
        ]
    )


def export_public(dataset: Dataset) -> tuple[str, str]:
    public = to_public_dataset(dataset)
    encoded = json.dumps(public, ensure_ascii=False, indent=2) + "\n"
    if '"name_ja"' in encoded:
        raise RuntimeError("화면용 JSON에 name_ja가 있습니다.")
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for deck in public["decks"]:
        for card in deck["cards"]:
            writer.writerow(
                [
                    deck["deck_no"],
                    card["card_id"],
                    _blank(card["collection_no"]),
                    _blank(card["name_ko"]),
                    _blank(card["name_status"]),
                    card["category"],
                    card["quantity"],
                    _blank(card["image_url"]),
                    _blank(card["image_status"]),
                    _blank(card["image_source"]),
                    card["image_permission"],
                ]
            )
    return encoded, buffer.getvalue()


def _has_korean_composition(dataset: Dataset) -> bool:
    return any(card.name_ko is not None for card in dataset.cards) and any(
        deck.verification_status is VerificationStatus.VERIFIED for deck in dataset.decks
    )


def _blank(value: object) -> str:
    if value is None:
        return ""
    return str(value)
