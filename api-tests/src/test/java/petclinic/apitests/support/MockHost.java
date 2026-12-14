package petclinic.apitests.support;

import java.net.URI;
import org.springframework.web.reactive.function.client.ClientRequest;
import org.springframework.web.reactive.function.client.ExchangeFilterFunction;
import org.springframework.web.reactive.function.client.WebClient;

/**
 * The gateway clients call logical hosts (http://customers-service/...) resolved by the load balancer.
 * In consumer tests the same client code runs, with the host rewritten to the Pact mock server.
 */
public final class MockHost {
    private MockHost() {
    }

    public static WebClient.Builder pointingAt(String mockServerUrl) {
        URI target = URI.create(mockServerUrl);
        ExchangeFilterFunction rewrite = (request, next) -> {
            URI original = request.url();
            URI rewritten = URI.create(target.getScheme() + "://" + target.getAuthority()
                + original.getRawPath() + (original.getRawQuery() == null ? "" : "?" + original.getRawQuery()));
            return next.exchange(ClientRequest.from(request).url(rewritten).build());
        };
        return WebClient.builder().filter(rewrite);
    }
}
