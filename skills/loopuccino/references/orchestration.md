# Tool-neutral orchestration adapter

Use orchestration only when independent evidence, disjoint work, or a required
specialty is worth more than dispatch and merge cost. Stay single-agent for
small, tightly sequential, or shared-write-heavy work.

## Ownership

- One coordinator owns the contract, shared state, and final judgment.
- One writer owns each shared artifact or file at a time.
- Parallel workers receive read-only lenses or disjoint write sets.
- A verifier receives the artifact, authority, and acceptance contract—not the
  maker's rationale.

If ownership cannot be made disjoint, serialize the work. Never use worker count
as progress evidence.

## Minimum runtime receipts

Before dispatch, map the actual runtime—not guessed command names—to four
observable receipts:

1. worker ready and able to receive the brief;
2. brief consumed, not merely written to a control plane;
3. declared artifact and terminal result collected;
4. worker stopped or its write authority fenced.

If the runtime cannot prove a receipt required for safe work, reduce the design
or remain single-agent.

## Dispatch and report contracts

A dispatch brief names four things: the objective, the output format,
the tools and sources to use, and the task boundary. Briefs missing one
of these produce duplicated work and gaps. Required reading in every
brief: the contract card and the lessons file, in that order, before
any work.

A worker's terminal report answers the coordinator's decision fields
with machine answers and short reasons: deviations from the brief
(count and list), open questions, each oracle's result, and blockers.
The coordinator branches on the answers; the reasons are the audit
trail. Scale dispatch effort to the task — one worker with few calls
for a simple check, parallel workers only for disjoint evidence — and
when parallel workers touch the same artifact, share their traces, not
just summaries.

## Worker brief

Each brief contains only:

- outcome and exact scope;
- allowed reads/writes and ownership;
- authoritative inputs;
- expected artifact;
- acceptance evidence and limits;
- execution tier, from the card's declaration;
- bound, escalation condition, and terminal receipt.

## Lifecycle

```text
ready -> dispatch/consume -> bounded work -> collect/judge -> close/reconcile
```

Dispatch independent work before waiting. Retry only after changing placement,
method, input, or hypothesis. A startup failure is not a task attempt; a
consumed brief with no artifact is. If stop cannot be proved, fence writes and
report the uncertainty rather than claiming termination.

## Fresh challenger

A fresh challenger is a rare read-only reviewer, not routine fan-out. Do not
dispatch one for ordinary failures or on a fixed cadence.

Use it only when complexity grows without acceptance evidence, a mode or
architecture is about to escalate, a high-cost/irreversible commitment
approaches, or the accountable owner requests it.

Give one fresh reviewer the outcome, non-goals, current artifact/change,
acceptance evidence, cost, and proposed machinery. Exclude the maker's rationale.
Require one verdict—`CONTINUE`, `SIMPLIFY`, `REFRAME`, or `STOP`—plus evidence
and one smallest next action.

The coordinator decides whether to adopt it. Allow at most one challenge while
the outcome and architecture baseline remain unchanged; re-arm only after a
material phase change. Never create reviewer chains.
