from pathlib import Path

from loopuccino.checker import validate
from loopuccino.parser import parse_markdown

FIXTURES = Path(__file__).parent / "fixtures"


def diagnostics(name, contract=True):
    text = (FIXTURES / name).read_text(encoding="utf-8")
    return validate(parse_markdown(text, FIXTURES / name), contract=contract)


def codes(name, contract=True):
    return {item.code for item in diagnostics(name, contract=contract)}


def codes_for_text(text, contract=True):
    document = parse_markdown(text, FIXTURES / "inline.md")
    return {item.code for item in validate(document, contract=contract)}


def contract_codes(collected):
    return {code for code in collected if code.startswith("CONTRACT-")}


def read(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_complete_contract_has_no_diagnostics():
    assert codes("contract-complete.md") == set()


def test_contract_checks_are_off_by_default():
    assert contract_codes(codes("contract-missing-slot.md", contract=False)) == set()


def test_baseline_handoff_is_unchanged_without_the_flag():
    assert codes("valid-handoff.md", contract=False) == set()


def test_undeclared_slot_is_contract_error():
    assert "CONTRACT-001" in codes("contract-missing-slot.md")


def test_undeclared_slot_names_the_missing_slot():
    messages = [
        item.message
        for item in diagnostics("contract-missing-slot.md")
        if item.code == "CONTRACT-001"
    ]
    assert messages == [
        "Loop contract slot is not declared: authority and action boundary"
    ]


def test_empty_slot_is_contract_error():
    assert "CONTRACT-002" in codes("contract-empty-slot.md")


def test_comment_only_slot_body_counts_as_empty():
    assert "CONTRACT-001" not in codes("contract-empty-slot.md")


def test_placeholder_only_slot_is_contract_error():
    assert "CONTRACT-003" in codes("contract-placeholder-slot.md")


def test_partially_filled_slot_is_not_a_placeholder_error():
    text = read("contract-placeholder-slot.md").replace(
        "- Outcome: `<observable result>`",
        "- Outcome: the release is published.",
    )
    assert "CONTRACT-003" not in codes_for_text(text)


def test_placeholder_lines_do_not_need_backticks():
    text = read("contract-placeholder-slot.md")
    text = text.replace("`<observable result>`", "<observable result>")
    text = text.replace("`<what must not change>`", "<what must not change>")
    assert "CONTRACT-003" in codes_for_text(text)


def test_a_line_with_two_placeholders_counts_as_content():
    text = read("contract-placeholder-slot.md").replace(
        "- Outcome: `<observable result>`",
        "- Outcome: `<observable result>` measured by `<check>`",
    )
    assert "CONTRACT-003" not in codes_for_text(text)


def test_unlabelled_acceptance_evidence_is_a_warning():
    collected = [
        item
        for item in diagnostics("contract-unlabelled-acceptance.md")
        if item.code == "CONTRACT-004"
    ]
    assert len(collected) == 1
    assert collected[0].severity == "WARN"


def test_bold_evidence_labels_are_recognized():
    text = read("contract-unlabelled-acceptance.md").replace(
        "The work is accepted once the tests look fine and a reviewer is happy with it.",
        "- **Structural**: `pytest -q` proves the suite passes.",
    )
    assert "CONTRACT-004" not in codes_for_text(text)


def test_combined_current_state_heading_satisfies_the_third_slot():
    text = read("contract-complete.md").replace(
        "## Current state\n", "## Current state and next action\n"
    )
    assert "CONTRACT-001" not in codes_for_text(text)


def test_missing_current_state_fails_the_third_slot():
    text = read("contract-complete.md").replace(
        "## Current state\nThe implementation is ready for another engineer to resume.\n",
        "",
    )
    assert "CONTRACT-001" in codes_for_text(text)


def test_every_slot_is_reported_when_no_contract_is_declared():
    collected = [
        item
        for item in validate(
            parse_markdown(read("valid-handoff.md"), FIXTURES / "valid-handoff.md"),
            contract=True,
        )
        if item.code == "CONTRACT-001"
    ]
    assert len(collected) == 4


def test_contract_diagnostics_carry_a_line_for_declared_slots():
    collected = [
        item
        for item in diagnostics("contract-empty-slot.md")
        if item.code == "CONTRACT-002"
    ]
    assert collected[0].line == 11
