"""data/ 의 네 JSON 파일이 v1 스키마와 참조 무결성을 지키는지 검사한다.

검증 리포트와 CSV보내기는 이슈 #6에서 이어서 구현한다.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pydantic import ValidationError  # noqa: E402

from ptcg101.dataset import load_dataset  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PTCG101 데이터셋 스키마를 검증합니다.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    args = parser.parse_args(argv)
    try:
        dataset = load_dataset(args.data_dir)
    except (ValidationError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(
        "데이터셋 스키마 검증을 통과했습니다. "
        f"덱 {len(dataset.decks)}개, 카드 {len(dataset.cards)}장."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
