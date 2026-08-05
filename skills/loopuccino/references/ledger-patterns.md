# Ledger patterns — record surfaces for work that outlives a session

Reach for these patterns when work spans sessions or agents: `orchestrated`
mode, or `durable` work long enough that a single state handle
([Durable state](loop-state.md)) can no longer answer "who did what, when,
and why". The organizing claim: **record surfaces outlive agents.** When
the truth lives in the ledgers rather than in any coordinator's memory, a
coordinator can die mid-loop — a usage limit, a crash — and a different
agent, even one from a different vendor, resumes with zero loss of product
state. This has been demonstrated in production.

Every pattern below is Problem / Structure / Rules / Field-tested traps.
Examples use a synthetic project ("acme").

## 1. Three-plane truth

**Problem.** Any single record lies eventually: an agent reports "done"
without artifacts; artifacts exist that nobody accepted; a completion
signal fires for work whose output was later reverted.

**Structure.** Keep three planes with distinct owners and shapes:

- **Artifact plane** — the work products and their version-control state:
  what actually exists, and at which commit it was closed.
- **Coordination plane** — tasks, dispatches, and completion signals: who
  was asked to do what, and which attempt settled.
- **Narrative plane** — the event journal: why each transition happened,
  with receipts.

**Rules.** Completion is a conjunction across planes: the artifact exists
AND its acceptance settled AND the journal records why. No plane's "done"
statement is evidence by itself. At every loop re-entry, reconcile — read
all three planes and resolve disagreements before acting.

**Field-tested traps.** Closing a unit because the coordination plane shows
a completion signal without checking the artifact plane — the worker sent
"done" but the file never landed. The reverse: counting file existence as
completion when no acceptance ever ran.

## 2. Seven-field events

**Problem.** Prose journals ("fixed the validator, looks good now") cannot
be replayed, audited, or trusted later.

**Structure.** The narrative plane's unit is an event with seven fields:
when (timestamp read from the clock, not remembered), who (actor plus
terminal or session identity), what, where (files, ledgers, systems
touched), why (the evidence that forced this transition), how (commands,
method), result (what is now true, with receipts: IDs, hashes, paths, exit
codes).

**Rules.** Without file:line, hashes, commands, and the next verification
oracle, a record is a claim, not completion evidence. Record negative
scope too: what was checked and found empty. Write the event before moving
to the next transition, not at the end of the day.

**Field-tested traps.** Summary journals written after the fact — when a
coordinator died mid-run, everything since the last event was
unreconstructable, and the recovery cost equaled the gap size. Timestamps
invented from context instead of read from the clock.

## 3. Materialized cursor

**Problem.** With many units in flight, re-deriving "what's next" from the
full ledgers on every iteration is slow and error-prone.

**Structure.** A derived pointer file (a manifest) that caches the current
position: per-unit status, settled rounds, open debts, and a fingerprint
of the state it was derived from. It is a cache, never a policy source —
it must be regenerable from the three planes at any time.

**Rules.** Rebuild-and-verify at every boot and after every settled
transition. If the cursor and the planes disagree, the planes win.
Counter-intuitive but load-bearing: if the fingerprint includes the
artifact plane's commit head, the cursor is **always dirty immediately
after a commit** — that is by design, and re-snapshotting is the canonical
procedure, not a bug to fix.

**Field-tested traps.** Treating the perpetually-dirty cursor as an error
and committing it "to clean up" — a concurrent session did exactly this
with a misleading message, and only a content diff proved the state was
intact. Promoting the cursor to a policy ledger, after which it diverges
from the planes and both claim authority.

## 4. Fingerprint drift and reconcile

**Problem.** Between iterations, reality moves: commits land, workers
finish, files change. Acting on a stale picture corrupts the record.

**Structure.** A fingerprint — a hash over the observable state that
matters (artifact heads, ledger digests, a coordination snapshot) —
recorded in the cursor and recomputed at every entry.

**Rules.** The order is fixed: measure reality, then write the record,
then verify the record matches reality with an exit-code oracle. On drift,
re-derive the record from reality and journal why — never edit reality to
match the record, and never force the fingerprint forward without a
reconcile event. Two consecutive entries with the same fingerprint and no
possible transition is a technical block: stop and report instead of
spinning.

**Field-tested traps.** Snapshotting before the last ledger edit of the
iteration, so the fingerprint is stale by one write and every later entry
reports phantom drift.

## 5. Single writer, append-only

**Problem.** Two writers on one ledger produce silent lost updates; edited
history destroys the audit value that justified the ledger.

**Structure.** Shared ledgers (journal, decisions, cursor) have exactly
one writer at a time, taken and released explicitly with owned paths
listed. Reviewers and verifiers write only their own report files. Ledgers
are append-only: corrections are new events that supersede, never edits to
old rows.

**Rules.** Take the writer lock before editing; release it after the
transition settles. Stage only owned paths — never a repository-wide add.
A stale lock from a dead session is released only after verifying the
holder is gone, and the release itself is journaled.

**Field-tested traps.** A coordinator died holding the writer lock with
hours of work unjournaled; the successor reconstructed from the other two
planes — survivable precisely because the planes were separate. The
backfilled events were legitimate only because each was evidence-based and
marked retroactive.

## 6. Interference detection

**Problem.** Other sessions, automations, and sync tools write to the same
repository while the loop runs. Undetected concurrent writes silently
corrupt ledgers.

**Structure.** After every ledger edit, record the file's hash in working
state. At the next wake-up, re-hash and compare before writing anything.

**Rules.** A mismatch is an interference signal, not an error to paper
over: diff the content, adjudicate — accept the foreign change, or restore
and re-apply yours — and journal the adjudication as its own event. Never
silently merge. Know your environment's ambient writers before designing
the workflow.

**Field-tested traps.** An unknown actor reverted two ledgers to an
earlier commit mid-run; only the hash comparison caught it, and edits made
on top of the reverted base had to be re-applied. A backup plugin
auto-committed and auto-pushed ledger edits before review — "commit, then
review, then push" is not a valid design in an environment with ambient
auto-push; the detection rule caught it and the workflow had to change.

## The loop log

Persistent loops keep a machine-readable run log beside the contract
card: `loop-log.jsonl`, one JSON object per line, append-only, single
writer. JSON is deliberate: models are less likely to inappropriately
edit or overwrite JSON than Markdown, so the log stays trustworthy while
the card stays readable.

One event per line, five field groups:

```json
{"ts":"2026-08-05T12:00:00Z","loop":"loop-contract.md","round":3,"actor":"fix-worker","result":{"status":"pass","reason":"18/18 defects re-verified"},"next":"independent re-measurement"}
```

- `ts` — ISO 8601 time; `loop` — correlation handle (the card file);
  `round` — sequence number; `actor` — who acted; `result` — a machine
  `status` paired with a short narrative `reason`; `next` — the selected
  next action.
- Record structure, not content: no payloads, no secrets, no user data.
  Content stays in the artifacts the events point to.
- During a long round, append an event per completed sub-step so the
  trail stays observable — the user tails the log; nobody interrupts the
  executor to ask how it is going.
- The no-progress predicate reads off the log: consecutive events with an
  unchanged `result` and no new hypothesis. In published ablations, an
  orchestrator that kept such ledgers and replanned on stalls lost 31%
  of its task performance without them, and treated more than two
  stalled rounds as the signal to replan.

## Role-based events and the lessons file

Each role writes its own events to the loop log. The coordinator
records dispatches (round, worker, scope), collections (the verdict on
a worker's report), and decisions — every delegated decision lands as
an event with its grounds. Workers record a start receipt, any mid-work
issue the moment it blocks them, and a terminal receipt. An event a
role does not write is work the record surfaces never saw.

Worker reports pair a machine answer with a narrative reason per field
— `{"deviations": {"answer": 0, "reason": "followed the brief"}}` — and
the coordinator's decisions branch on the answers alone: deviations,
open questions, oracle results, blockers. The reasons stay as the audit
trail. This is the shape production orchestrators enforce as parsable
schema.

Lessons accumulate in `loop-lessons.md` beside the card, one entry per
lesson:

    ### Lesson: <name>
    - Trigger: <the situation that produced it>
    - Instruction: <what to do instead, concretely>
    - Evidence: <the log event or measurement it came from>
    - Added: <round or date>

Caps are part of the contract: one or two lessons per retrospective,
and when the file outgrows a screen, merge or retire entries — a stale
or vague lesson ("be careful") costs attention that live ones need.
Retire a lesson when it is promoted to a card rule or its trigger can
no longer occur.

## Minimal adoption ladder

Do not start with three planes. Add a surface only when its absence has a
name:

1. Start with **one contract card file** (see the skill body's contract
   card gate) — the artifact plane's seed and the narrative's first event.
2. When work crosses a second session, split out a **narrative journal**
   (seven-field events).
3. When workers exist, add the **coordination plane** (tasks, dispatches,
   completion signals) — and once transitions outgrow manual tracking, the
   **materialized cursor**.
4. Only when parallel writers exist, add the **writer lock and hash
   comparison**.

This is the smallest-mode principle applied to record-keeping: every rung
must earn its existence with an observed failure, not a fear.
