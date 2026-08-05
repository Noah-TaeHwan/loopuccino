# Durable state adapter

Use this adapter only when work must survive interruption or a context/session
boundary. A `micro` loop does not need durable machinery.

## Minimum-state rule

Store a field only when the next executor will use it to select work, verify
acceptance, recover reality, or report truthfully. Default to one current
snapshot. Add an append-only event log only when concurrency, irreversible
actions, or audit requirements make replay necessary.

Minimum snapshot:

```yaml
contract_version: <value>
status: <running|blocked|stopped|completed>
best_known_artifact: <value or locator>
next_action: <one bounded action>
attempt_and_bounds: <used / cap or unavailable>
evidence: [<receipts needed for acceptance>]
blocker_or_open_question: <value or none>
```

Add a unit table only when independent units actually exist:

```yaml
units:
  - id: <stable id>
    status: <pending|active|candidate|verified|blocked>
    owner: <owner or none>
    artifact: <value or none>
    evidence: [<receipts>]
    next_action: <value or none>
```

`candidate` means an artifact exists but acceptance has not passed. `verified`
means the unit's own acceptance conjunction passed. A loop is `completed` only
when the loop-level success conjunction passes.

## Recovery

At resume and before terminal reporting:

1. Read the contract, snapshot, artifact, and observable runtime.
2. Compare recorded state with current reality; do not trust intention as fact.
3. Record or report every mismatch before updating the snapshot.
4. Continue from the highest-priority safe action, or report `BLOCKED` when no
   safe transition exists.

If an event log is justified, events are observations—not desired future state.
Keep only the fields needed to replay the relevant decision: unit, prior/new
state, actor, evidence, and next action.

## Handoff

Read back the durable handle before relying on it. A handoff contains the
contract version, best-known artifact, current status, acceptance evidence,
unverified scope, blocker/open question, and one next action. If no durable
surface exists, return this capsule for paste-back instead of inventing storage.

## When one handle stops being enough

When work crosses a second session, involves workers, or needs audit-grade
history, a single snapshot cannot answer who did what, when, and why. Read
[Ledger patterns](ledger-patterns.md) for the record surfaces that scale
past this adapter — and climb that ladder one rung at a time.
