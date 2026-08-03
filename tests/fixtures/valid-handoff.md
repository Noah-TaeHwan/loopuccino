# Example handoff

## State
- state: handed_off
- previous_state: verified

## Goal
Publish a small, testable command-line tool.

## Current state
The implementation is ready for another engineer to resume.

## Done
- [x] Parser and checker are implemented.
- [x] The local test suite passes.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/loopuccino/`
- `tests/`

## Verification
- command: `pytest -q`
- result: passed

## Next action
Review the README examples and prepare the first release.

## Resume command
`pytest -q`
