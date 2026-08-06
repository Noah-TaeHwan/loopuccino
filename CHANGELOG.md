# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[semantic versioning](https://semver.org/spec/v2.0.0.html).

## [0.10.0] - 2026-08-06

### Changed

- First release published to the Python Package Index (PyPI). No runtime,
  command, or behaviour changes; this release only adds the package-index
  publication path, complete package metadata (SPDX licence, classifiers, and
  project URLs), and a Trusted Publishing workflow on version tags. Installation
  from PyPI is now possible (`pipx install loopuccino` / `uv tool install
  loopuccino`); the Agent Skill still installs from a checkout via
  `loopuccino install`.

## [0.9.1] - 2026-08-06

### Fixed

- The state checker now accepts a handoff that stays in `in_progress` or
  `blocked` across a `previous_state`/`state` update. A durable loop lives
  in `in_progress` across rounds and the card is a living handoff, so a
  same-state progress update is legitimate, not a `STATE-002` violation;
  the checkpoint states (`ready_for_review`, `verified`, `handed_off`,
  `closed`) still may not re-declare themselves.
- `install --platform hermes --force` no longer crashes when the target is
  a symlink. `shutil.rmtree` refuses a top-level symlink, so a refresh over
  a symlinked destination raised instead of replacing it; the symlink is now
  unlinked before the copy, and its target is left untouched.
- The privacy-lint leak gate scans only git-tracked files instead of walking
  the whole working tree, so an untracked or git-ignored scratch file no
  longer turns the local suite red while the committed tree is clean. It
  falls back to a tree walk only outside a git checkout (for example, a
  built sdist).

### Security

- `loopuccino status` strips terminal control characters (C0/C1, carriage
  return, escape) from the loop log and contract card before printing.
  Those files are written by other agents, so an untrusted string can no
  longer emit escape sequences into the reader's terminal.

### Tests

- Added regression coverage for the four items above and the first tests for
  the shipped `validate_source_review.py` (terminal-schema and receipt-
  consistency judgements), which previously had none.

## [0.9.0] - 2026-08-06

### Added

- `loopuccino update`: reports drift between the installed CLI, the
  checkout, the latest GitHub release, and the skill wiring; `--apply`
  pulls the checkout, reinstalls the CLI, and re-verifies. The GitHub
  check degrades gracefully offline, and `update` is documented as the
  only command that uses the network, Git, or a shell.

### Changed

- Execution tier polish from the release review: the harness adapter
  now says the coordinator's declared tier constrains which session
  runs the loop; a verifier is declared as its own named worker group;
  the card template's durable note clearly replaces both role lines;
  and the template pin test asserts the tier slot tokens.

## [0.8.0] - 2026-08-06

### Added

- Execution tier: the contract card declares which capability tier and
  effort run the loop — per role for orchestrated work — filled by a
  grounded recommendation and confirmed with the card's single
  approval. The vocabulary is model-neutral
  (`deep`/`standard`/`light` by effort); harness adapters map tiers to
  real knobs, and dispatch briefs carry the declared worker tier.
- A sixth interview question choosing the loop's execution tier from
  the recommendation and presets.

## [0.7.0] - 2026-08-06

### Added

- Retrospectives: triggered at stalls, milestones, and termination —
  never on a clock — producing one or two evidence-grounded lessons per
  pass in a capped `loop-lessons.md` that every subsequent dispatch
  reads; lessons confirmed twice are promoted into the card's rules.
- Role-based event discipline in the loop log: coordinators record
  dispatches, collections, and decisions; workers record start, issue,
  and terminal receipts.
- Dispatch and report contracts: four-part briefs, and worker reports
  that pair machine answers with narrative reasons so the coordinator's
  decisions branch on parsable fields.
- A retrospectives-and-self-improvement section in the research basis,
  including the counter-evidence on ungrounded self-correction.

## [0.6.0] - 2026-08-05

### Added

- Progress and reporting rules: loops report at round and state-transition
  boundaries (never on a clock), announce once where to look, and check
  progress by reading the executor's trail instead of interrupting it.
- The loop log: an append-only `loop-log.jsonl` beside the contract card
  for durable and orchestrated loops — structure, not content — with the
  event shape documented in Ledger patterns.
- `loopuccino status <card-file>`: prints the loop's state, latest events,
  and next action from the card and the loop log.
- An observability section in the research basis (OpenTelemetry GenAI
  agent spans, Langfuse, community harnesses, Anthropic context
  engineering).

## [0.5.0] - 2026-08-05

### Added

- A decision-split rule in the contract card gate: the card names the
  decision classes that return to the user; everything else is decided
  inside the loop and recorded with its grounds.

### Changed

- Interview conduct hardened from field testing: options are written in
  the user's vocabulary behind a plain-language summary, and concrete
  artifact choices present before/after excerpts.

## [0.4.0] - 2026-08-05

### Added

- Brand assets at `assets/brand/`: an SVG logo (symbol plus wordmark) and a
  square symbol-only mark. Both are pure vectors with no external font, image,
  or script reference, and use a mid-tone palette that stays legible on light
  and dark backgrounds.
- The Agent Skill now presents a contract card before `durable` and
  `orchestrated` work and waits for one approval per contract; `micro` work
  states its contract in one line and proceeds. The approved card is saved
  from the revised `assets/loop-contract.md` template as a
  handoff-compatible file that `loopuccino check <file> --contract`
  validates, and unattended loops list it as a BOOT artifact.
- An opt-in interview mode: on explicit request — or offered once when two
  or more core contract slots would rest on assumptions — a fixed
  five-question skeleton fills the contract card with the user's answers,
  then rejoins the card approval gate unchanged.
- A ledger-patterns reference: six field-tested record-surface patterns
  (three-plane truth, seven-field events, materialized cursor, fingerprint
  reconcile, single-writer append-only ledgers, interference detection)
  with a minimal adoption ladder, for work that outlives a session.
- A research-basis reference: an annotated bibliography of the public
  research behind the method, plus the decisions rejected on evidence
  (completion tokens, unbounded identical fan-out, prose-reinterpreting
  judges).

### Changed

- The README now opens with the logo, the tagline, and CI, release, license,
  and Python-version badges, and is reorganised around what `loopuccino` is, a
  quick start, the CLI with real terminal output, the Agent Skill, and the
  cross-agent install matrix. No documented behaviour changed.

## [0.3.0] - 2026-08-05

### Added

- The loopuccino Agent Skill at `skills/loopuccino/`: the loop-engineering
  method (modes, contract, loop, fresh-eyes challenge, truthful stopping)
  plus a Claude Code harness reference with judge-binding clauses and thin
  goal/loop templates. Skill triggers are bilingual (English/Korean).
- `loopuccino install --platform {claude,codex,agents,hermes}` wires the
  skill into per-agent skill directories: symlinks for claude/codex/agents,
  a copy for hermes (`--dest` required). Check-only by default; `--apply`
  performs the change, `--force` replaces stale symlinks or refreshes a
  hermes copy. `LOOPUCCINO_HOME` overrides the home directory for tests.
- A repository-wide privacy lint in the test suite that fails CI when
  private tokens appear in any tracked text file.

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

Starting with `0.10.0` the package is published to the Python Package Index
(PyPI), installable via `pipx install loopuccino` / `uv tool install
loopuccino`. `0.1.0` and `0.2.0` predate tagging; versions from `0.3.0` onward
are tagged (`v0.3.0` and up) and published as GitHub releases. The dates above
are the dates each version landed on `main`.
