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


def test_prose_only_blocked_section_is_resume_error():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "- reason: none\n- owner: none\n- decision_needed: none",
        "A decision is needed before work can continue.",
    )
    assert "RESUME-001" in codes_for_text(text)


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


def test_empty_resume_section_also_emits_resume_warning():
    assert "RESUME-002" in codes("empty-next-action.md")


def test_comment_only_resume_hint_does_not_count():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "Review the README examples and prepare the first release.",
        "<!-- run `pytest -q` -->",
    )
    text = text.replace("## Resume command\n`pytest -q`", "## Resume command\nContinue when ready.")
    diagnostics = codes_for_text(text)
    assert "RESUME-002" in diagnostics
    assert "STRUCT-002" in diagnostics


def test_python3_and_make_commands_are_resume_hints():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "Review the README examples and prepare the first release.",
        "Run python3 -m unittest and make test.",
    )
    text = text.replace("## Resume command\n`pytest -q`", "## Resume command\npython3 -m unittest")
    assert codes_for_text(text) == set()


def test_absolute_path_is_a_resume_hint():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "Review the README examples and prepare the first release.",
        "Inspect /workspace/project/config.ini.",
    )
    text = text.replace("## Resume command\n`pytest -q`", "## Resume command\nOpen /workspace/project/config.ini.")
    assert codes_for_text(text) == set()


def test_in_progress_may_stay_in_progress():
    """durable 루프는 여러 라운드 동안 in_progress에 머문다(living handoff)."""
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "- state: handed_off\n- previous_state: verified",
        "- state: in_progress\n- previous_state: in_progress",
    )
    assert "STATE-002" not in codes_for_text(text)


def test_blocked_may_stay_blocked():
    """막힌 루프는 여전히 막힌 채 새 이유를 기록할 수 있다."""
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "- state: handed_off\n- previous_state: verified",
        "- state: blocked\n- previous_state: blocked",
    )
    text = text.replace(
        "- reason: none\n- owner: none\n- decision_needed: none",
        "- reason: waiting on the release owner\n"
        "- owner: release owner\n"
        "- decision_needed: approve the tag",
    )
    assert "STATE-002" not in codes_for_text(text)


def test_verified_may_not_stay_verified():
    """체크포인트 상태의 제자리 재선언은 여전히 전이 오류다."""
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace(
        "- state: handed_off\n- previous_state: verified",
        "- state: verified\n- previous_state: verified",
    )
    assert "STATE-002" in codes_for_text(text)


def test_initial_planned_state_can_omit_previous_state():
    text = (FIXTURES / "valid-handoff.md").read_text(encoding="utf-8")
    text = text.replace("- state: handed_off\n- previous_state: verified", "- state: planned")
    assert codes_for_text(text) == set()
