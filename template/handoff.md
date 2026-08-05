# Loop handoff: example task

## State
- state: in_progress
- previous_state: planned

## Outcome and non-goals
- Outcome: the example task is implemented and the local test suite passes.
- Non-goals: no public interface change, no new dependency, no release.

## Authority and action boundary
- Sources and precedence: this handoff first, then the repository README.
- Allowed: read files, edit source and tests, run the local test suite.
- Approval required: releasing, deleting files, adding a dependency, widening scope.
- Conflict policy: follow the precedence above, otherwise record a bounded assumption here.

## Goal
Finish the example task and leave a record another session can resume from.

## Current state
The example task is implemented and the local test suite was run once.

## Done
- [x] The intended change is described here.
- [x] The verification command and its result are recorded.

## Blocked
- reason: none
- owner: none
- decision_needed: none

## Changed files
- `src/`
- `tests/`

## Acceptance evidence
- Structural: `pytest -q` proves the suite runs and every test passes; it does not prove the change is right for a user.
- Semantic: a reviewer reading the diff judges whether the change matches the outcome; it does not prove runtime behaviour.
- Operational: none recorded; nothing here proves a deploy, a delivery, or persisted state.
- Success: the suite passes AND a reviewer records that the diff matches the outcome.

## Verification
- command: `pytest -q`
- result: passed

## Next action
Rerun `pytest -q`, then record the result and the next smallest action in this file.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- No progress: the same failure repeats without a changed hypothesis.
- Stop without success: a bound is reached, an approval is required, or retrying is unsafe.
- Escalation: name the owner and the exact question here before stopping.
- Handoff: this file plus the repository is the minimum another session needs.
