# Contract with an empty slot

## State
- state: handed_off
- previous_state: verified

## Outcome and non-goals
- Outcome: the checker reports a declared but empty loop contract slot.
- Non-goals: no change to the handoff contract checks.

## Authority and action boundary
<!-- describe the sources, allowed acts, and approvals here -->

## Goal
Publish a small, testable command-line tool.

## Current state
The authority slot is declared but not written.

## Done
- [x] The fixture documents an empty slot.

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
Write the authority and action boundary in this file.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- Stop without success: a bound is reached or an approval is required.
- Handoff: this file plus the repository is enough to resume.
