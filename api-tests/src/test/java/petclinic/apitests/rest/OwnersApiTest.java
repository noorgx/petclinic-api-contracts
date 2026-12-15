package petclinic.apitests.rest;

import static io.restassured.RestAssured.given;
import static io.restassured.module.jsv.JsonSchemaValidator.matchesJsonSchemaInClasspath;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.greaterThan;
import static org.hamcrest.Matchers.hasItem;

import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import petclinic.apitests.support.ApiTest;

@Tag("api")
class OwnersApiTest extends ApiTest {

    @Test
    void createReadUpdateOwner() {
        Map<String, Object> owner = newOwner();
        int id = given(api).body(owner).post("/api/customer/owners")
            .then().statusCode(201)
            .body("firstName", equalTo(owner.get("firstName")))
            .body("id", greaterThan(0))
            .body(matchesJsonSchemaInClasspath("schemas/owner.json"))
            .extract().path("id");

        given(api).get("/api/customer/owners/{id}", id)
            .then().statusCode(200)
            .body("lastName", equalTo(owner.get("lastName")))
            .body(matchesJsonSchemaInClasspath("schemas/owner.json"));

        Map<String, Object> changed = new HashMap<>(owner);
        changed.put("city", "Madison");
        given(api).body(changed).put("/api/customer/owners/{id}", id).then().statusCode(204);
        given(api).get("/api/customer/owners/{id}", id).then().body("city", equalTo("Madison"));

        given(api).get("/api/customer/owners").then().statusCode(200).body("id", hasItem(id));
    }

    @ParameterizedTest(name = "{0} = ''{1}'' is rejected")
    @CsvSource({
        "firstName, ''",
        "lastName, ''",
        "city, ''",
        "telephone, ''",
        "telephone, 555-0100",
        "telephone, 1234567890123",
    })
    void invalidOwnerIsRejected(String field, String value) {
        Map<String, Object> owner = new HashMap<>(newOwner());
        owner.put(field, value);
        given(api).body(owner).post("/api/customer/owners").then().statusCode(400);
    }

    @Test
    void updatingUnknownOwnerIs404() {
        given(api).body(newOwner()).put("/api/customer/owners/{id}", 999_999).then().statusCode(404);
    }

    @Test
    void nonNumericIdIs400() {
        given(api).get("/api/customer/owners/abc").then().statusCode(400);
    }
}
