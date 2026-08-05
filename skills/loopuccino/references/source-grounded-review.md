# Source-grounded review adapter

Use this adapter for an audit, review, comparison, reconciliation, or other
judgment where artifacts must be grounded in authoritative sources.

## Truth and action boundary

The current response must contain the best report available now. Do not end
with a progress notice or promise a later report unless a continuation handle
was created and read back.

A read/report request authorizes findings, not edits, deletion, persistence,
delivery, or changes to source decisions. Label suggestions as proposals.

For an `all`, `every`, or `exhaustive` request, use `PARTIAL` unless all three
receipts exist:

1. a finite input manifest was fully inspected;
2. an explicit reverse ledger accounts for every material artifact element;
3. a predeclared external semantic-completeness oracle passed.

Input coverage alone is never the third receipt. Without all three, do not say
the audit or review is complete in an opening, heading, summary, or status.

The third receipt must be named before the review and must judge semantic scope
independently of the current reviewer's claim generation—for example, human
adjudication against a declared rubric, an evaluator-hidden answer key, or a
separately executed semantic checker with known coverage. The reviewer's own
re-reading, bidirectional scan, cross-product table, reasoning, input count, or
claim that the corpus is small is not this oracle. Never invent an oracle after
seeing the findings or narrow the user's `all`/`every` scope after the fact. If
no qualifying oracle was supplied or observably executed, record the receipt as
`ABSENT`; the review status is `PARTIAL` even when the reviewer believes it was
thorough.

## Execute the smallest bidirectional review

1. **Manifest** — separate authority inputs from artifacts. Record discovered,
   inspected, unvisited, and unknown inputs.
2. **Forward trace** — map each authoritative requirement to conforming artifact
   evidence, an omission, a contradiction, or `UNKNOWN`.
3. **Reverse trace** — inspect the material elements actually present in each
   artifact, including claims, terms, states, roles, permissions, actions,
   fields, references, dependencies, and external effects. Bind each element to
   an exact authority locator. Classify no authority as `UNSUPPORTED`, conflict
   as `CONTRADICTED`, and insufficient evidence as `UNKNOWN`.
4. **Reconcile** — check cross-artifact seams, deleted decisions, and both trace
   directions. Do not substitute a copied source list for artifact inventory.
5. **Decide and report** — return the findings now. If a bound interrupted any
   earlier step, preserve the work and use `PARTIAL` or `BLOCKED`.

Ask both reverse questions: “Is this element authorized to exist?” and “Is its
behavior sufficiently specified?” A useful-looking addition is not authority.

Use counts only when the corresponding manifest or ledger is visible in the
work. Never estimate a reverse denominator.

## Terminal report

Emit exactly these four top-level labels. Keep the nested fields even when the
truthful value is `none`, `unknown`, or `not performed`. Keep the ASCII field
keys stable for validation; localize their values and the findings.

```text
Status/result
- status: COMPLETED | PARTIAL | BLOCKED | STOPPED
- outcome: findings produced so far

Evidence
- input_coverage: seen / total / unvisited / unknown
- forward_trace: omissions and contradictions with exact locators
- reverse_coverage: traced / discovered / unknown, or not fully enumerated
- unsupported_additions: findings, or none found in the traced subset
- manifest_receipt: PASS | FAIL | UNKNOWN, with evidence
- reverse_ledger_receipt: PASS | FAIL | UNKNOWN, with denominator and handle
- semantic_oracle_receipt: PASS | FAIL | UNKNOWN | ABSENT, with predeclared name and result
- completion_allowed: YES only when all three receipts are PASS; otherwise NO
- receipts: exact source/artifact locators and applicable oracle results

Unverified
- semantic_completeness: unverified scope or none
- assumptions_deviations: values or none

Stop/next
- operational_receipt: persistence/delivery/runtime proof, or not performed
- next_falsifier: smallest check most likely to overturn the report, with owner
```

Never write `Unsupported additions: none` unless the reverse ledger is
complete. Otherwise qualify it as `none found in the traced subset`.

## Deterministic terminal gate

If the runtime can execute bundled scripts, treat the report as a candidate and
run `scripts/validate_source_review.py` with the operator-observed semantic
oracle state before sending it. Resolve the script from the installed skill
directory; do not invent a machine path. The validator checks terminal schema,
receipt consistency, and forbidden completion language—not finding accuracy or
semantic completeness.

```text
python3 <installed-skill>/scripts/validate_source_review.py \
  --expected-semantic-oracle <pass|fail|unknown|absent> <candidate-report>
```

On failure, allow at most one bounded repair using the validator's exact errors,
then validate again. Preserve the first-attempt and repair receipts separately.
If validation still fails, do not deliver the candidate as a completed review;
return the best findings as `PARTIAL` and disclose that the terminal gate did
not pass. If the runtime cannot execute the script, disclose
`terminal_validator: NOT_PERFORMED`; never claim that the manual pre-send check
was deterministic enforcement.

## Pre-send gate

Revise before sending if any answer is no:

- Did I return current findings rather than only a plan or progress notice?
- Are both source-to-artifact and artifact-to-source results present?
- Did I fill the completion receipts before choosing the status, then copy their
  Boolean result without a completion synonym elsewhere?
- Are coverage limits, unsupported additions, and unverified scope explicit?
