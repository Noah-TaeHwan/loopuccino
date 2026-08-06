# Execution tier — who runs the loop, at what strength

The contract names what the loop must achieve and how it stops. This
reference names who executes it: which capability tier of model, at
which effort, for each role. Tier is contract material because it
changes cost and quality directly — so the card declares it, the one
approval covers it, and dispatch briefs carry it to workers.

The vocabulary is model-neutral: no model names appear here or in the
card. Harness adapters map tiers to the runtime's real knobs — for
Claude Code, see [the harness adapter](claude-code-goal-loop.md).

## Vocabulary

Two axes, declared per role:

- **Capability tier**: `deep` (highest reasoning capability) /
  `standard` / `light` (fast, low-cost).
- **Effort**: `high` / `medium` / `low` — the reasoning-effort knob
  where the harness has one; omit where it does not.

Roles:

- `durable` work declares one `executor:` line.
- `orchestrated` work declares `coordinator` and `workers`; worker
  groups may differ — name them when they do.
- A verifier defaults to one capability tier above the workers it
  judges; when workers are already `deep`, keep the tier and raise
  effort instead. A verifier is declared as its own named worker
  group in the card.

## Presets

| Preset | Coordinator | Workers | Fits |
|---|---|---|---|
| deep-deep | deep/high | deep/high | high-risk work where workers also judge |
| deep-light | deep/high | light/low | mechanical fan-out; judgment concentrated in the coordinator |
| standard | standard/medium | standard/medium | ordinary work |
| economy | standard/medium | light/low | low-risk, cost-first work |

Presets are options, not the default behavior. The default is a
recommendation: fill the card's tier from the signals below and record
the grounds beside it, the same way Assumptions are recorded.

## Recommendation signals

Recommend from stated signals, never from feel:

- judgment, merging, or adjudication concentrated in a role raises
  that role;
- mechanical repetition lowers the workers;
- irreversible or high-risk acts in the contract raise the tier;
- a stated cost constraint lowers it.

The recommendation is one line in the card with one line of grounds.
The user confirms or overrides it with the same single approval that
covers the card. Changing the tier later is a contract change: it
re-presents the card, like a change to bounds.
