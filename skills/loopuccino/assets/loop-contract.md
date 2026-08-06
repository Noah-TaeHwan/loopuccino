# Loop contract — `<loop-id>`

The approved contract card and the loop's living handoff, in one file. Fill
every `<...>` slot, present the card for approval before `durable` or
`orchestrated` work, then keep this file current as the loop runs —
`loopuccino check <this-file> --contract` must stay green from the moment it
is saved.

## State

- state: planned
- approved_by: `<owner>`
- approved_at: `<YYYY-MM-DD HH:MM>`
- mode: `<micro | durable | orchestrated>` because `<observable reason>`

## Outcome and non-goals

- Outcome: `<observable result>`
- Non-goals: `<what must not change>`

## Authority and action boundary

- Sources and precedence: `<authoritative inputs in order>`
- Allowed: `<bounded reversible actions>`
- Approval required: `<irreversible, external, or scope-changing actions>`
- Conflict policy: `<precedence, escalation, or bounded assumption>`
- Decision split: `<decision classes that return to the user; the rest is decided in the loop and recorded here with grounds>`

## Execution tier

- coordinator: `<deep | standard | light>` / `<high | medium | low>` effort
- workers: `<deep | standard | light>` / `<high | medium | low>` effort
- grounds: `<the stated signal behind this recommendation>`

`durable` work replaces the coordinator and workers lines with one
`executor:` line.

## Assumptions

- `<everything filled in without asking, and why each is safe>`

## Goal

`<one sentence tying the outcome to this loop>`

## Current state

`<starting point and best-known artifact or verified handle>`

## Done

- [ ] `<first atomic transition>`

## Blocked

- reason: none
- owner: none
- decision_needed: none

## Changed files

- `<owned paths>`

## Acceptance evidence

- Structural: `<check>` proves `<claim only>`; not `<limit>`.
- Semantic: `<source/rubric/adjudicator>` judges `<claim>`; not `<limit>`.
- Operational: `<receipt/readback>` proves `<state>`; not `<limit>`.
- Success conjunction: `<A AND B AND C>`

## Verification

- command: `<oracle command>`
- result: not yet run

## Next action

`<first atomic transition and how it will be verified>`

## Resume command

`<exact command a fresh session runs first>`

## Bounds, stopping, and handoff

- Bounds: `<attempt/cost/time values or unavailable>`
- No progress: `<observable predicate>`
- Stop without success: `<budget, block, repeat, unsafe>`
- Escalation/resume: `<owner, question, fallback, unlock condition>`
- Handoff: this file plus `<minimum extra state>` is what another session needs.

## Fresh-eyes challenge

Omit when inapplicable.

- Compound trigger: `<complexity without evidence | mode escalation | high-cost commitment | explicit request>`
- Fresh reviewer: `<human | clean context | read-only agent>`
- Verdict: `<CONTINUE | SIMPLIFY | REFRAME | STOP>`
- Cooldown: once while outcome and architecture baseline remain unchanged

## Terminal report

- Status/result:
- Evidence:
- Unverified:
- Stop/next and owner:
