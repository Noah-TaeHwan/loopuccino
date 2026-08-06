---
name: loopuccino
description: Designs scale-adaptive execution loops and reusable meta-prompts. Use when AI work is iterative, long-running, resumable, unattended, cross-session, high-risk, or multi-agent and needs evidence-closed completion, explicit stopping, recovery, challenge, or handoff (loop engineering, goal/loop contract). 한국어 트리거 - 루프 엔지니어링, 장기 실행, 무인 루프, 재개 가능, 핸드오프, 인수인계, goal 계약, 루프 계약, 증거 종결.
---

# Loop Engineering

## Purpose

Turn underspecified AI work into:

1. a portable execution contract that does not depend on hidden context;
2. the smallest loop that can act, check evidence, decide what follows, and stop
   truthfully.

This skill is domain-, model-, tool-, and storage-neutral. It does not guarantee
correctness. It makes intent, progress, evidence, uncertainty, and stopping
observable. Write generated artifacts in the user's language unless requested
otherwise.

If the user asks for execution, apply the contract and lead with the result. If
they ask for a reusable design, delegation brief, or handoff, emit the contract
and meta-prompt package instead.

## Use the smallest mode

Skip the loop when the task is one-step, low-risk, reversible, and directly
verifiable.

| Mode | Use when | Minimum mechanism |
|---|---|---|
| `micro` | Iteration or challenge fits in one response | in-response state, bounded rounds, terminal report |
| `durable` | Work must survive interruption or a context boundary | verified state handle and recovery rules |
| `orchestrated` | Independent evidence or disjoint parallel work justifies coordination | durable mode plus ownership and worker receipts |

Do not promote modes merely because tools or agents are available. Read
[Durable state](references/loop-state.md) only for `durable` or `orchestrated`
work. Read [Orchestration](references/orchestration.md) before dispatching any
worker. When work spans sessions or agents, read
[Ledger patterns](references/ledger-patterns.md) before designing the record
surfaces.

## Compile the minimum contract

Ask only when missing information would change scope, authority, an irreversible
act, or acceptance. Otherwise state a bounded assumption and continue.

Define five things:

1. **Outcome and non-goals** — the observable result and what must not change.
2. **Authority and action boundary** — inputs, precedence, allowed acts, and acts
   requiring approval. Never invent paths, commands, tests, data, owners, tools,
   or runtime state.
3. **Current state and next action** — the smallest unit or iteration, the
   best-known artifact, and how the next action is selected.
4. **Acceptance evidence** — which structural, semantic, and operational checks
   decide which claims, including their limits.
5. **Bounds, stopping, and handoff** — attempt/cost/time/no-progress bounds,
   task-specific success, non-success stops, and what another agent needs next.

When the user asks for a reusable prompt or execution design, read
[Meta-prompt contract](references/meta-prompt.md) and use the
[loop contract](assets/loop-contract.md) or
[kickoff prompt](assets/kickoff-meta-prompt.md) template as needed. For source-grounded audits,
reviews, comparisons, or reconciliations, read
[Source-grounded review](references/source-grounded-review.md). These adapters
add requirements only to the tasks that need them. Use them to select necessary
details; never reproduce an adapter wholesale.

## Contract card and approval gate

`micro` work needs no card: state the contract in one line (outcome, check,
stop) and proceed.

Before acting on `durable` or `orchestrated` work, present a **contract
card** in the user's language and wait for one approval. The card shows: the
mode and why; outcome and non-goals; authority and action boundary; current
state and next action; acceptance evidence; bounds, stopping, and handoff;
the execution tier; and **Assumptions** — everything filled in without
asking. Use the host's
question UI when it has one; otherwise accept a plain text approval. If the
user explicitly waives the card, record the waiver as the approval and
proceed.

The **execution tier** declares who runs the loop — capability tier and
effort per role, in model-neutral vocabulary — filled by a
recommendation from stated signals and recorded with its grounds. Read
[Execution tier](references/execution-tier.md) for the vocabulary,
presets, and signals; harness adapters map tiers to real knobs.

Approval is per contract, not per iteration: one approval covers every
iteration, re-entry, and worker dispatch of that loop. Re-present the card
only when the contract itself changes — outcome/non-goals, authority,
acceptance evidence, bounds, or execution tier. Current-state updates
never require re-approval.

**Decision split.** The card's authority boundary names the decision
classes that return to the user — outcome or scope changes, authority
changes, irreversible or externally visible acts, and changes to
acceptance evidence — and delegates the rest. Editorial, formatting,
operational, and sequencing calls are made inside the loop and recorded
in the card with their grounds, not asked. A loop that returns delegated
decisions to the user has stopped being a loop.

Save the approved card as the loop's contract file (default
`loop-contract.md`, from the [card template](assets/loop-contract.md)). The
card is the loop's first handoff: it must pass
`loopuccino check <file> --contract` immediately after saving, it grows into
the living handoff as the loop runs, and unattended loops list it as a BOOT
artifact. If the user asks for an interview ("interview", "인터뷰"), or if
two or more of the three core slots (outcome, authority, acceptance
evidence) would rest on assumptions for durable or orchestrated work,
follow [Interview mode](references/interview.md): a fixed five-question
skeleton that fills the card together and then rejoins this gate. Offer the
interview at most once per contract; declining means proceeding on stated
assumptions.

## Run the loop

```text
ACT -> CHECK -> DECIDE
 ^                |
 +----- REVISE ---+
```

- **ACT:** take one owned, bounded action and preserve the best-known artifact.
- **CHECK:** compare the result with the declared acceptance evidence. Separate
  structural, semantic, and operational claims; a pass in one plane does not
  prove another.
- **DECIDE:** accept, revise with a changed hypothesis, choose another safe
  action, escalate an authority question, or stop. Repeating an action without
  new evidence or a changed hypothesis is not progress.

Persistent modes load and reconcile observed state before `ACT`, then record the
result and receipt after `CHECK`. Do not add ledgers, queues, workers, or storage
to `micro` work unless the contract actually requires them.

## Progress, reporting, and the loop log

Report at round and state-transition boundaries, not on a clock: no
surveyed harness reports on a fixed time interval, and a quiet loop is
indistinguishable from a stalled one only when it leaves no trail. When a
persistent loop starts, tell the user once where to look — the contract
card's path and, when one exists, the loop log — so they can check
progress at any time without asking.

Check progress by reading the executor's trail — files, receipts, commit
history — never by interrupting the executor to ask how it is going.

`durable` and `orchestrated` loops keep a machine-readable **loop log**
(default `loop-log.jsonl`) beside the card: one JSON object per line,
append-only, recording structure rather than content. See
[Ledger patterns](references/ledger-patterns.md) for the event shape.
`loopuccino status <card-file>` prints the current state, the latest
events, and the next action from these two surfaces.

## Fresh-eyes challenge

This is a rare interrupt inside `DECIDE`, not another loop phase and not a fixed
cadence. Routine failures do not trigger it.

Trigger one fresh challenge only when at least one is true:

- the proposed response to stalled evidence adds rules, files, agents, adapters,
  or coordination while acceptance evidence has not improved;
- the loop is about to promote into `durable`/`orchestrated` mode or commit to an
  irreversible or high-cost architecture;
- the user or accountable owner explicitly requests a fresh-eyes check.

Use one fresh human, clean context, or read-only independent agent. Give it only
the original outcome and non-goals, current artifact or change, acceptance
evidence, cost, and proposed added machinery—not the maker's rationale. It
returns exactly one verdict:

```text
CONTINUE | SIMPLIFY | REFRAME | STOP
Evidence: <observable reason>
Next: <one smallest action>
```

The coordinator owns the final decision and records whether the verdict was
adopted. Allow at most one challenge while the outcome and architecture baseline
remain unchanged. Re-arm only after a material objective or architecture-phase
change. Never create reviewer chains.

## Retrospectives

A retrospective distills what the loop has learned into instructions
that change the next dispatch. Do not retrospect on a clock or after
every round — no surveyed harness does. Trigger one when:

- the no-progress counter fires (two rounds without improved evidence);
- an acceptance-evidence axis completes (a milestone);
- the loop terminates (always, briefly);
- the user asks.

A lesson is not a feeling. Each one names its trigger, the instruction
that replaces the failing behavior, and the evidence event it came from
— one or two lessons per retrospective, appended to `loop-lessons.md`
beside the card (see [Ledger patterns](references/ledger-patterns.md)
for the schema and caps). Ground every lesson in an external signal —
an oracle result, a measurement, a user correction. A model reflecting
on its own unverified reasoning degrades it; the published evidence on
this is unambiguous.

A lesson that is never re-read is decoration. The next dispatch brief
lists the lessons file as required reading, and a lesson confirmed
twice is promoted into the card's rules by the coordinator —
accumulation is automatic, promotion is curated. On stall
retrospectives, state the root cause of the failure before revising the
plan, and revise facts and plan as separate steps.

## Stop and report truthfully

`COMPLETED` is allowed only when the task-specific success conjunction was
evaluated true with the evidence it requires. A budget limit, tool success,
worker response, input count, or partial check is never completion by itself.
An executor may not invent a missing acceptance oracle after doing the work or
credit its own review as independent evidence unless the contract explicitly
made that self-check the oracle before execution.

When a bound is reached or safe progress is exhausted, preserve the best-known
artifact and return `PARTIAL`, `BLOCKED`, or `STOPPED`. In a one-shot runtime,
return the best current result now; do not end with “still analyzing,” “wait,” or
a future-report promise.

Every terminal response contains:

```text
Status/result  COMPLETED | PARTIAL | BLOCKED | STOPPED, plus the result
Evidence       reproducible observations and receipts
Unverified     unchecked, out-of-scope, uncertain, or none
Stop/next      why the loop stopped or the next bounded action and owner
```

Do not claim persistence, delivery, permission, runtime state, or ownership
without an operational receipt. Do not cross from read/report into mutation,
external delivery, or changed authority without approval.

## Harness adapters

For Claude Code, read
[Claude Code goal/loop](references/claude-code-goal-loop.md) before setting
up an unattended or judged loop, and instantiate the
[goal template](references/templates/goal.md) and
[loop template](references/templates/loop.md) per project. Other harnesses
can reuse the same templates; only the command surface differs.

## References

- [Meta-prompt contract](references/meta-prompt.md)
- [Execution tier](references/execution-tier.md)
- [Durable state](references/loop-state.md)
- [Orchestration](references/orchestration.md)
- [Ledger patterns](references/ledger-patterns.md)
- [Research basis](references/research-basis.md)
- [Source-grounded review](references/source-grounded-review.md)
- [Loop contract template](assets/loop-contract.md)
- [Loop lessons template](assets/loop-lessons.md)
- [Kickoff meta-prompt template](assets/kickoff-meta-prompt.md)
- [Claude Code goal/loop](references/claude-code-goal-loop.md)
- [Goal template](references/templates/goal.md)
- [Loop template](references/templates/loop.md)
