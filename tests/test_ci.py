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


def test_pages_workflow_builds_project_site() -> None:
    text = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    assert "branches: [main]" in text
    assert "workflow_dispatch" in text
    assert "VITE_BASE: /ptcg101/" in text
    assert "actions/upload-pages-artifact@v3" in text
    assert "actions/deploy-pages@v4" in text
    assert "pages: write" in text
    assert "id-token: write" in text
    assert "generate_deck_codes" not in text
    assert "save_dec_recipe" not in text


def test_deploy_doc_records_pages_site() -> None:
    text = DOC.read_text(encoding="utf-8")
    assert "https://ce-dric.github.io/ptcg101/" in text
    assert "gh-pages" in text
    assert "사용자 도메인은 붙이지 않는다" in text
    assert "build_type" in text
    assert "workflow" in text
    assert "Cloudflare Pages" in text
    assert "pages.yml" in text
