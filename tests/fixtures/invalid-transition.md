# Invalid transition

## State
- state: planned
- previous_state: verified

## Goal
Reject impossible state transitions.

## Current state
The transition does not follow the contract.

## Done
- [x] The invalid transition is intentional for this fixture.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/loopuccino/`

## Verification
- command: `pytest -q`
- result: passed

## Next action
Correct the recorded state transition.

## Resume command
`pytest -q`
