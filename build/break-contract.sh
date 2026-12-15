#!/bin/sh
# Release-gate demo only (BREAK_CONTRACT=1): a provider change that looks harmless in its own service,
# renaming the owner's "telephone" JSON field to "phone". customers-service's own tests still pass;
# the api-gateway pact expects "telephone", so verification fails and can-i-deploy blocks the release.
set -eu
f=spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java
sed -i 's/^\(\s*\)public String getTelephone()/\1@com.fasterxml.jackson.annotation.JsonProperty("phone")\n\1public String getTelephone()/' "$f"
grep -q 'JsonProperty("phone")' "$f"
