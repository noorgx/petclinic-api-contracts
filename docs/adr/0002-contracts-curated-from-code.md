# 2. OpenAPI contracts: generated from code, then curated

Date: 2026-12-14. Status: accepted.

## Context
springdoc output documents the happy path only: no 400/404 responses, wildcard paths (`/owners/*/pets/{petId}`), no length limits.
Fuzzing against that tests nothing useful. Hand-writing specs drifts from the code.

## Decision
- `contracts/openapi/generated/` holds springdoc output as captured.
- `scripts/curate_openapi.py` applies listed rules: real `{ownerId}` paths, documented 400/404, required response fields,
  `@NotBlank` as a pattern, column sizes from `schema.sql` as `maxLength`, a `VisitRequest` without server-owned fields.
- The curated files are the contract every tool reads: Schemathesis CLI, the pytest properties and the docs.

## Consequences
- Each rule is a promise to clients; where the code breaks it, the fuzzer reports it (BUG-002, 004, 006, 007).
- Code changes show up as a diff in `generated/`; rules are code-reviewed like tests.
