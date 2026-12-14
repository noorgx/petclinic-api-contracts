package petclinic.apitests.pact.consumer;

import static org.assertj.core.api.Assertions.assertThat;

import au.com.dius.pact.consumer.MockServer;
import au.com.dius.pact.consumer.dsl.PactDslJsonBody;
import au.com.dius.pact.consumer.dsl.PactDslWithProvider;
import au.com.dius.pact.consumer.junit5.PactConsumerTestExt;
import au.com.dius.pact.consumer.junit5.PactTestFor;
import au.com.dius.pact.core.model.V4Pact;
import au.com.dius.pact.core.model.annotations.Pact;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.samples.petclinic.api.application.CustomersServiceClient;
import org.springframework.samples.petclinic.api.dto.OwnerDetails;
import petclinic.apitests.support.MockHost;

/** What the gateway needs from customers-service to build the owner page. */
@Tag("pact-consumer")
@ExtendWith(PactConsumerTestExt.class)
@PactTestFor(providerName = "customers-service")
class CustomersServiceClientPactTest {

    @Pact(consumer = "api-gateway")
    V4Pact ownerWithPets(PactDslWithProvider builder) {
        PactDslJsonBody owner = new PactDslJsonBody()
            .integerType("id", 1)
            .stringType("firstName", "George")
            .stringType("lastName", "Franklin")
            .stringType("address", "110 W. Liberty St.")
            .stringType("city", "Madison")
            .stringMatcher("telephone", "\\d{1,12}", "6085551023");
        owner.minArrayLike("pets", 1)
            .integerType("id", 1)
            .stringType("name", "Leo")
            // Sent as yyyy-MM-dd, returned as an ISO timestamp; the gateway passes it through as text.
            .stringType("birthDate", "2010-09-07T00:00:00.000Z")
            .object("type").stringType("name", "cat").closeObject()
            .closeObject()
            .closeArray();
        return builder
            .given("owner 1 exists with at least one pet")
            .uponReceiving("a request for owner 1")
            .method("GET").path("/owners/1")
            .willRespondWith()
            .status(200)
            .headers(java.util.Map.of("Content-Type", "application/json"))
            .body(owner)
            .toPact(V4Pact.class);
    }

    @Test
    @PactTestFor(pactMethod = "ownerWithPets")
    void readsOwnerWithPets(MockServer server) {
        OwnerDetails owner = new CustomersServiceClient(MockHost.pointingAt(server.getUrl())).getOwner(1).block();

        assertThat(owner).isNotNull();
        assertThat(owner.id()).isEqualTo(1);
        assertThat(owner.firstName()).isEqualTo("George");
        assertThat(owner.pets()).hasSize(1);
        assertThat(owner.getPetIds()).containsExactly(1);
        assertThat(owner.pets().get(0).type().name()).isEqualTo("cat");
    }
}
