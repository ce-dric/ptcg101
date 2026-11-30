"""화면용 덱 JSON을 만든다.

사이트는 ptcg101.public 결과만 쓴다. No.101은 예외 기록의 공개 화면을 붙인다.
일본어 이름과 일본판 이미지 주소는 넣지 않는다.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from no101_exception import load_record, public_view  # noqa: E402
from ptcg101.dataset import load_dataset  # noqa: E402
from ptcg101.policy import JAPANESE_IMAGE_HOSTS, PREPARING_LABEL  # noqa: E402
from ptcg101.public import to_public_dataset  # noqa: E402

KANA = re.compile(r"[\u3040-\u30ff\uff66-\uff9d]")
DEFAULT_OUT = ROOT / "web" / "src" / "generated" / "decks.json"


def _host_blocked(url: str) -> bool:
    lowered = url.lower()
    return any(
        f"//{host}" in lowered or f".{host}" in lowered or lowered.startswith(host)
        for host in JAPANESE_IMAGE_HOSTS
    )


def _image_urls(payload: dict[str, object]) -> list[str]:
    found: list[str] = []
    decks = payload.get("decks")
    if not isinstance(decks, list):
        return found
    for deck in decks:
        if not isinstance(deck, dict):
            continue
        image = deck.get("image_url")
        if isinstance(image, str):
            found.append(image)
        cards = deck.get("cards")
        if not isinstance(cards, list):
            continue
        for card in cards:
            if isinstance(card, dict) and isinstance(card.get("image_url"), str):
                found.append(card["image_url"])
    return found


def build_payload(data_dir: Path) -> dict[str, object]:
    public = to_public_dataset(load_dataset(data_dir))
    decks = list(public["decks"])
    hidden = public_view(load_record())
    decks.append(
        {
            "deck_no": hidden["deck_no"],
            "series": hidden["series"],
            "featured_pokemon": hidden["featured_pokemon"],
            "total_cards": hidden["total_cards"],
            "kr_deck_code": hidden["kr_deck_code"],
            "jp_source": hidden["jp_source"],
            "verification_status": hidden["verification_status"],
            "verification_label": hidden["verification_label"],
            "category_counts": hidden["category_counts"],
            "cards": hidden["cards"],
            "summary_ko": hidden["summary_ko"],
            "image_url": None,
            "image_status": PREPARING_LABEL,
        }
    )
    for deck in decks:
        deck.setdefault("summary_ko", None)
        deck.setdefault("image_url", None)
        deck.setdefault("image_status", PREPARING_LABEL)
    decks.sort(key=lambda item: str(item["deck_no"]))
    return {"decks": decks}


def assert_public_safe(payload: dict[str, object]) -> None:
    rendered = json.dumps(payload, ensure_ascii=False)
    if "name_ja" in rendered:
        raise ValueError("화면용 JSON에 name_ja가 있습니다.")
    if KANA.search(rendered):
        raise ValueError("화면용 JSON에 일본어가 있습니다.")
    for url in _image_urls(payload):
        if _host_blocked(url):
            raise ValueError("화면용 JSON에 일본판 이미지 호스트가 있습니다.")


def write_payload(payload: dict[str, object], out: Path) -> None:
    assert_public_safe(payload)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="화면용 덱 JSON을 씁니다.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    write_payload(build_payload(args.data_dir), args.out)
    print(f"화면용 덱 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
