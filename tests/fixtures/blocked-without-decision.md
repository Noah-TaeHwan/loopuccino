# Blocked without decision

## State
- state: blocked
- previous_state: in_progress

## Goal
Require a complete blocked-state handoff.

## Current state
A decision is needed before work can continue.

## Done
- [x] The blocking reason and owner are recorded.

## Blocked
- reason: The release decision is unresolved.
- owner: Maintainer

## Changed files
- `README.md`

## Verification
- command: `pytest -q`
- result: passed

## Next action
Record the decision needed to resume.

## Resume command
`pytest -q`
