package petclinic.apitests.support;

import io.restassured.RestAssured;
import io.restassured.builder.RequestSpecBuilder;
import io.restassured.filter.log.LogDetail;
import io.restassured.http.ContentType;
import io.restassured.specification.RequestSpecification;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.BeforeAll;

/** Base for REST Assured suites: every call goes through the gateway, as the browser does. */
public abstract class ApiTest {

    protected static RequestSpecification api;

    @BeforeAll
    static void spec() {
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails(LogDetail.ALL);
        api = new RequestSpecBuilder().setBaseUri(Env.gateway()).setContentType(ContentType.JSON).build();
    }

    /** Unique data per test run, so suites never depend on each other or on seed rows. */
    protected static Map<String, Object> newOwner() {
        String tag = UUID.randomUUID().toString().substring(0, 8);
        return Map.of("firstName", "Ada" + tag, "lastName", "Test" + tag, "address", "1 Test Street",
            "city", "Testville", "telephone", "6085550100");
    }
}
