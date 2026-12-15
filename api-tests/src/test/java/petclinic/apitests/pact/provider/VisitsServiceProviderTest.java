package petclinic.apitests.pact.provider;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.empty;
import static org.hamcrest.Matchers.not;

import au.com.dius.pact.provider.junit5.PactVerificationContext;
import au.com.dius.pact.provider.junit5.PactVerificationInvocationContextProvider;
import au.com.dius.pact.provider.junitsupport.Provider;
import au.com.dius.pact.provider.junitsupport.State;
import au.com.dius.pact.provider.junitsupport.loader.PactBroker;
import au.com.dius.pact.provider.junitsupport.loader.PactBrokerAuth;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.TestTemplate;
import org.junit.jupiter.api.extension.ExtendWith;
import petclinic.apitests.support.Env;

@Tag("pact-provider")
@Provider("visits-service")
@PactBroker(url = "${PACT_BROKER_URL:http://localhost:9292}",
    authentication = @PactBrokerAuth(username = "${PACT_BROKER_USERNAME:pact}", password = "${PACT_BROKER_PASSWORD:pact-local-only}"),
    enablePendingPacts = "true", providerBranch = "${pact.provider.branch:main}")
class VisitsServiceProviderTest extends ProviderVerification {

    @BeforeEach
    void before(PactVerificationContext context) {
        target(context, Env.visits());
    }

    @TestTemplate
    @ExtendWith(PactVerificationInvocationContextProvider.class)
    void verify(PactVerificationContext context) {
        context.verifyInteraction();
    }

    @State("pets 7 and 8 have visits")
    void petsWithVisits() {
        given().baseUri(Env.visits()).queryParam("petId", "7,8").get("/pets/visits")
            .then().statusCode(200).body("items", not(empty()));
    }

    @State("a pet without visits")
    Map<String, Object> petWithoutVisits() {
        // visits-service does not own pets; any id it has no visits for satisfies the state.
        int petId = ThreadLocalRandom.current().nextInt(900_000, 999_999);
        given().baseUri(Env.visits()).queryParam("petId", petId).get("/pets/visits")
            .then().statusCode(200).body("items", empty());
        return Map.of("petId", petId);
    }
}
