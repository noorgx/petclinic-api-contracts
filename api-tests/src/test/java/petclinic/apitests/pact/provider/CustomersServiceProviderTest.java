package petclinic.apitests.pact.provider;

import static io.restassured.RestAssured.given;

import au.com.dius.pact.provider.junit5.PactVerificationContext;
import au.com.dius.pact.provider.junit5.PactVerificationInvocationContextProvider;
import au.com.dius.pact.provider.junitsupport.Provider;
import au.com.dius.pact.provider.junitsupport.State;
import au.com.dius.pact.provider.junitsupport.loader.PactBroker;
import au.com.dius.pact.provider.junitsupport.loader.PactBrokerAuth;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.TestTemplate;
import org.junit.jupiter.api.extension.ExtendWith;
import petclinic.apitests.support.Env;

@Tag("pact-provider")
@Provider("customers-service")
@PactBroker(url = "${PACT_BROKER_URL:http://localhost:9292}",
    authentication = @PactBrokerAuth(username = "${PACT_BROKER_USERNAME:pact}", password = "${PACT_BROKER_PASSWORD:pact-local-only}"),
    enablePendingPacts = "true", providerBranch = "${pact.provider.branch:main}")
class CustomersServiceProviderTest extends ProviderVerification {

    @BeforeEach
    void before(PactVerificationContext context) {
        target(context, Env.customers());
    }

    @TestTemplate
    @ExtendWith(PactVerificationInvocationContextProvider.class)
    void verify(PactVerificationContext context) {
        context.verifyInteraction();
    }

    @State("owner 1 exists with at least one pet")
    void ownerOneWithPet() {
        // Seed data (George Franklin, cat Leo). Checked, not assumed: a failing state fails loudly.
        given().baseUri(Env.customers()).get("/owners/1").then().statusCode(200);
    }
}
