"""CI는 검사만 하고 덱 코드를 발급하지 않는다."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
DOC = ROOT / "docs" / "deploy.md"


def test_workflow_runs_tests_validation_and_web_build() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "pytest" in text
    assert "scripts/validate_dataset.py" in text
    assert "npm run build" in text
    assert "pull_request" in text
    assert "generate_deck_codes" not in text
    assert "save_dec_recipe" not in text
    assert "pokemoncard.co.kr" not in text


def test_deploy_doc_records_private_repo_limits() -> None:
    text = DOC.read_text(encoding="utf-8")
    assert "private" in text
    assert "GitHub Free" in text
    assert "Cloudflare Pages" in text
    assert "도메인은 정하지 않았다" in text
    assert "공개로 바꾸지 않았고" in text
