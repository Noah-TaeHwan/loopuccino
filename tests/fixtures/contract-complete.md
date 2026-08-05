# Contract complete

## State
- state: handed_off
- previous_state: verified

## Outcome and non-goals
- Outcome: the checker reports the loop contract slots it can decide from text.
- Non-goals: no judgement of whether a declared bound is the right bound.

## Authority and action boundary
- Sources and precedence: this handoff first, then the repository README.
- Allowed: read files, edit source and tests, run the local test suite.
- Approval required: releasing, deleting files, adding a dependency.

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

## Acceptance evidence
- Structural: `pytest -q` proves the suite passes; it does not prove the tool is useful.
- Semantic: a reviewer judges whether the diff matches the outcome.
- Operational: none recorded.
- Success: the suite passes AND the diff review is recorded.

## Verification
- command: `pytest -q`
- result: passed

## Next action
Review the README examples and prepare the first release.

## Resume command
`pytest -q`

## Bounds, stopping, and handoff
- Bounds: at most three attempts on the same failure.
- No progress: the same failure repeats without a changed hypothesis.
- Stop without success: a bound is reached or an approval is required.
- Handoff: this file plus the repository is enough to resume.
