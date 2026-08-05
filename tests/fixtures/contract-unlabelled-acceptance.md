# Contract without evidence labels

## State
- state: handed_off
- previous_state: verified

## Outcome and non-goals
- Outcome: the checker warns when no evidence plane is labelled.
- Non-goals: no judgement of whether the described evidence is adequate.

## Authority and action boundary
- Sources and precedence: this handoff first, then the repository README.
- Allowed: read files, edit source and tests, run the local test suite.
- Approval required: releasing, deleting files, adding a dependency.

## Goal
Publish a small, testable command-line tool.

## Current state
The acceptance slot is prose without a labelled evidence plane.

## Done
- [x] The fixture documents an unlabelled acceptance slot.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/loopuccino/`

## Acceptance evidence
The work is accepted once the tests look fine and a reviewer is happy with it.

## Verification
- command: `pytest -q`
- result: passed

## Next action
Label which check decides which claim in the acceptance slot.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- Stop without success: a bound is reached or an approval is required.
- Handoff: this file plus the repository is enough to resume.
