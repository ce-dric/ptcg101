"""No.101 히든 덱 예외.

일본 공식 번호별 페이지가 없는 덱은 일반 60장 검증으로 확정하지 않는다.
확인되지 않은 구성은 화면에 펼치지 않고 '미확인'으로만 보여 준다.
한국판 이미지가 없으면 '준비 중'이고, 일본판 이미지는 넣지 않는다.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "no101.json"

HIDDEN_DECK_NO = "101"
SOURCE_MISSING = "source_missing"
DISPLAY_UNCONFIRMED = "미확인"
IMAGE_PENDING = "준비 중"
CODE_CONTENTS_STATUS = "verified_as_code_contents"

_IMAGE_URL = re.compile(r"\.(?:png|jpe?g|webp|gif)(?:$|\?)", re.IGNORECASE)
_KANA = re.compile(r"[\u3040-\u30ff]")
_CJK = re.compile(r"[\u4e00-\u9fff]")


def load_record(path: Path | None = None) -> dict[str, Any]:
    data_path = path or DATA_PATH
    with data_path.open(encoding="utf-8") as handle:
        record = json.load(handle)
    if not isinstance(record, dict):
        raise ValueError("No.101 기록은 객체여야 합니다.")
    return record


def collection_conflicts(record: dict[str, Any]) -> dict[str, tuple[str, str]]:
    """양쪽 목록이 서로 다른 컬렉션 번호를 적은 줄만 돌려준다."""
    conflicts: dict[str, tuple[str, str]] = {}
    for line in record.get("lines", []):
        code_no = (line.get("code_contents") or {}).get("collection_no")
        secondary_no = (line.get("secondary") or {}).get("collection_no")
        if code_no and secondary_no and code_no != secondary_no:
            conflicts[line["line_id"]] = (code_no, secondary_no)
    return conflicts


def name_differences(record: dict[str, Any]) -> dict[str, tuple[str, str]]:
    differences: dict[str, tuple[str, str]] = {}
    for line in record.get("lines", []):
        code_name = (line.get("code_contents") or {}).get("name_ja")
        secondary_name = (line.get("secondary") or {}).get("name_ja")
        if code_name and secondary_name and code_name != secondary_name:
            differences[line["line_id"]] = (code_name, secondary_name)
    return differences


def _quantity_total(lines: list[dict[str, Any]], side: str) -> int:
    return sum(int(line[side]["quantity"]) for line in lines)


def _walk_strings(value: Any):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk_strings(item)


def _image_like(text: str) -> bool:
    if _IMAGE_URL.search(text):
        return True
    lowered = text.lower()
    if "pokecahack.com/wp-content/uploads" in lowered:
        return True
    return "/cdn/mcms/" in lowered and "/decks/list.json" not in lowered


def validate(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    def need(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    need(record.get("deck_no") == HIDDEN_DECK_NO, "deck_no는 101이어야 합니다.")
    need(record.get("series") == "MC", "series는 MC여야 합니다.")
    need(record.get("exception") == "hidden_deck", "exception은 hidden_deck이어야 합니다.")
    need(
        record.get("verification_status") == SOURCE_MISSING,
        "공식 구성 페이지가 없으므로 verification_status는 source_missing이어야 합니다.",
    )
    need(record.get("display_status") == DISPLAY_UNCONFIRMED, "화면 상태는 미확인이어야 합니다.")
    need(record.get("kr_deck_code") is None, "한국 공식 덱 코드는 비어 있어야 합니다.")
    need(record.get("featured_pokemon") == [], "확인된 한국어 대표 포켓몬이 없어야 합니다.")
    need(record.get("total_cards") == 60, "상품 규격 장수는 60입니다.")
    need(record.get("composition_confirmed") is False, "카드 목록은 확정되지 않아야 합니다.")
    need(record.get("image_url") is None, "덱 이미지는 비어 있어야 합니다.")
    need(record.get("image_display") == IMAGE_PENDING, "이미지는 준비 중이어야 합니다.")

    code = record.get("jp_deck_code") or {}
    need(code.get("is_korean_deck_code") is False, "조회한 코드는 한국 덱 코드가 아닙니다.")
    need(
        code.get("attribution_to_deck_101") == SOURCE_MISSING,
        "덱 코드가 No.101이라는 연결은 source_missing이어야 합니다.",
    )
    need(
        code.get("lookup_verification_status") == "verified",
        "공식 인쇄 페이지 조회 결과가 기록되어 있어야 합니다.",
    )
    need(
        code.get("code") != record.get("kr_deck_code"),
        "일본 덱 코드를 한국 코드 자리에 둘 수 없습니다.",
    )

    lines = record.get("lines")
    need(isinstance(lines, list) and len(lines) == 24, "대조 줄은 24개여야 합니다.")
    if isinstance(lines, list):
        seen: set[str] = set()
        for line in lines:
            line_id = line.get("line_id")
            need(
                isinstance(line_id, str) and line_id not in seen,
                f"줄 식별자가 없거나 중복입니다: {line_id}",
            )
            seen.add(line_id)
            need(line.get("name_ko") is None, f"{line_id}의 한국 카드명은 비어 있어야 합니다.")
            need(line.get("image_url") is None, f"{line_id}의 이미지 URL은 비어 있어야 합니다.")
            need(
                line.get("image_display") == IMAGE_PENDING,
                f"{line_id}의 이미지는 준비 중이어야 합니다.",
            )
            for side in ("code_contents", "secondary"):
                block = line.get(side) or {}
                need(
                    isinstance(block.get("quantity"), int) and block["quantity"] > 0,
                    f"{line_id} {side} 장수가 없습니다.",
                )
                need(block.get("name_ja"), f"{line_id} {side} 일본어 이름이 없습니다.")
            need(
                line["code_contents"]["quantity"] == line["secondary"]["quantity"],
                f"{line_id}의 장수가 출처마다 다릅니다.",
            )
            need(
                line["code_contents"].get("verification_status") == CODE_CONTENTS_STATUS,
                f"{line_id} 코드 조회 상태가 아닙니다.",
            )
            need(
                line["secondary"].get("verification_status") == SOURCE_MISSING,
                f"{line_id} 2차 목록은 source_missing이어야 합니다.",
            )
        need(_quantity_total(lines, "code_contents") == 60, "덱 코드 조회 장수 합이 60이 아닙니다.")
        need(_quantity_total(lines, "secondary") == 60, "2차 목록 장수 합이 60이 아닙니다.")
        conflicts = collection_conflicts(record)
        need(
            set(conflicts) == {"meganium-ex", "emboar-ex", "feraligatr-ex"},
            "컬렉션 번호가 갈리는 카드는 메가진화 ex 세 장이어야 합니다.",
        )
        expected = {
            "meganium-ex": ("018/742", "761/742"),
            "emboar-ex": ("113/742", "762/742"),
            "feraligatr-ex": ("169/742", "763/742"),
        }
        need(conflicts == expected, "메가진화 ex의 충돌 번호가 기록과 다릅니다.")
        for line_id, pair in expected.items():
            line = next(item for item in lines if item["line_id"] == line_id)
            sources = line["secondary"].get("collection_no_sources") or []
            need("seesaawiki" in sources, f"{line_id}의 SAR 번호 출처에 시사위키가 없습니다.")
        differences = name_differences(record)
        need(
            set(differences) == {"boss-orders"},
            "이름 표기가 다른 줄은 보스의 지령뿐이어야 합니다.",
        )

    for text in _walk_strings(record):
        if _image_like(text):
            errors.append("일본판 카드 이미지 주소는 기록하지 않습니다.")
            break

    notice_ids = {item.get("id") for item in record.get("official_facts", [])}
    for required in ("deck_exists", "guy_holo_four", "list_page_missing", "list_json_omits_101"):
        need(required in notice_ids, f"공식 확인 항목이 없습니다: {required}")

    return errors


def exception_deck() -> dict[str, Any]:
    """스키마에 넣는 No.101. 카드 목록은 붙이지 않는다."""
    return {
        "deck_no": HIDDEN_DECK_NO,
        "series": "MC",
        "featured_pokemon": [],
        "total_cards": 60,
        "kr_deck_code": None,
        "jp_source": None,
        "verification_status": SOURCE_MISSING,
    }


def public_view(record: dict[str, Any]) -> dict[str, Any]:
    errors = validate(record)
    if errors:
        raise ValueError("\n".join(errors))
    view = {
        "deck_no": HIDDEN_DECK_NO,
        "series": "MC",
        "exception": "hidden_deck",
        "display_status": DISPLAY_UNCONFIRMED,
        "verification_status": SOURCE_MISSING,
        "verification_label": DISPLAY_UNCONFIRMED,
        "featured_pokemon": [],
        "total_cards": 60,
        "kr_deck_code": None,
        "jp_source": None,
        "category_counts": {"포켓몬": 0, "트레이너스": 0, "에너지": 0, "미분류": 0},
        "cards": [],
        "image_url": None,
        "image_status": IMAGE_PENDING,
        "image_display": IMAGE_PENDING,
        "summary_ko": (
            "공식 번호별 구성 페이지가 없고, 공개 자료의 카드 번호가 서로 달라 "
            "이 덱의 구성은 확인되지 않았습니다. 장수 60은 상품 규격입니다. "
            "카드 이미지는 준비 중입니다."
        ),
    }
    rendered = json.dumps(view, ensure_ascii=False)
    if _KANA.search(rendered) or _CJK.search(rendered):
        raise ValueError("화면용 데이터에 일본어가 들어 있습니다.")
    return view


def standard_checks_apply(deck_no: str, record: dict[str, Any] | None = None) -> bool:
    """일반 덱 검증을 적용할지. 유효한 No.101 예외 기록만 건너뛴다."""
    if str(deck_no).zfill(3) != HIDDEN_DECK_NO and str(deck_no) != HIDDEN_DECK_NO:
        return True
    if record is None or validate(record):
        return True
    return False
