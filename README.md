# PetClinic API & Contract Suite: API tests, Pact contracts, fuzzing and a CI release gate

Showcase project (not client work). Tests for [Spring PetClinic microservices](https://github.com/spring-petclinic/spring-petclinic-microservices), pinned and built from source.

- **Pact:** 3 consumer-driven interactions, gateway to customers and visits.
- **Release gate:** can-i-deploy blocks a breaking change; CI proves it on every push.
- **API tests:** 16 REST Assured tests, 10 Newman requests with 38 assertions.
- **Fuzzing:** Schemathesis, 1,668 generated cases over 12 operations.
- **Defects:** 8 reproduced and reported (3 high, 3 medium, 2 low).

![Pact Broker: gateway pacts with customers and visits](docs/screenshots/05-pact-broker.png)

## Results

| What | Result |
|---|---|
| System under test | 6 Spring Boot 4.2 services (gateway, customers, visits, vets, config, discovery), commit 13ada3c |
| Pact | **3** interactions, gateway -> customers and visits, consumer tests drive the gateway's real client classes |
| Release gate | can-i-deploy over the version set; CI proves it blocks a breaking change on every push |
| REST Assured | **16** tests through the gateway (CRUD, 6 invalid inputs, JSON schema, gateway join) |
| Newman | 10 requests, **38** assertions, 0 failures, avg 20 ms |
| Schemathesis | 12 of 12 operations, **1,668** generated cases, 45 unique failures (seed 20261214) |
| pytest properties | owner round-trip, batch visits never leak another pet's visits |
| Defects found | **8** reproduced, reported in [docs/bugs](docs/bugs): 3 high, 3 medium, 2 low |

## What testing found

| ID | Defect | Severity |
|---|---|---|
| [BUG-001](docs/bugs/BUG-001.md) | Unknown owner returns 200 with body `null` | High |
| [BUG-005](docs/bugs/BUG-005.md) | Creating a visit with an `id` overwrites that existing visit | High |
| [BUG-006](docs/bugs/BUG-006.md) | Owner in pet paths ignored: any pet readable and writable under any owner (OWASP API1) | High |
| [BUG-002](docs/bugs/BUG-002.md) | Text longer than its column returns 500 (also 27 non-BMP characters = 31 UTF-16 units) | Medium |
| [BUG-003](docs/bugs/BUG-003.md) | Unknown pet type returns 500 | Medium |
| [BUG-004](docs/bugs/BUG-004.md) | Pet without name and birth date is saved | Medium |
| [BUG-007](docs/bugs/BUG-007.md) | Visit with empty date stored without a date | Low |
| [BUG-008](docs/bugs/BUG-008.md) | Malformed Content-Type returns 500 on every endpoint | Low |

Each has a curl reproduction, cause, fix and a `known-bug` test that asserts the fixed behavior.

## How it works

The release gate:

1. Consumer tests run `CustomersServiceClient` and `VisitsServiceClient` from the gateway jar against Pact mock servers.
2. Pacts go to the Pact Broker, versioned by commit SHA.
3. Provider verification replays them against the running services. Provider states check or create data through the API.
4. `can-i-deploy` decides. Then REST Assured and Newman run, and main records the deployment.

Breaking change demo: `BREAK_CONTRACT=1` renames the owner's `telephone` field to `phone`.
customers-service's own tests still pass. Pact: `Actual map is missing the following keys: telephone`. can-i-deploy exits 1.

Contracts:
- `contracts/openapi/generated/`: springdoc output, captured from the running services.
- `scripts/curate_openapi.py`: listed rules on top: real `{ownerId}` paths, 400/404 responses, required fields,
  `@NotBlank` and column sizes from `schema.sql`, a visit request without server-owned fields.
- `contracts/openapi/*.json`: the curated contract every tool reads.

CI:

| Job | Blocks release | What |
|---|---|---|
| consumer-contracts | yes | Pact consumer tests, pacts as artifact |
| release-gate | yes | build, verify providers, can-i-deploy, REST Assured, Newman, record-deployment |
| gate-self-test | yes | breaking build must be blocked |
| fuzz-and-known-bugs | no, report | Schemathesis, pytest properties, known-bug suite, own stack ([ADR 4](docs/adr/0004-fuzzing-and-known-bugs.md)) |

Stack: Java 21, Maven, JUnit 6, REST Assured 7, Pact JVM 4.7.7, Pact Broker 2.124, Schemathesis 4.36, pytest, uv, Postman / Newman 6, Docker Compose, GitHub Actions. System under test: Spring Boot 4.2, Spring Cloud 2026.0, HSQLDB.

## Screenshots

Local run of the pinned stack. The upstream chat widget is hidden: its AI service is not part of this stack.

<!-- gallery:screenshots:start -->
7 screenshots from local runs (showcase, not client data).

<table>
<tr><td width="50%" valign="top"><a href="docs/screenshots/01-owners.png"><img src="docs/screenshots/01-owners.png" alt="System under test: owners list through the gateway"></a><br><sub>System under test: owners list through the gateway</sub></td><td width="50%" valign="top"><a href="docs/screenshots/02-owner-detail.png"><img src="docs/screenshots/02-owner-detail.png" alt="Gateway join: owner from customers-service + visits from visits-service"></a><br><sub>Gateway join: owner from customers-service + visits from visits-service</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/03-vets.png"><img src="docs/screenshots/03-vets.png" alt="Vets from vets-service"></a><br><sub>Vets from vets-service</sub></td><td width="50%" valign="top"><a href="docs/screenshots/04-eureka.png"><img src="docs/screenshots/04-eureka.png" alt="Eureka: 4 services registered"></a><br><sub>Eureka: 4 services registered</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/05-pact-broker.png"><img src="docs/screenshots/05-pact-broker.png" alt="Pact Broker: gateway pacts with customers and visits"></a><br><sub>Pact Broker: gateway pacts with customers and visits</sub></td><td width="50%" valign="top"><a href="docs/screenshots/06-can-i-deploy-matrix.png"><img src="docs/screenshots/06-can-i-deploy-matrix.png" alt="can-i-deploy matrix: real provider verified (green), deliberately broken build rejected (red)"></a><br><sub>can-i-deploy matrix: real provider verified (green), deliberately broken build rejected (red)</sub></td></tr>
<tr><td width="50%" valign="top"><a href="docs/screenshots/07-pact-visits.png"><img src="docs/screenshots/07-pact-visits.png" alt="Pact gateway -> visits-service, 2 interactions with provider states"></a><br><sub>Pact gateway -> visits-service, 2 interactions with provider states</sub></td></tr>
</table>
<!-- gallery:screenshots:end -->

## Architecture

<!-- gallery:architecture:start -->
Nine draw.io diagrams; source in `docs/diagrams/architecture.drawio`. Click for full size.

<table>
<tr><td width="33%" valign="top"><a href="docs/diagrams/1-context.png"><img src="docs/diagrams/1-context.png" alt="1. System context"></a><br><sub>1. System context</sub></td><td width="33%" valign="top"><a href="docs/diagrams/2-containers.png"><img src="docs/diagrams/2-containers.png" alt="2. Containers"></a><br><sub>2. Containers</sub></td><td width="33%" valign="top"><a href="docs/diagrams/3-deployment.png"><img src="docs/diagrams/3-deployment.png" alt="3. CI deployment"></a><br><sub>3. CI deployment</sub></td></tr>
<tr><td width="33%" valign="top"><a href="docs/diagrams/4-data-flow.png"><img src="docs/diagrams/4-data-flow.png" alt="4. Data flow"></a><br><sub>4. Data flow</sub></td><td width="33%" valign="top"><a href="docs/diagrams/5-sequence.png"><img src="docs/diagrams/5-sequence.png" alt="5. Sequence"></a><br><sub>5. Sequence</sub></td><td width="33%" valign="top"><a href="docs/diagrams/6-use-cases.png"><img src="docs/diagrams/6-use-cases.png" alt="6. Use cases"></a><br><sub>6. Use cases</sub></td></tr>
<tr><td width="33%" valign="top"><a href="docs/diagrams/7-modules.png"><img src="docs/diagrams/7-modules.png" alt="7. Modules"></a><br><sub>7. Modules</sub></td><td width="33%" valign="top"><a href="docs/diagrams/8-data-model.png"><img src="docs/diagrams/8-data-model.png" alt="8. ERD"></a><br><sub>8. ERD</sub></td><td width="33%" valign="top"><a href="docs/diagrams/9-state-machines.png"><img src="docs/diagrams/9-state-machines.png" alt="9. State machines"></a><br><sub>9. State machines</sub></td></tr>
</table>
<!-- gallery:architecture:end -->

## Run it

```
git clone --recurse-submodules <repo>
docker compose --profile broker up -d --build --wait          # PetClinic + Pact Broker (http://localhost:9292)
mvn -f petclinic/pom.xml -pl spring-petclinic-api-gateway -am install -DskipTests -Dspring-boot.repackage.skip=true -Dmaven.gitcommitid.skip=true
mvn -f api-tests/pom.xml test                                   # REST Assured + Pact consumer
scripts/ci/pact.sh publish local-1 main
mvn -f api-tests/pom.xml test -Dgroups=pact-provider -Dpact.verifier.publishResults=true -Dpact.provider.version=local-1
scripts/ci/pact.sh can-i-deploy local-1
docker run --rm --network petclinic_default -v "$PWD/postman:/etc/newman" postman/newman:6.1.3-alpine run petclinic.postman_collection.json -e compose.postman_environment.json
(cd fuzz && uv run pytest)                                      # properties
mvn -f api-tests/pom.xml test -Dgroups=known-bug -DexcludedGroups=none   # 8 fail until fixed upstream
```

Fuzzing writes data: restart customers-service and visits-service afterwards ([ADR 5](docs/adr/0005-test-data-isolation.md)).

## Cloud version

No cloud target. Free: everything runs in Docker on a laptop or a GitHub-hosted runner (4 jobs, about 15 runner-minutes per push). A hosted broker (PactFlow) is a URL and token change.

## Decisions

<!-- gallery:decisions:start -->
- [1. System under test: PetClinic microservices, pinned and unchanged](docs/adr/0001-system-under-test.md)
- [2. OpenAPI contracts: generated from code, then curated](docs/adr/0002-contracts-curated-from-code.md)
- [3. Consumer-driven contracts with Pact, can-i-deploy as the release gate](docs/adr/0003-pact-and-release-gate.md)
- [4. Fuzzing is report-only while known bugs are open](docs/adr/0004-fuzzing-and-known-bugs.md)
- [5. Test data: every test creates its own; fuzzing runs on its own stack](docs/adr/0005-test-data-isolation.md)
<!-- gallery:decisions:end -->

## Limits

- Known gap: "birth date not in the future" has no JSON Schema form, so the fuzzer reports a false ST202 for it.
- The fuzz job is report-only; it writes data, so services need a restart afterwards.
- The 8 `known-bug` tests fail until fixed upstream.
