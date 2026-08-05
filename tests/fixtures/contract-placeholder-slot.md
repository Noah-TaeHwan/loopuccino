# Contract with an unfilled slot

## State
- state: handed_off
- previous_state: verified

## Outcome and non-goals
- Outcome: `<observable result>`
- Non-goals: `<what must not change>`

## Authority and action boundary
- Sources and precedence: this handoff first, then the repository README.
- Allowed: read files, edit source and tests, run the local test suite.
- Approval required: releasing, deleting files, adding a dependency.

## Goal
Publish a small, testable command-line tool.

## Current state
The outcome slot still holds the template placeholders.

## Done
- [x] The fixture documents an unfilled slot.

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
Replace the placeholders in the outcome slot.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- Stop without success: a bound is reached or an approval is required.
- Handoff: this file plus the repository is enough to resume.
