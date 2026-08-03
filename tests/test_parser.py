from pathlib import Path

from loopuccino.parser import parse_markdown


def test_parser_collects_h2_sections_and_state_fields():
    document = parse_markdown(
        "# Loop: Example\n\n## State\n- state: handed_off\n- previous_state: verified\n\n## Goal\nShip it\n",
        Path("handoff.md"),
    )
    assert document.sections["state"].start_line == 3
    assert document.state_fields == {
        "state": "handed_off",
        "previous_state": "verified",
    }
    assert document.sections["goal"].body.strip() == "Ship it"


def test_parser_treats_comment_only_body_as_empty():
    document = parse_markdown(
        "## Goal\n<!-- write the goal here -->\n",
        Path("handoff.md"),
    )
    assert document.sections["goal"].body.strip() == "<!-- write the goal here -->"


def test_parser_normalizes_heading_whitespace_and_case():
    document = parse_markdown(
        "##   Current   STATE  \nwork is active\n",
        Path("handoff.md"),
    )
    assert document.sections["current state"].body.strip() == "work is active"


def test_parser_ignores_non_h2_headings():
    document = parse_markdown(
        "# Document\n## Goal\nship it\n### Nested note\nnot a section\n",
        Path("handoff.md"),
    )
    assert set(document.sections) == {"goal"}
    assert "Nested note" in document.sections["goal"].body


def test_parser_preserves_key_value_text_after_trim():
    document = parse_markdown(
        "## State\n* state:  in_progress  \n* previous_state: planned\n",
        Path("handoff.md"),
    )
    assert document.state_fields == {
        "state": "in_progress",
        "previous_state": "planned",
    }
