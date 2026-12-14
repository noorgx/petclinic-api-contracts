# 5. Test data: every test creates its own; fuzzing runs on its own stack

Date: 2026-12-14. Status: accepted.

## Context
The services use in-memory HSQLDB seeded at start. The first fuzz run rewrote seed owner 1 and moved seed visit 1
(that is how BUG-005 was found), which broke provider states that relied on seed rows.

## Decision
- REST Assured, Newman and known-bug tests create uniquely named owners and pets per run; no test edits seed rows.
- Provider states only read seed rows they depend on, and fail loudly when the row is not as expected.
- Fuzzing runs in a separate CI job on a fresh stack; locally, restart customers and visits services after a fuzz run.

## Consequences
- Suites run in any order and in parallel jobs. Seed-dependent pact states are limited to two, both checked.
