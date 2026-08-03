# Failing verification

## State
- state: verified
- previous_state: ready_for_review

## Goal
Require a passing result for verified state.

## Current state
The verification command failed.

## Done
- [x] The fixture records the failed command.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/loopuccino/`

## Verification
- command: `pytest -q`
- result: failed

## Next action
Fix the failing test and rerun the command.

## Resume command
`pytest -q`
