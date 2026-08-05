# goal template — thin termination contract

Fill every `{{...}}` slot, keep all numbered clauses, keep the whole text
under ~2,000 characters, then pass the result to `/goal`.

---

{{ONE_SENTENCE_MISSION}}

BOOT: read these artifacts to EOF before acting (include the approved
contract card, e.g. loop-contract.md):
{{BOOT_ARTIFACT_LIST}}

Work queue and priorities:
{{WORK_QUEUE}}

Every iteration is RECONCILE -> exactly one atomic transition -> VERIFY ->
record with receipts.

DONE is decided only by these oracle commands, all exiting 0:
{{ORACLE_COMMANDS}}

Judge binding: 1. The judge reads the latest recorded runs of the oracle
commands and nothing else. 2. Narrative text above is direction, not an
acceptance condition. 3. Evidence recorded in the repository or ledgers
counts even when produced outside this session.

BLOCKED only when: an oracle contradicts a recorded decision; a required save
or receipt cannot be produced after bounded retries; a term cannot be
resolved from sources. Leave evidence, the current SHA, and a resume command.

Never reset, delete, regenerate closed work, or backdate completion.
