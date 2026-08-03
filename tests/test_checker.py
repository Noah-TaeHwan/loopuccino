from pathlib import Path

from loopuccino.checker import validate
from loopuccino.parser import parse_markdown

FIXTURES = Path(__file__).parent / "fixtures"


def codes(name):
    text = (FIXTURES / name).read_text(encoding="utf-8")
    diagnostics = validate(parse_markdown(text, FIXTURES / name))
    return {item.code for item in diagnostics}


def codes_for_text(text):
    diagnostics = validate(parse_markdown(text, FIXTURES / "inline.md"))
    return {item.code for item in diagnostics}


def test_valid_fixture_has_no_errors_or_warnings():
    assert codes("valid-handoff.md") == set()


def test_missing_goal_is_structural_error():
    assert "STRUCT-001" in codes("missing-goal.md")


def test_empty_next_action_is_structural_error():
    assert "STRUCT-002" in codes("empty-next-action.md")


def test_empty_changed_files_is_structural_error():
    assert "STRUCT-002" in codes("empty-changed-files.md")


def test_verified_without_passing_verification_is_state_error():
    assert "STATE-003" in codes("verified-without-verification.md")


def test_blocked_without_decision_is_resume_error():
    assert "RESUME-001" in codes("blocked-without-decision.md")


def test_invalid_transition_is_state_error():
    assert "STATE-002" in codes("invalid-transition.md")


def test_failing_verification_is_state_error_for_verified_document():
    assert "STATE-003" in codes("failing-verification.md")


def test_non_final_state_without_passing_verification_is_warning():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace("state: handed_off", "state: in_progress")
    text = text.replace("previous_state: verified", "previous_state: planned")
    text = text.replace("result: passed", "result: failed")
    assert codes_for_text(text) == {"EVIDENCE-001"}


def test_generic_resume_text_is_warning():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "Review the README examples and prepare the first release.",
        "Continue the work when ready.",
    )
    text = text.replace("`pytest -q`", "Continue when ready.")
    assert codes_for_text(text) == {"RESUME-002"}
