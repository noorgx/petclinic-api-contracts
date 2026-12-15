"""Properties every valid request must satisfy, with inputs generated from the curated contracts.

The CLI run (schemathesis run ...) sweeps all operations and checks for broad failure classes.
These tests state domain rules the CLI cannot know about.
"""
import os
from pathlib import Path

import requests
import schemathesis
from hypothesis import HealthCheck, settings

CONTRACTS = Path(__file__).resolve().parent.parent / "contracts" / "openapi"
CUSTOMERS = os.environ.get("CUSTOMERS_URL", "http://localhost:8081")
VISITS = os.environ.get("VISITS_URL", "http://localhost:8082")
EXAMPLES = int(os.environ.get("FUZZ_EXAMPLES", "60"))

customers = schemathesis.openapi.from_path(CONTRACTS / "customers-service.json")
visits = schemathesis.openapi.from_path(CONTRACTS / "visits-service.json")
# Properties are about valid input only; invalid input is the CLI run's job.
for schema in (customers, visits):
    schema.config.generation.update(modes=[schemathesis.GenerationMode.POSITIVE])
SETTINGS = settings(max_examples=EXAMPLES, deadline=None, suppress_health_check=list(HealthCheck))


@customers.include(method="POST", path="/owners").parametrize()
@SETTINGS
def test_valid_owner_round_trips(case):
    """Any owner the contract allows is created, and reading it back returns exactly what was sent."""
    response = case.call(base_url=CUSTOMERS)
    assert response.status_code == 201, f"{response.status_code} {response.text[:200]}\n{case.as_curl_command()}"
    created = response.json()
    stored = requests.get(f"{CUSTOMERS}/owners/{created['id']}", timeout=10).json()
    for field in ("firstName", "lastName", "address", "city", "telephone"):
        assert stored[field] == case.body[field], field


@visits.include(method="GET", path="/pets/visits").parametrize()
@SETTINGS
def test_batch_visits_only_returns_requested_pets(case):
    """The gateway relies on this: visits for pets [a, b] never include another pet's visits."""
    response = case.call(base_url=VISITS)
    if response.status_code != 200:
        return
    raw = case.query["petId"]
    asked = {int(x) for x in (raw if isinstance(raw, list) else str(raw).split(",")) if str(x).lstrip("-").isdigit()}
    assert {v["petId"] for v in response.json()["items"]} <= asked
