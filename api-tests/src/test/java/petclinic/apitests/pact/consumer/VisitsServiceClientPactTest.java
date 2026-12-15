package petclinic.apitests.pact.consumer;

import static org.assertj.core.api.Assertions.assertThat;

import au.com.dius.pact.consumer.MockServer;
import au.com.dius.pact.consumer.dsl.PactDslJsonBody;
import au.com.dius.pact.consumer.dsl.PactDslWithProvider;
import au.com.dius.pact.consumer.junit5.PactConsumerTestExt;
import au.com.dius.pact.consumer.junit5.PactTestFor;
import au.com.dius.pact.core.model.V4Pact;
import au.com.dius.pact.core.model.annotations.Pact;
import java.lang.reflect.Method;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.samples.petclinic.api.application.VisitsServiceClient;
import org.springframework.samples.petclinic.api.dto.Visits;
import petclinic.apitests.support.MockHost;

/** The gateway asks visits-service for the visits of all an owner's pets in one call. */
@Tag("pact-consumer")
@ExtendWith(PactConsumerTestExt.class)
@PactTestFor(providerName = "visits-service")
class VisitsServiceClientPactTest {

    @Pact(consumer = "api-gateway")
    V4Pact visitsForPets(PactDslWithProvider builder) {
        PactDslJsonBody body = new PactDslJsonBody();
        body.minArrayLike("items", 1)
            .integerType("id", 1)
            .integerType("petId", 7)
            .date("date", "yyyy-MM-dd")
            .stringType("description", "rabies shot")
            .closeObject()
            .closeArray();
        return builder
            .given("pets 7 and 8 have visits")
            .uponReceiving("a request for the visits of pets 7 and 8")
            .method("GET").path("/pets/visits").query("petId=7,8")
            .willRespondWith()
            .status(200)
            .headers(Map.of("Content-Type", "application/json"))
            .body(body)
            .toPact(V4Pact.class);
    }

    @Pact(consumer = "api-gateway")
    V4Pact noVisits(PactDslWithProvider builder) {
        return builder
            // The provider picks a pet id with no visits and injects it, so other tests' data never matters.
            .given("a pet without visits")
            .uponReceiving("a request for the visits of a pet without visits")
            .method("GET").path("/pets/visits")
            .queryParameterFromProviderState("petId", "${petId}", "4")
            .willRespondWith()
            .status(200)
            .body(new PactDslJsonBody().array("items").closeArray())
            .toPact(V4Pact.class);
    }

    @Test
    @PactTestFor(pactMethod = "visitsForPets")
    void readsVisitsForSeveralPets(MockServer server) throws Exception {
        Visits visits = client(server).getVisitsForPets(List.of(7, 8)).block();
        assertThat(visits).isNotNull();
        assertThat(visits.items()).isNotEmpty();
        assertThat(visits.items().get(0).petId()).isEqualTo(7);
    }

    @Test
    @PactTestFor(pactMethod = "noVisits")
    void emptyListWhenNoVisits(MockServer server) throws Exception {
        Visits visits = client(server).getVisitsForPets(List.of(4)).block();
        assertThat(visits).isNotNull();
        assertThat(visits.items()).isEmpty();
    }

    private static VisitsServiceClient client(MockServer server) throws Exception {
        VisitsServiceClient client = new VisitsServiceClient(MockHost.pointingAt(server.getUrl()));
        // setHostname is package-private upstream ("could be changed for testing purpose").
        Method setHostname = VisitsServiceClient.class.getDeclaredMethod("setHostname", String.class);
        setHostname.setAccessible(true);
        setHostname.invoke(client, server.getUrl() + "/");
        return client;
    }
}
