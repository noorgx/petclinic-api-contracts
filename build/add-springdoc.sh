#!/bin/sh
# The only change to the system under test: springdoc serves /v3/api-docs from the code, so the
# OpenAPI contracts in contracts/openapi start from what the services really expose.
set -eu
for svc in customers visits vets; do
  pom="spring-petclinic-$svc-service/pom.xml"
  awk -v dep="        <dependency>\n            <groupId>org.springdoc</groupId>\n            <artifactId>springdoc-openapi-starter-webmvc-api</artifactId>\n            <version>${SPRINGDOC_VERSION}</version>\n        </dependency>" '
    { print }
    /<artifactId>spring-boot-starter-webmvc<\/artifactId>/ { want = 1 }
    want && /<\/dependency>/ { print dep; want = 0 }
  ' "$pom" > "$pom.new" && mv "$pom.new" "$pom"
  grep -q springdoc-openapi "$pom"
done
