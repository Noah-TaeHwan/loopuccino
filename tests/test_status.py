import subprocess
import sys

CARD = """# Loop contract — example

## State

- state: in_progress
- mode: `durable` because the run spans sessions

## Next action

Re-run the acceptance oracle, then record the result here.
A second line, which the status report must not print.
"""

CARD_WITHOUT_STATE = """# Loop contract — example

## Next action

Re-run the acceptance oracle.
"""

EVENTS = [
    '{"ts":"2026-08-05T10:00:00Z","loop":"loop-contract.md","round":1,'
    '"actor":"fix-worker","result":{"status":"fail","reason":"3 checks red"},'
    '"next":"re-run the oracle"}',
    '{"ts":"2026-08-05T11:00:00Z","loop":"loop-contract.md","round":2,'
    '"actor":"fix-worker","result":{"status":"pass","reason":"18/18 defects fixed"},'
    '"next":"independent re-measurement"}',
    '{"ts":"2026-08-05T12:00:00Z","loop":"loop-contract.md","round":3,'
    '"actor":"verifier","result":{"status":"pass","reason":"18/18 re-verified"},'
    '"next":"close the loop"}',
]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "loopuccino", *args],
        check=False,
        capture_output=True,
        text=True,
    )


def write_loop(tmp_path, card=CARD, log_lines=None):
    card_path = tmp_path / "loop-contract.md"
    card_path.write_text(card, encoding="utf-8")
    if log_lines is not None:
        (tmp_path / "loop-log.jsonl").write_text(
            "\n".join(log_lines) + "\n", encoding="utf-8"
        )
    return card_path


def test_status_reports_state_latest_event_and_next_action(tmp_path):
    card = write_loop(tmp_path, log_lines=EVENTS)
    result = run_cli("status", str(card))
    assert result.returncode == 0
    assert result.stdout == (
        "state  in_progress (mode: durable)\n"
        "last   [round 3] verifier: pass — 18/18 re-verified\n"
        "next   Re-run the acceptance oracle, then record the result here.\n"
    )


def test_status_all_prints_the_three_most_recent_events(tmp_path):
    card = write_loop(tmp_path, log_lines=EVENTS)
    result = run_cli("status", str(card), "--all")
    assert result.returncode == 0
    last_lines = [line for line in result.stdout.splitlines() if line.startswith("last")]
    assert last_lines == [
        "last   [round 3] verifier: pass — 18/18 re-verified",
        "last   [round 2] fix-worker: pass — 18/18 defects fixed",
        "last   [round 1] fix-worker: fail — 3 checks red",
    ]


def test_status_without_a_loop_log_falls_back_to_one_line(tmp_path):
    card = write_loop(tmp_path)
    result = run_cli("status", str(card))
    assert result.returncode == 0
    assert result.stdout == (
        "state  in_progress (mode: durable)\n"
        "last   no loop log beside the card\n"
        "next   Re-run the acceptance oracle, then record the result here.\n"
    )


def test_status_on_a_missing_file_returns_two(tmp_path):
    result = run_cli("status", str(tmp_path / "does-not-exist.md"))
    assert result.returncode == 2
    assert result.stdout == ""
    assert "does-not-exist.md" in result.stderr


def test_status_on_a_card_without_a_state_section_returns_two(tmp_path):
    card = write_loop(tmp_path, card=CARD_WITHOUT_STATE)
    result = run_cli("status", str(card))
    assert result.returncode == 2
    assert "State" in result.stderr


def test_status_strips_terminal_control_characters_from_untrusted_log(tmp_path):
    """다른 에이전트가 쓴 로그의 제어문자가 터미널을 덮어쓰지 못하게 한다."""
    hostile = (
        '{"round":1,"actor":"w\\u0008acker",'
        '"result":{"status":"pass","reason":"done\\u001b[2K\\r\\u0007spoof"}}'
    )
    card = write_loop(tmp_path, log_lines=[hostile])
    result = run_cli("status", str(card))
    assert result.returncode == 0
    last = next(line for line in result.stdout.splitlines() if line.startswith("last"))
    # 제어바이트(ESC·CR·BEL·백스페이스)는 전부 제거되고, 인쇄 문자는 남는다.
    for ctrl in ("\x1b", "\r", "\x07", "\x08"):
        assert ctrl not in last
    assert "wacker" in last and "spoof" in last


def test_status_skips_unparsable_log_lines_and_still_reports(tmp_path):
    card = write_loop(
        tmp_path,
        log_lines=[EVENTS[0], "{not json at all", EVENTS[1], '{"truncated":'],
    )
    result = run_cli("status", str(card))
    assert result.returncode == 0
    assert (
        "last   [round 2] fix-worker: pass — 18/18 defects fixed" in result.stdout
    )
    assert "skipped 2 unparsable line(s)" in result.stderr
