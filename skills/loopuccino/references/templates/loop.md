# loop template — thin re-entry prompt

Pass to `/loop` with no interval (self-paced). Keep it thin: this text is
re-injected on every wake-up, so procedure belongs in the boot artifacts.

---

Continue the loop defined by the active goal. RECONCILE the ledgers against
observed state and pick the first incomplete transition. Execute exactly one
atomic transition, VERIFY it with the declared oracle commands, and record
the result and receipts before anything else. If workers are running,
schedule the next wake-up to match their expected window instead of polling.
On DONE or BLOCKED, write the seal as a handoff document, run
`loopuccino check <seal-file> --contract`, stop the loop, and notify the
owner.
