# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[semantic versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-08-05

### Added

- `loopuccino init [path] [--force]` writes a starter handoff. It refuses to
  replace an existing file unless `--force` is passed, and exits `2` when it
  refuses.
- `loopuccino check --contract` adds an opt-in layer that checks whether a
  document declares the five parts of an execution contract: outcome and
  non-goals, authority and action boundary, current state and next action,
  acceptance evidence, and bounds/stopping/handoff.
- `CONTRACT-001` (slot not declared), `CONTRACT-002` (slot declared but empty),
  and `CONTRACT-003` (slot holds only unfilled placeholders) report as errors;
  `CONTRACT-004` (no labelled evidence plane in `Acceptance evidence`) reports
  as a warning.

### Changed

- `template/handoff.md` now also declares the loop contract slots, and is the
  same text `loopuccino init` writes.
- The diagnostic code column widened from 11 to 12 characters so that
  `CONTRACT-001` stays aligned with the other codes.
- The documented safety boundary now separates the two commands: `check` writes
  nothing, and `init` writes exactly one file at the path it is given.

### Unchanged

- Without `--contract`, the diagnostics for a given file are identical to
  `0.1.0`.
- The exit code contract (`0`, `1`, `2`, `3`), the standard-library-only
  runtime, and Python 3.9 support.

## [0.1.0] - 2026-08-03

### Added

- `loopuccino check <handoff.md>` validates a Markdown handoff for resumable AI
  coding work.
- `STRUCT-001`, `STRUCT-002`, `STATE-001`, `STATE-002`, `STATE-003`,
  `RESUME-001`, `RESUME-002`, and `EVIDENCE-001` diagnostics.
- Exit codes `0` (clean), `1` (contract errors), `2` (usage or input error), and
  `3` (unexpected checker error).
- A synthetic handoff template and fixture-based tests across Python 3.9
  through 3.13.

No version has been published to a package index yet, and the repository has no
release tags. The dates above are the dates each version landed on `main`.
