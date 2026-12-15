# 3. Consumer-driven contracts with Pact, can-i-deploy as the release gate

Date: 2026-12-14. Status: accepted.

## Context
The api-gateway builds the owner page from customers-service and visits-service. A field rename in a provider passes the
provider's own tests and breaks the gateway in production.

## Decision
- Consumer tests run the gateway's real `CustomersServiceClient` and `VisitsServiceClient` (installed as a plain jar)
  against Pact mock servers. Only fields the gateway reads are in the pact.
- Provider verification runs against the running services; provider states check or create data through the API.
  "a pet without visits" injects an unused pet id, so other tests' data never matters.
- Pact Broker (Postgres) stores pacts and results. Selectors: consumer main branch plus deployed or released; pending pacts on.
- Gate: `can-i-deploy` for the exact version set (gateway, customers, visits). The services ship together from one repo,
  so environment-based checks add nothing yet. `record-deployment` runs on main.
- CI proves the gate on every push: `gate-self-test` builds customers-service with `telephone` renamed to `phone` and must be blocked.

## Consequences
- CI uses an ephemeral broker per job; history lives in the local broker. A hosted broker is a config change (URL and token).
