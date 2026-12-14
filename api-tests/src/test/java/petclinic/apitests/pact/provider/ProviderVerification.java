package petclinic.apitests.pact.provider;

import au.com.dius.pact.provider.junit5.HttpTestTarget;
import au.com.dius.pact.provider.junit5.PactVerificationContext;
import au.com.dius.pact.provider.junitsupport.loader.PactBrokerConsumerVersionSelectors;
import au.com.dius.pact.provider.junitsupport.loader.SelectorBuilder;
import java.net.URI;

/**
 * Shared setup: verify the pacts from the broker against a running provider.
 * Selectors: the main branch of each consumer, plus whatever is deployed or released.
 * Results are published only when pact.verifier.publishResults=true (CI).
 */
abstract class ProviderVerification {

    protected static void target(PactVerificationContext context, String baseUrl) {
        URI uri = URI.create(baseUrl);
        context.setTarget(new HttpTestTarget(uri.getHost(), uri.getPort()));
    }

    @PactBrokerConsumerVersionSelectors
    public static SelectorBuilder consumerVersionSelectors() {
        String branch = System.getProperty("pact.consumer.branch", System.getenv().getOrDefault("PACT_CONSUMER_BRANCH", ""));
        SelectorBuilder selectors = new SelectorBuilder().mainBranch().deployedOrReleased();
        return branch.isBlank() ? selectors : selectors.branch(branch);
    }
}
