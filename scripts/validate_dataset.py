"""스키마, 60장, 이미지 이용을 검사하고 화면용 JSON/CSV와 리포트를 쓴다."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pydantic import ValidationError  # noqa: E402

from ptcg101.dataset import load_dataset  # noqa: E402
from ptcg101.verify import audit, export_public, render_report  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="데이터셋을 검증하고 화면용 파일을 만듭니다.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--report", type=Path, default=ROOT / "docs" / "verification-report.md")
    parser.add_argument("--json", type=Path, default=ROOT / "web" / "data" / "decks.json")
    parser.add_argument("--csv", type=Path, default=ROOT / "web" / "data" / "decks.csv")
    parser.add_argument("--date", default=None, help="리포트 기준일 YYYY-MM-DD")
    args = parser.parse_args(argv)
    try:
        dataset = load_dataset(args.data_dir)
    except (ValidationError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    generated_on = args.date or datetime.now(UTC).strftime("%Y-%m-%d")
    result = audit(dataset)
    public_json, public_csv = export_public(dataset)
    _write(args.report, render_report(dataset, generated_on))
    _write(args.json, public_json)
    _write(args.csv, public_csv)
    if result.errors:
        print(f"검증 오류 {len(result.errors)}건. {args.report}", file=sys.stderr)
        return 1
    print(f"검증 리포트를 썼습니다. 하드 오류 없음. 덱 {len(dataset.decks)}개.")
    return 0


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
