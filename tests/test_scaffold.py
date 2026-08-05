import subprocess
import sys
from pathlib import Path

import pytest

from loopuccino.checker import validate
from loopuccino.parser import parse_markdown
from loopuccino.scaffold import HANDOFF_TEMPLATE

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, "-m", "loopuccino", *args],
        check=False,
        capture_output=True,
        text=True,
        cwd=cwd,
    )


def test_init_writes_the_default_handoff(tmp_path):
    result = run_cli("init", cwd=str(tmp_path))
    assert result.returncode == 0
    assert "handoff.md" in result.stdout
    assert (tmp_path / "handoff.md").read_text(encoding="utf-8") == HANDOFF_TEMPLATE


def test_init_accepts_an_explicit_path(tmp_path):
    target = tmp_path / "docs" / "loop.md"
    target.parent.mkdir()
    result = run_cli("init", str(target))
    assert result.returncode == 0
    assert target.read_text(encoding="utf-8") == HANDOFF_TEMPLATE


def test_init_refuses_to_overwrite_without_force(tmp_path):
    target = tmp_path / "handoff.md"
    target.write_text("keep me\n", encoding="utf-8")
    result = run_cli("init", str(target))
    assert result.returncode == 2
    assert "--force" in result.stderr
    assert target.read_text(encoding="utf-8") == "keep me\n"


def test_init_overwrites_with_force(tmp_path):
    target = tmp_path / "handoff.md"
    target.write_text("replace me\n", encoding="utf-8")
    result = run_cli("init", str(target), "--force")
    assert result.returncode == 0
    assert target.read_text(encoding="utf-8") == HANDOFF_TEMPLATE


def test_init_reports_an_unwritable_path(tmp_path):
    result = run_cli("init", str(tmp_path / "missing-dir" / "handoff.md"))
    assert result.returncode == 2
    assert "cannot write" in result.stderr


def test_generated_handoff_passes_the_contract_check(tmp_path):
    assert run_cli("init", cwd=str(tmp_path)).returncode == 0
    result = run_cli("check", "--contract", "handoff.md", cwd=str(tmp_path))
    assert result.returncode == 0
    assert "Result: PASS (0 errors, 0 warnings)" in result.stdout


def test_generated_handoff_passes_the_baseline_check(tmp_path):
    assert run_cli("init", cwd=str(tmp_path)).returncode == 0
    result = run_cli("check", "handoff.md", cwd=str(tmp_path))
    assert result.returncode == 0
    assert "Result: PASS (0 errors, 0 warnings)" in result.stdout


def test_generated_handoff_has_no_diagnostics_in_process():
    document = parse_markdown(HANDOFF_TEMPLATE, Path("handoff.md"))
    assert validate(document, contract=True) == []


def test_repository_template_matches_the_generated_handoff():
    template = REPO_ROOT / "template" / "handoff.md"
    if not template.is_file():
        pytest.skip("template/handoff.md is only present in a source checkout")
    assert template.read_text(encoding="utf-8") == HANDOFF_TEMPLATE
