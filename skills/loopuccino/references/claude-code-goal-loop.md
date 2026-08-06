# Claude Code harness: judged goals and self-paced loops

How to instantiate an `orchestrated` loop on the Claude Code harness with two
commands: `/goal` (a Stop-hook judge that must approve termination) and
`/loop` (self-paced re-entry wake-ups). Field-tested on a 16-unit
documentation loop run by two different coordinator models; every rule below
exists because its absence caused a real failure.

## The two mechanisms

| Command | What it drives | Failure mode when misused |
|---|---|---|
| `/goal <text>` | An external judge grades the transcript against the text every time the session tries to stop | The judge re-interprets narrative prose and can deadlock the session on an unmeetable reading |
| `/loop [interval] <prompt>` | Re-fires a prompt; with no interval the agent schedules each wake-up itself | A fat prompt is re-injected on every wake-up and taxes every iteration |

Use them together: `/loop` paces iterations, `/goal` guards termination.

## Judge binding — put these three clauses in every goal text

1. DONE is decided only by the oracle commands listed in the goal, all
   exiting 0. The judge reads the latest recorded runs of those commands and
   nothing else.
2. Narrative text in the goal is working direction, not an acceptance
   condition.
3. Evidence recorded in the repository or ledgers counts even when it was
   produced outside the current session. The judge grades state, not session
   activity.

Corollary — the checker-first rule: when a completion item cannot be checked
by a command, extend the checker until it can. Never add the item to the goal
as prose; prose is where judges drift.

## Why: same text, two adjudicators

The same goal text once ran under two harnesses. A self-judged continuation
loop (no external judge) read "close both queues together" as a
work-ordering principle and finished cleanly. An external Stop-hook judge
read the same phrase as a demand for an in-session unified act that could no
longer be performed without destroying closed work, and deadlocked the
session repeatedly until the owner cleared the goal. A goal contract is a
pair: the text AND the adjudicator. Port both, or bind the judge to machine
oracles.

## Self-paced /loop

Keep the loop prompt thin (see [loop template](templates/loop.md)); procedure
belongs in boot artifacts on disk, not in the re-injected prompt. Match each
wake-up to what you are waiting for: sleep through a worker window (typically
15-25 minutes) instead of polling, and re-enter immediately when the next
transition is ready. On DONE or BLOCKED, stop the loop explicitly and notify
the owner.

## Unattended write access

Before starting an unattended run, have the owner declare standing push
approval for the loop's feature branch only; shared branches stay
approval-gated. Commit at every settled transition so the unrecorded window
stays small: a coordinator can die mid-loop (usage limits, crashes), and the
next one resumes from ledgers, not from memory.

## Execution tier mapping

The card's model-neutral tier vocabulary
([Execution tier](execution-tier.md)) maps to real knobs on this
harness:

| Card declares | Claude Code knob |
|---|---|
| capability tier (`deep`/`standard`/`light`) | `model` on the Agent tool or Workflow `agent()`: resolve to the strongest, default, and fastest model identifiers the installed harness currently offers — never hard-code model names in the card |
| effort (`high`/`medium`/`low`) | `effort` on the same calls, using the harness's current scale; omit when the harness exposes no effort knob |

The coordinator is usually the session itself, so its declared tier
constrains which session runs the loop rather than being a knob set at
dispatch. Workers confirm the applied model and effort in their start
receipt; a mismatch with the card's declaration is BLOCKED, never a
silent downgrade (trap 3 below).

## Worker dispatch traps (all observed in production)

1. **Prompt-injection boot race** — an injected prompt can sit unsubmitted in
   a worker terminal. Within 60 seconds of dispatch, verify an activity
   signal (context gauge, output delta); if absent, re-send the submit key.
2. **Ledger interference** — after every ledger edit, re-hash and compare on
   the next wake-up; concurrent sessions can silently revert or commit your
   dirty state.
3. **Receipt mismatch** — a worker that does not confirm the declared
   agent/model/effort in its start receipt and report header is BLOCKED,
   never silently downgraded.
4. **Report-contract drift** — when a worker violates the report contract but
   the content is sound, record the violation and judge the content on its
   merits; do not force a second completion signal.

## Checkpoints and seals are handoffs

Write every checkpoint, BLOCKED seal, and terminal report as a handoff
document and gate it with `loopuccino check <file> --contract`. The document
must let a fresh session resume without guessing: state, evidence, receipts,
next action, resume command.
