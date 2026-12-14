# Builds the PetClinic services from the pinned submodule. One build stage, one runtime image per module.
FROM eclipse-temurin:17-jdk AS build
ARG SPRINGDOC_VERSION=3.3.0
ARG BREAK_CONTRACT=0
WORKDIR /src
COPY petclinic/ ./
COPY build/add-springdoc.sh build/break-contract.sh /tmp/
RUN --mount=type=cache,target=/root/.m2,sharing=locked \
    sed -i "s/\r$//" mvnw && SPRINGDOC_VERSION=$SPRINGDOC_VERSION sh /tmp/add-springdoc.sh \
    && if [ "$BREAK_CONTRACT" = "1" ]; then sh /tmp/break-contract.sh; fi \
    && ./mvnw -B -q -DskipTests -Dmaven.gitcommitid.skip=true package \
       -pl spring-petclinic-config-server,spring-petclinic-discovery-server,spring-petclinic-customers-service,spring-petclinic-visits-service,spring-petclinic-vets-service,spring-petclinic-api-gateway -am \
    && for m in config-server discovery-server customers-service visits-service vets-service api-gateway; do \
         cp spring-petclinic-$m/target/spring-petclinic-$m-*.jar /$m.jar; done

FROM eclipse-temurin:17-jre
ARG MODULE
RUN apt-get update && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10001 app
WORKDIR /app
COPY --from=build /${MODULE}.jar app.jar
USER app
ENV SPRING_PROFILES_ACTIVE=docker JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=75"
ENTRYPOINT ["java", "-jar", "app.jar"]
