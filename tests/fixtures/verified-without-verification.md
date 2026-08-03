# Verified without passing verification

## State
- state: verified
- previous_state: ready_for_review

## Goal
Require evidence before verified state.

## Current state
The recorded command did not pass.

## Done
- [x] The fixture represents missing passing evidence.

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
Record a passing verification result.

## Resume command
`pytest -q`
