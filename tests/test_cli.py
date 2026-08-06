import subprocess
import sys

from loopuccino import __version__


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "loopuccino", *args],
        check=False,
        capture_output=True,
        text=True,
    )


def test_version_command_reports_project_name():
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.strip() == "loopuccino {0}".format(__version__)


def test_check_valid_fixture_returns_zero_and_passes():
    result = run_cli("check", "tests/fixtures/valid-handoff.md")
    assert result.returncode == 0
    assert "PASS" in result.stdout
    assert "Result: PASS" in result.stdout


def test_check_invalid_fixture_returns_one_and_prints_code():
    result = run_cli("check", "tests/fixtures/invalid-transition.md")
    assert result.returncode == 1
    assert "ERROR" in result.stdout
    assert "STATE-002" in result.stdout
    assert "Result: FAIL" in result.stdout


def test_check_missing_input_returns_two():
    result = run_cli("check", "tests/fixtures/does-not-exist.md")
    assert result.returncode == 2
    assert "does-not-exist.md" in result.stderr


def test_no_command_usage_error_is_written_to_stderr():
    result = run_cli()
    assert result.returncode == 2
    assert result.stdout == ""
    assert "usage:" in result.stderr
