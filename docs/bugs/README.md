# Bug reports

Found on Spring PetClinic microservices at commit 13ada3c (December 2026). Showcase work: not filed upstream.

| ID | Title | Severity | Service | Found by |
|---|---|---|---|---|
| [BUG-001](BUG-001.md) | Unknown owner returns 200 with body `null` | High | customers-service | Schemathesis ST108 (response violates schema) |
| [BUG-002](BUG-002.md) | Owner or pet text longer than its column returns 500 | Medium | customers-service | fuzz/test_properties.py::test_valid_owner_round_trips |
| [BUG-003](BUG-003.md) | Unknown pet type returns 500 | Medium | customers-service | Schemathesis ST101 |
| [BUG-004](BUG-004.md) | Pet without name and birth date is saved | Medium | customers-service | Schemathesis ST201 after the contract made both required |
| [BUG-005](BUG-005.md) | Creating a visit with an `id` overwrites that existing visit | High | visits-service | found by Schemathesis (the fuzz run moved seed visit 1) |
| [BUG-006](BUG-006.md) | Owner in pet paths is ignored: any pet can be read or changed under any owner | High | customers-service, visits-service | Schemathesis ST201 with ownerId 2147483648 |
| [BUG-007](BUG-007.md) | Visit with an empty date is accepted and stored without a date | Low | visits-service | Schemathesis ST108 |
| [BUG-008](BUG-008.md) | Malformed Content-Type returns 500 on every endpoint | Low | all services | Schemathesis ST102 |
