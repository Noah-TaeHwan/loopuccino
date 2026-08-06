"""update 명령의 진단·적용 로직 검사 (네트워크·git·셸 호출 없음)."""
from __future__ import annotations

from pathlib import Path

from loopuccino.install import TargetState
from loopuccino.update import build_report, fetch_latest_release, find_checkout, parse_version, read_checkout_version, render_report


def make_checkout(root: Path, version: str = "0.9.0") -> Path:
    checkout = root / "loopuccino"
    (checkout / "skills" / "loopuccino").mkdir(parents=True)
    (checkout / "skills" / "loopuccino" / "SKILL.md").write_text(
        "---\nname: loopuccino\n---\n", encoding="utf-8"
    )
    (checkout / "pyproject.toml").write_text(
        '[project]\nname = "loopuccino"\nversion = "{0}"\n'.format(version),
        encoding="utf-8",
    )
    return checkout


def test_find_checkout_from_cwd(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    assert find_checkout(checkout / "skills", home) == checkout


def test_find_checkout_from_skill_symlink(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    link = home / ".claude" / "skills" / "loopuccino"
    link.parent.mkdir(parents=True)
    link.symlink_to(checkout / "skills" / "loopuccino")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) == checkout


def test_find_checkout_from_uv_receipt(tmp_path):
    checkout = make_checkout(tmp_path)
    home = tmp_path / "home"
    receipt = home / ".local" / "share" / "uv" / "tools" / "loopuccino" / "uv-receipt.toml"
    receipt.parent.mkdir(parents=True)
    receipt.write_text(
        '[tool]\nrequirements = [{{ name = "loopuccino", directory = "{0}" }}]\n'.format(checkout),
        encoding="utf-8",
    )
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) == checkout


def test_find_checkout_returns_none_when_nothing_matches(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    assert find_checkout(elsewhere, home) is None


def test_read_checkout_version(tmp_path):
    checkout = make_checkout(tmp_path, version="1.2.3")
    assert read_checkout_version(checkout) == "1.2.3"


def test_read_checkout_version_missing_file(tmp_path):
    assert read_checkout_version(tmp_path) is None


def test_fetch_latest_release_parses_tag():
    def fake_fetcher(url):
        assert "releases/latest" in url
        return '{"tag_name": "v0.9.0", "name": "v0.9.0 - update"}'

    assert fetch_latest_release(fetcher=fake_fetcher) == "0.9.0"


def test_fetch_latest_release_returns_none_on_error():
    def failing_fetcher(url):
        raise OSError("offline")

    assert fetch_latest_release(fetcher=failing_fetcher) is None


def test_fetch_latest_release_returns_none_on_bad_json():
    assert fetch_latest_release(fetcher=lambda url: "not json") is None


def test_parse_version():
    assert parse_version("0.9.0") == (0, 9, 0)
    assert parse_version("v0.10.1") == (0, 10, 1)
    assert parse_version("garbage") is None


OK_STATE = TargetState("claude", Path("/tmp/x"), "OK", "symlink -> /tmp/co")


def test_build_report_up_to_date():
    report = build_report(Path("/co"), "0.9.0", "0.9.0", "0.9.0", [OK_STATE])
    assert report.verdict.startswith("up to date")
    assert report.actions == []


def test_build_report_cli_stale():
    report = build_report(Path("/co"), "0.8.0", "0.9.0", "0.9.0", [OK_STATE])
    assert "cli 0.8.0 < checkout 0.9.0" in report.verdict
    assert any("reinstall" in action for action in report.actions)


def test_build_report_checkout_stale():
    report = build_report(Path("/co"), "0.9.0", "0.9.0", "0.10.0", [OK_STATE])
    assert "checkout 0.9.0 < latest 0.10.0" in report.verdict
    assert any("git pull" in action for action in report.actions)


def test_build_report_offline_falls_back_to_local():
    report = build_report(Path("/co"), "0.8.0", "0.9.0", None, [OK_STATE])
    assert "cli 0.8.0 < checkout 0.9.0" in report.verdict


def test_build_report_flags_stale_skill_wiring():
    stale = TargetState("codex", Path("/tmp/y"), "STALE", "symlink -> /old")
    report = build_report(Path("/co"), "0.9.0", "0.9.0", "0.9.0", [OK_STATE, stale])
    assert any("codex" in action for action in report.actions)


def test_render_report_contains_all_layers():
    report = build_report(Path("/co"), "0.8.0", "0.9.0", None, [OK_STATE])
    text = render_report(report)
    assert "cli      0.8.0" in text
    assert "checkout 0.9.0" in text
    assert "latest   unavailable" in text
    assert "skill    claude" in text
    assert "verdict" in text
