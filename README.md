# loopuccino

> Brew a better handoff.

A tiny, local checker for resumable AI coding work.

`loopuccino` checks whether one `handoff.md` contains enough state, evidence, and next-step information for another coding session to resume without guessing.

## Install

After a package-index release, install with `uv`:

```bash
uv tool install loopuccino
```

After a package-index release, install with `pipx`:

```bash
pipx install loopuccino
```

From the GitHub source checkout, install the local CLI with `uv`:

```bash
uv tool install .
```

Or with `pipx`:

```bash
pipx install .
```

For development, install the test extra in a virtual environment:

```bash
uv sync --extra test
```

## Agent Skill

The repository also ships loopuccino as an [Agent Skill](skills/loopuccino/SKILL.md):
a loop-engineering method for iterative, long-running, resumable, or
multi-agent AI work — evidence-closed completion, explicit stopping, recovery,
and handoff. The CLI below is the deterministic gate the skill uses for
checkpoint and handoff documents.

Wire the skill into your agents from a checkout of this repository:

```bash
loopuccino install --platform claude --apply   # ~/.claude/skills/loopuccino
loopuccino install --platform codex --apply    # ~/.codex/skills/loopuccino
loopuccino install --platform agents --apply   # ~/.agents/skills/loopuccino
loopuccino install --platform hermes --dest <your-repo>/hermes/skills --apply
```

Without `--apply` the command only reports each target's state (`OK`,
`MISSING`, `STALE`, `CONFLICT`). Symlink platforms track the checkout;
`hermes` writes a copy that you commit and redeploy in its own repository.
Real directories at a target path are never touched.

## Usage

Write a starter handoff:

```bash
loopuccino init
```

Check one Markdown handoff:

```bash
loopuccino check handoff.md
```

A successful check looks like this:

```text
loopuccino check: handoff.md

PASS  CHECK-OK     Required handoff contract checks passed

Result: PASS (0 errors, 0 warnings)
```

`check` reads one file and does not modify it. `init` writes one file and
refuses to replace an existing one unless you pass `--force`.

## Handoff contract

The file must contain these H2 sections:

| Section | Purpose |
|---|---|
| `State` | `state` and `previous_state` values |
| `Goal` | The intended outcome |
| `Current state` | What is true now |
| `Done` | Completed work or acceptance items |
| `Blocked` | `reason`, `owner`, and `decision_needed`, or `none` for all three |
| `Changed files` | Files changed in the work session |
| `Verification` | `command` and `result` entries |
| `Next action` | The first useful action for the next session |
| `Resume command` | A concrete command, path, or document reference |

Allowed states are `planned`, `in_progress`, `blocked`, `ready_for_review`, `verified`, `handed_off`, and `closed`. A `verified` or `closed` handoff needs a recorded passing result such as `passed`, `success`, or `green`; `loopuccino` does not rerun the command.

Start from the synthetic template in [`template/handoff.md`](template/handoff.md).
`loopuccino init` writes that same file for you.

## Loop contract checks

`loopuccino check --contract handoff.md` adds one optional layer on top of the
handoff contract. It checks whether the document **declares** the five parts of
an execution contract before anyone claims the work is done:

| Slot | Heading the checker looks for | What it adds over the handoff contract |
|---|---|---|
| Outcome and non-goals | `Outcome and non-goals` | `Goal` states the intent; this states the observable result **and what must not change** |
| Authority and action boundary | `Authority and action boundary` | Which inputs win, which acts are allowed, and which need approval |
| Current state and next action | `Current state` plus `Next action`, or a combined `Current state and next action` | Already covered by the handoff contract; accepted in either form |
| Acceptance evidence | `Acceptance evidence` | `Verification` records what was run and what came back; this declares **up front** which check decides which claim, and what it cannot prove |
| Bounds, stopping, and handoff | `Bounds, stopping, and handoff` | Attempt, cost, and time bounds, what counts as no progress, and when to stop without success |

The flag is opt-in. Without it no `CONTRACT-*` diagnostic is ever emitted, so a
handoff that never adopted this contract is never failed for omitting it.

### Why these checks read structure only

These checks decide one question: *is each slot declared, non-empty, and
formatted as a declaration?* They do not decide whether a declared outcome is
the right outcome, whether an action boundary is safe, whether the named
evidence actually proves the claim, or whether the work is genuinely finished.
Those are judgement calls, and a regular expression that imitated them would
produce confident output with nothing behind it. That would break the
[Safety boundary](#safety-boundary) below: `loopuccino` reports structure and
does not vouch for truth.

## Diagnostics and exit codes

- `STRUCT-001`: required section is missing.
- `STRUCT-002`: required section is empty.
- `STATE-001`: state is missing or not allowed.
- `STATE-002`: previous-to-current state transition is not allowed.
- `STATE-003`: `verified` or `closed` has no passing verification result.
- `RESUME-001`: blocked handoff is missing a reason, owner, or decision.
- `RESUME-002`: next action has no explicit target or command.
- `EVIDENCE-001`: non-final state has no passing verification result; this is a warning.

With `--contract`:

- `CONTRACT-001`: a loop contract slot is not declared.
- `CONTRACT-002`: a declared slot has no content.
- `CONTRACT-003`: a declared slot still holds only unfilled `<placeholder>` text.
  A line counts as a placeholder when it is exactly one `<...>` token, optionally
  preceded by a list marker and a `label:` and optionally wrapped in backticks;
  the slot is only reported when every one of its non-blank lines is such a line,
  so this check under-reports rather than guesses.
- `CONTRACT-004`: `Acceptance evidence` labels no `Structural`, `Semantic`,
  `Operational`, or `Success` line; this is a warning, because a label is only
  weak evidence that the planes were actually separated.

| Exit code | Meaning |
|---:|---|
| `0` | No errors; warnings may be present. |
| `1` | Handoff contract errors were found. |
| `2` | Usage or input-file error. |
| `3` | Unexpected checker error. |

## Safety boundary

`loopuccino` is deliberately local and deterministic:

- It uses only the Python standard library at runtime.
- `check` reads one Markdown file and writes nothing.
- `init` writes one file at the path you name, and will not replace an existing
  file unless you pass `--force`.
- It does not execute commands found in the handoff.
- It does not inspect Git or the filesystem beyond reading the input path.
- It does not scan secrets, call a model, make network requests, or upload content.
- It emits human-readable output only.
- It judges the structure of what a document declares. It never judges whether
  those declarations are true, adequate, or well chosen.

## Development

```bash
uv sync --extra test
uv run pytest -q
uv build
```

The project targets Python 3.9 through 3.13. Pull requests run the same test suite across that matrix.

Released changes are recorded in [`CHANGELOG.md`](CHANGELOG.md).

## Name

`loopuccino` is pronounced **loop-oo-CHEE-no**. The canonical spelling is lowercase `loopuccino` for the brand, package, repository, and command.

## License

MIT. See [`LICENSE`](LICENSE).
