# Contract missing a slot

## State
- state: handed_off
- previous_state: verified

## Outcome and non-goals
- Outcome: the checker reports an undeclared loop contract slot.
- Non-goals: no change to the handoff contract checks.

## Goal
Publish a small, testable command-line tool.

## Current state
The authority slot was never declared.

## Done
- [x] The fixture documents an undeclared slot.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/loopuccino/`

## Acceptance evidence
- Structural: `pytest -q` proves the suite passes; it does not prove intent.
- Success: the suite passes.

## Verification
- command: `pytest -q`
- result: passed

## Next action
Declare the authority and action boundary in this file.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- Stop without success: a bound is reached or an approval is required.
- Handoff: this file plus the repository is enough to resume.
