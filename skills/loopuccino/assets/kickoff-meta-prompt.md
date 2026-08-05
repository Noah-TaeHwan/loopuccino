# Kickoff meta-prompt

Replace every angle-bracket placeholder. Do not invent a value to make the
prompt look complete.

```text
OUTCOME / NON-GOALS
Outcome: <observable result>
Do not: <non-goals>

AUTHORITY / ACTION BOUNDARY
Sources and precedence: <sources, scope, conflict policy>
Proceed: <bounded reversible actions>
Approval required: <irreversible, external, or scope-changing actions>

CURRENT STATE / NEXT ACTION
Mode: <micro | durable | orchestrated> because <reason>
State: <self-contained state or verified handle>
Select next: <policy>
Best-known artifact: <artifact or unknown>

ACCEPTANCE
Structural: <check, claim, limit>
Semantic: <source/rubric/adjudicator, claim, limit>
Operational: <receipt/readback, claim, limit>
Success only when: <task-specific conjunction>

LOOP
1. ACT: take one owned, bounded action.
2. CHECK: apply only the evidence that decides each claim.
3. DECIDE: accept, revise with a changed hypothesis, select another safe action,
   escalate, or stop.

BOUNDS / STOPPING / HANDOFF
Bounds: <attempt/cost/time values or unavailable>
No progress: <observable predicate>
Stop without success when: <budget, block, repeat, unsafe>
Handoff: <minimum resume state>

FRESH-EYES CHALLENGE
<Omit unless a sparse compound trigger applies. If used: one fresh read-only
reviewer, one verdict, one next action, and cooldown for the current phase.>

REPORT NOW
Return Status/result, Evidence, Unverified, and Stop/next with owner. In a
one-shot runtime, return the best current result now rather than a progress-only
message or future promise.
```

For an independent verifier, create a separate prompt containing the artifact,
authority, acceptance contract, and oracle limits—without the maker's rationale
or hidden evaluator signals.
