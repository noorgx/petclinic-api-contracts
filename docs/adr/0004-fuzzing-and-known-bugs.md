# 4. Fuzzing is report-only while known bugs are open

Date: 2026-12-14. Status: accepted.

## Context
Schemathesis finds 8 real defects in the pinned PetClinic (docs/bugs). A gating fuzz job would be red on every run
until upstream fixes them, and a red job that is always red is ignored.

## Decision
- Release gate: Pact verification, can-i-deploy, REST Assured `api` suite, Newman. All must pass.
- `fuzz-and-known-bugs` job: Schemathesis CLI (all checks, seed 20261214), pytest properties, and the `known-bug` JUnit tag.
  `continue-on-error`, reports and a summary on every run.
- Each known-bug test asserts the fixed behavior, so a fix shows up as a test turning green and the tag can be removed.

## Consequences
- A new defect class still shows in the fuzz summary, not as a blocked release. When BUG-001..008 are fixed, the fuzz job becomes gating.
