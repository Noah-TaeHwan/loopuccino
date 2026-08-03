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

## Usage

Check one Markdown handoff:

```bash
loopuccino check handoff.md
```

A successful check looks like this:

```text
loopuccino check: handoff.md

PASS  CHECK-OK    Required handoff contract checks passed

Result: PASS (0 errors, 0 warnings)
```

The command reads one file and does not modify it.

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

## Diagnostics and exit codes

- `STRUCT-001`: required section is missing.
- `STRUCT-002`: required section is empty.
- `STATE-001`: state is missing or not allowed.
- `STATE-002`: previous-to-current state transition is not allowed.
- `STATE-003`: `verified` or `closed` has no passing verification result.
- `RESUME-001`: blocked handoff is missing a reason, owner, or decision.
- `RESUME-002`: next action has no explicit target or command.
- `EVIDENCE-001`: non-final state has no passing verification result; this is a warning.

| Exit code | Meaning |
|---:|---|
| `0` | No errors; warnings may be present. |
| `1` | Handoff contract errors were found. |
| `2` | Usage or input-file error. |
| `3` | Unexpected checker error. |

## Safety boundary

`loopuccino` is deliberately local and deterministic:

- It uses only the Python standard library at runtime.
- It reads one Markdown file and writes nothing.
- It does not execute commands found in the handoff.
- It does not inspect Git or the filesystem beyond reading the input path.
- It does not scan secrets, call a model, make network requests, or upload content.
- It emits human-readable output only.

## Development

```bash
uv sync --extra test
uv run pytest -q
uv build
```

The project targets Python 3.9 through 3.13. Pull requests run the same test suite across that matrix.

## Name

`loopuccino` is pronounced **loop-oo-CHEE-no**. The canonical spelling is lowercase `loopuccino` for the brand, package, repository, and command.

## License

MIT. See [`LICENSE`](LICENSE).
