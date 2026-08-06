"""계약 카드 템플릿과 검사기의 드리프트 방지 게이트.

(1) 템플릿의 H2 집합이 검사기 필수 섹션과 CONTRACT 슬롯을 전부 덮는지,
(2) 템플릿을 채운 합성 인스턴스가 전체 `check --contract`를 통과하는지 고정한다.
"""
from __future__ import annotations

import re
from pathlib import Path

from loopuccino.checker import REQUIRED_SECTIONS, validate
from loopuccino.contract import CONTRACT_SLOTS
from loopuccino.parser import parse_markdown

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = REPO_ROOT / "skills" / "loopuccino" / "assets" / "loop-contract.md"

HEADING_RE = re.compile(r"^## +(.+?)\s*$", re.MULTILINE)

# 2026-08-05 실측으로 전체 검사 PASS(rc=0)가 확인된 합성 인스턴스.
FILLED_INSTANCE = """# Loop contract — demo-loop

## State
- state: planned
- approved_by: owner
- approved_at: 2026-08-05 17:30
- mode: durable because the work spans more than one session

## Outcome and non-goals
- Outcome: the demo module gains an input validator with passing tests.
- Non-goals: no public interface change, no new dependency.

## Authority and action boundary
- Sources and precedence: this contract first, then the repository README.
- Allowed: edit source and tests, run the local suite.
- Approval required: adding a dependency, deleting files, widening scope.
- Conflict policy: follow precedence, otherwise record a bounded assumption.

## Execution tier
- executor: standard / medium
- grounds: ordinary work, no irreversible acts, no cost constraint stated

## Assumptions
- The existing test runner configuration is authoritative and unchanged.

## Goal
Ship the validator with evidence and leave a resumable record.

## Current state
The module exists without validation; the suite passes on main.

## Done
- [ ] Validator implemented behind the existing entry point.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/demo/`
- `tests/demo/`

## Acceptance evidence
- Structural: `pytest -q` proves the suite passes; it does not prove user fit.
- Semantic: a reviewer judges the diff against the outcome; not runtime truth.
- Operational: none recorded; nothing here proves deploy or persistence.
- Success conjunction: suite passes AND reviewer confirms the outcome.

## Verification
- command: `pytest -q`
- result: not yet run

## Next action
Write the failing validator test, then implement the minimal pass.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- No progress: the same failure repeats without a changed hypothesis.
- Stop without success: a bound is reached or an approval is required.
- Escalation/resume: name the owner and the exact question, then stop.
- Handoff: this file plus the repository is the minimum another session needs.
"""


def template_headings():
    return {h.strip().lower() for h in HEADING_RE.findall(TEMPLATE.read_text(encoding="utf-8"))}


def test_template_covers_required_sections_and_contract_slots():
    headings = template_headings()
    for required in REQUIRED_SECTIONS:
        assert required in headings, "missing required section: {0}".format(required)
    for slot, alternatives in CONTRACT_SLOTS:
        satisfied = any(all(name in headings for name in combo) for combo in alternatives)
        assert satisfied, "no heading combination declares slot: {0}".format(slot)
    assert "assumptions" in headings, "the card must surface assumptions"


def test_filled_instance_passes_full_contract_check():
    diagnostics = validate(parse_markdown(FILLED_INSTANCE, Path("card.md")), contract=True)
    errors = [d for d in diagnostics if d.severity == "ERROR"]
    assert errors == [], "card instance must pass: {0}".format(errors)


def test_template_declares_execution_tier():
    assert "execution tier" in template_headings()
    template_text = TEMPLATE.read_text(encoding="utf-8")
    for token in ("coordinator:", "workers:", "grounds:", "`executor:`"):
        assert token in template_text, "missing tier slot: {0}".format(token)
