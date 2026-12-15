"""Turn springdoc output (contracts/openapi/generated) into the curated contracts the tests run against.

springdoc documents only the happy path. The curated contract states what clients are promised:
  - /owners/*/pets/... becomes /owners/{ownerId}/pets/... (a wildcard is not a valid OpenAPI path)
  - 400 for bad input and 404 for unknown ids are documented responses
  - response fields the services always return are required
  - application/json instead of */*
Every rule is listed here, so a change in upstream code shows up as a diff of the generated files.
"""
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "contracts" / "openapi"
OWNER_ID = {"name": "ownerId", "in": "path", "required": True, "schema": {"type": "integer", "format": "int32", "minimum": 1}}
PROBLEM = {"description": "Error", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Problem"}}}}
PROBLEM_SCHEMA = {"type": "object", "description": "Spring Boot error body or RFC 9457 problem detail",
                  "properties": {"status": {"type": "integer"}, "error": {"type": "string"}, "title": {"type": "string"},
                                 "detail": {"type": "string"}, "path": {"type": "string"}, "instance": {"type": "string"}}}

# Responses the API promises beyond the happy path: (method, path) -> extra status codes.
ERRORS = {
    ("get", "/owners/{ownerId}"): ["400", "404"],
    ("put", "/owners/{ownerId}"): ["400", "404"],
    ("post", "/owners"): ["400"],
    ("post", "/owners/{ownerId}/pets"): ["400", "404"],
    ("get", "/owners/{ownerId}/pets/{petId}"): ["400", "404"],
    ("put", "/owners/{ownerId}/pets/{petId}"): ["400", "404"],
    ("get", "/owners/{ownerId}/pets/{petId}/visits"): ["400"],
    ("post", "/owners/{ownerId}/pets/{petId}/visits"): ["400"],
    ("get", "/pets/visits"): ["400"],
}
# Fields always present in responses.
REQUIRED = {
    "Owner": ["id", "firstName", "lastName", "address", "city", "telephone", "pets"],
    "Pet": ["id", "name", "birthDate", "type"],
    "PetType": ["id", "name"],
    "PetDetails": ["id", "name", "owner", "birthDate", "type"],
    "Visit": ["id", "date", "petId"],
    "Visits": ["items"],
    "Vet": ["id", "firstName", "lastName", "specialties"],
    "Specialty": ["id", "name"],
}
# Request rules the code enforces that springdoc does not express.
# @NotBlank (whitespace-only is rejected) plus the column sizes in db/hsqldb/schema.sql, which the
# code does not validate (BUG-002): longer values are outside the contract and must get a 400.
def text(max_len: int) -> dict:
    return {"pattern": "\\S", "maxLength": max_len}


REQUEST_RULES = {
    ("OwnerRequest", "firstName"): text(30),
    ("OwnerRequest", "lastName"): text(30),
    ("OwnerRequest", "address"): text(255),
    ("OwnerRequest", "city"): text(80),
    ("OwnerRequest", "telephone"): {"pattern": "^[0-9]{1,12}$"},
    ("PetRequest", "birthDate"): {"format": "date", "description": "yyyy-MM-dd, not in the future"},
    ("PetRequest", "name"): {"minLength": 1, "maxLength": 30},
    ("Visit", "date"): {"format": "date"},
}


def curate(doc: dict, title: str) -> dict:
    out = copy.deepcopy(doc)
    out["info"] = {"title": title, "version": "1.0.0",
                   "description": "Curated from springdoc output by scripts/curate_openapi.py"}
    out["servers"] = [{"url": "/"}]
    paths = {}
    for path, ops in out["paths"].items():
        if "/owners/*/" in path:
            path = path.replace("/owners/*/", "/owners/{ownerId}/")
            for op in ops.values():
                op["parameters"] = [OWNER_ID, *op.get("parameters", [])]
        for method, op in ops.items():
            for code, resp in op.get("responses", {}).items():
                if "content" in resp and "*/*" in resp["content"]:
                    resp["content"] = {"application/json": resp["content"].pop("*/*")}
            for code in ERRORS.get((method, path), []):
                op["responses"].setdefault(code, PROBLEM)
        paths[path] = ops
    out["paths"] = paths
    schemas = out.setdefault("components", {}).setdefault("schemas", {})
    for name, fields in REQUIRED.items():
        if name in schemas:
            schemas[name]["required"] = sorted(set(schemas[name].get("required", [])) | set(fields))
    for (name, field), rule in REQUEST_RULES.items():
        if name in schemas and field in schemas[name].get("properties", {}):
            schemas[name]["properties"][field].update(rule)
    # What a client must send to create or update a pet (the UI always sends all three).
    if "PetRequest" in schemas:
        schemas["PetRequest"]["required"] = ["birthDate", "name", "typeId"]
        schemas["PetRequest"]["properties"]["typeId"]["minimum"] = 1
    if "Visit" in schemas:
        # id and petId are set by the server; date is required.
        schemas["VisitRequest"] = {"type": "object", "required": ["date"], "additionalProperties": False,
                                   "properties": {"date": {"type": "string", "format": "date"},
                                                  "description": {"type": "string", "maxLength": 8192}}}
        for path, ops in out["paths"].items():
            post = ops.get("post")
            if post and path.endswith("/visits"):
                post["requestBody"]["content"]["application/json"]["schema"] = {"$ref": "#/components/schemas/VisitRequest"}
    schemas["Problem"] = PROBLEM_SCHEMA
    return out


def main() -> int:
    for svc, title in [("customers", "customers-service"), ("visits", "visits-service"), ("vets", "vets-service")]:
        src = ROOT / "generated" / f"{svc}-service.json"
        dst = ROOT / f"{svc}-service.json"
        dst.write_text(json.dumps(curate(json.loads(src.read_text(encoding="utf-8")), title), indent=2) + "\n", encoding="utf-8")
        print(f"{dst.relative_to(ROOT.parent.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
