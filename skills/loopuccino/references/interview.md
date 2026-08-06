# Interview mode — filling the contract card together

An opt-in path that replaces assumptions with the user's answers for the
slots most likely to be wrong. It is a fixed six-question skeleton, not an
open-ended survey, and it always ends by rejoining the contract card gate:
present the filled card, get the one approval, save it, run
`loopuccino check <card-file> --contract`. The interview changes how the
card is filled, never whether it is approved.

## Entry

1. **Explicit request** — the user says "interview" (or the equivalent in
   their language, e.g. "인터뷰").
2. **One offer on underspecification** — while compiling the card for
   `durable` or `orchestrated` work, if two or more of the three core slots
   (outcome and non-goals; authority and action boundary; acceptance
   evidence) would have to be filled by assumption, offer once before
   acting: interview, or proceed on stated assumptions? If declined,
   proceed on assumptions and do not offer again for the same contract.
   Never offer for `micro` work.
3. **Micro plus explicit request** — an explicit interview request on
   micro-sized work escalates to the card flow (the user wants to see the
   contract); the mode itself may stay `micro`.

## The six questions (fixed order)

| # | Ask | Fills |
|---|---|---|
| 1 | What does "done" look like, and what must not change? | Outcome and non-goals |
| 2 | What may I do without asking, and what always needs your approval? | Authority and action boundary |
| 3 | What decides completion? Offer detected candidates (test runner, checker, build command) as options. | Acceptance evidence |
| 4 | When should I stop? (attempt/cost/time bounds, behavior when blocked) | Bounds, stopping, and handoff |
| 5 | Should this keep running while you are away? | State: mode, with the answer as the reason |
| 6 | What strength should this loop run at? Present the recommended execution tier with its grounds, then the presets. | Execution tier |

## Conduct

- One question at a time, short, in the user's language. Use the host's
  question UI when it has one; question 3 especially should present
  detected oracle candidates as options.
- At most two follow-up questions per contract, derived from answers. If
  more would be needed, fill the rest by assumption and record them in the
  card's Assumptions section.
- Skip any question the conversation has already answered; record the
  answer in the card instead of re-asking.
- If the user says "you decide" (or equivalent) at any point, end the
  interview immediately and fill the remaining slots by assumption.
- Write options in the user's vocabulary, not the coordinator's shorthand.
  Lead with a two- or three-sentence plain-language summary of where the
  work stands before presenting options; an option label that names an
  internal artifact or process the user never saw will not be understood.
- When a question chooses between concrete changes to an artifact, show
  the actual before/after excerpts (use the host UI's preview affordance
  when it has one). A described change is invisible; a shown change is
  decidable.

## Exit

Rejoin the contract card gate from the skill body: present the filled card
(Assumptions lists only what remained assumed), wait for the one approval,
save the card from the [card template](../assets/loop-contract.md), and run
`loopuccino check <card-file> --contract`. Gate semantics — one approval per
contract, re-approval only on substantive contract change — are unchanged.
