"""update 명령의 진단·적용 로직 검사 (네트워크·git·셸 호출 없음)."""
from __future__ import annotations

import subprocess
from pathlib import Path

from loopuccino.cli import main
from loopuccino.install import TargetState
from loopuccino.update import apply_actions, apply_update, build_report, detect_reinstall_command, fetch_latest_release, find_checkout, parse_version, read_checkout_version, render_report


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


def make_uv_receipt_dir(home: Path) -> None:
    (home / ".local" / "share" / "uv" / "tools" / "loopuccino").mkdir(parents=True)


def fake_runner_factory(calls, returncode=0, stdout="", stderr=""):
    def fake_runner(cmd):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, returncode, stdout=stdout, stderr=stderr)

    return fake_runner


def sequenced_runner_factory(calls, returncodes):
    def fake_runner(cmd):
        calls.append(cmd)
        code = returncodes[len(calls) - 1]
        return subprocess.CompletedProcess(cmd, code, stdout="", stderr="boom")

    return fake_runner


def test_detect_reinstall_command_with_uv_receipt(tmp_path):
    home = tmp_path / "home"
    make_uv_receipt_dir(home)
    cmd = detect_reinstall_command(Path("/co"), home)
    assert cmd == ["uv", "tool", "install", "--reinstall", "/co"]


def test_detect_reinstall_command_unknown_manager(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    assert detect_reinstall_command(Path("/co"), home) is None


def test_apply_update_runs_pull_then_reinstall(tmp_path):
    home = tmp_path / "home"
    make_uv_receipt_dir(home)
    calls = []
    code, lines = apply_update(Path("/co"), home, fake_runner_factory(calls))
    assert code == 0
    assert calls[0] == ["git", "-C", "/co", "pull", "--ff-only"]
    assert calls[1] == ["uv", "tool", "install", "--reinstall", "/co"]
    assert calls[2] == ["loopuccino", "--version"]


def test_apply_update_stops_on_pull_failure(tmp_path):
    home = tmp_path / "home"
    make_uv_receipt_dir(home)
    calls = []
    code, lines = apply_update(
        Path("/co"), home, fake_runner_factory(calls, returncode=1, stderr="conflict")
    )
    assert code == 1
    assert len(calls) == 1
    assert any("git pull failed" in line for line in lines)


def test_apply_update_prescribes_when_manager_unknown(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    calls = []
    code, lines = apply_update(Path("/co"), home, fake_runner_factory(calls))
    assert code == 1
    assert calls == [["git", "-C", "/co", "pull", "--ff-only"]]
    assert any("uv tool install --reinstall /co" in line for line in lines)


def test_apply_update_stops_on_reinstall_failure(tmp_path):
    home = tmp_path / "home"
    make_uv_receipt_dir(home)
    calls = []
    code, lines = apply_update(
        Path("/co"), home, sequenced_runner_factory(calls, [0, 1])
    )
    assert code == 1
    assert len(calls) == 2
    assert any("reinstall failed" in line for line in lines)


def test_apply_update_warns_when_verify_fails(tmp_path):
    home = tmp_path / "home"
    make_uv_receipt_dir(home)
    calls = []
    code, lines = apply_update(
        Path("/co"), home, sequenced_runner_factory(calls, [0, 0, 1])
    )
    assert code == 0
    assert any("could not run the reinstalled CLI" in line for line in lines)


def test_cli_update_exit_2_when_no_checkout(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("LOOPUCCINO_HOME", str(home))
    monkeypatch.chdir(tmp_path)
    assert main(["update"]) == 2
    captured = capsys.readouterr()
    assert "cannot locate a loopuccino checkout" in captured.err


def test_cli_update_reports_without_network(tmp_path, monkeypatch, capsys):
    checkout = make_checkout(tmp_path, version="0.9.0")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("LOOPUCCINO_HOME", str(home))
    monkeypatch.setattr(
        "loopuccino.cli.fetch_latest_release", lambda: None
    )
    monkeypatch.chdir(checkout)
    assert main(["update"]) == 0
    captured = capsys.readouterr()
    assert "latest   unavailable" in captured.out
    assert "cli " in captured.out


def test_render_report_wiring_only_actions_suppresses_apply_hint():
    stale = TargetState("codex", Path("/tmp/y"), "STALE", "symlink -> /old")
    report = build_report(Path("/co"), "0.9.0", "0.9.0", "0.9.0", [stale])
    text = render_report(report)
    assert "nothing for --apply to do" in text
    assert "run again with --apply" not in text


def test_apply_actions_filters_wiring_prescriptions():
    stale = TargetState("codex", Path("/tmp/y"), "STALE", "symlink -> /old")
    report = build_report(Path("/co"), "0.8.0", "0.9.0", None, [stale])
    actions = apply_actions(report)
    assert actions == ["reinstall the CLI from /co"]


def test_cli_update_apply_skips_when_only_wiring_actions(tmp_path, monkeypatch, capsys):
    checkout = make_checkout(tmp_path, version="0.9.0")
    home = tmp_path / "home"
    link = home / ".claude" / "skills" / "loopuccino"
    link.parent.mkdir(parents=True)
    link.symlink_to(tmp_path / "nowhere")
    monkeypatch.setenv("LOOPUCCINO_HOME", str(home))
    monkeypatch.setattr("loopuccino.cli.fetch_latest_release", lambda: None)

    def forbidden(*args, **kwargs):
        raise AssertionError("subprocess must not run")

    monkeypatch.setattr("loopuccino.cli.subprocess.run", forbidden)
    monkeypatch.chdir(checkout)
    monkeypatch.setattr("loopuccino.cli.__version__", "0.9.0")
    assert main(["update", "--apply"]) == 0
    captured = capsys.readouterr()
    assert "nothing for --apply to do" in captured.out
