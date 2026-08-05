from __future__ import annotations

from pathlib import Path

from loopuccino.cli import main
from loopuccino.install import SKILL_NAME

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_SOURCE = str(REPO_ROOT / "skills" / SKILL_NAME)


def test_check_only_reports_missing(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LOOPUCCINO_HOME", str(tmp_path))
    rc = main(["install", "--platform", "claude", "--skill-dir", SKILL_SOURCE])
    out = capsys.readouterr().out
    assert rc == 1
    assert "MISSING" in out and "--apply" in out
    assert not (tmp_path / ".claude" / "skills" / SKILL_NAME).exists()


def test_apply_creates_symlink_then_ok(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LOOPUCCINO_HOME", str(tmp_path))
    rc = main(["install", "--platform", "claude", "--skill-dir", SKILL_SOURCE, "--apply"])
    assert rc == 0
    link = tmp_path / ".claude" / "skills" / SKILL_NAME
    assert link.is_symlink() and (link / "SKILL.md").is_file()
    rc2 = main(["install", "--platform", "claude", "--skill-dir", SKILL_SOURCE])
    assert rc2 == 0
    assert "OK" in capsys.readouterr().out


def test_hermes_requires_dest(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LOOPUCCINO_HOME", str(tmp_path))
    rc = main(["install", "--platform", "hermes", "--skill-dir", SKILL_SOURCE])
    assert rc == 2
    assert "--dest" in capsys.readouterr().err


def test_hermes_apply_copies(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LOOPUCCINO_HOME", str(tmp_path))
    dest = tmp_path / "vault" / "hermes" / "skills"
    rc = main([
        "install", "--platform", "hermes",
        "--skill-dir", SKILL_SOURCE, "--dest", str(dest), "--apply",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert (dest / SKILL_NAME / "SKILL.md").is_file()
    assert "commit" in out.lower()  # 커밋·redeploy 안내
