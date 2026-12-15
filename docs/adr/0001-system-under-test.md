# 1. System under test: PetClinic microservices, pinned and unchanged

Date: 2026-12-14. Status: accepted.

## Context
A QA showcase needs a real multi-service REST system with known code, not a toy API.

## Decision
- spring-petclinic-microservices as a git submodule pinned to commit 13ada3c (Spring Boot 4.2.0).
- Built from source in `build/Dockerfile`; images are not pulled from Docker Hub, so the tested code is the pinned code.
- One build-time addition: the springdoc dependency (`build/add-springdoc.sh`) to serve `/v3/api-docs`. No application code changes.
- genai-service, admin server and the monitoring stack are left out: no test depends on them.

## Consequences
- Upgrading means moving the submodule and rerunning `scripts/curate_openapi.py`; the generated-spec diff shows API changes.
- The upstream `git-commit-id` plugin cannot read a submodule's `.git` inside Docker, so it is skipped in the build.
