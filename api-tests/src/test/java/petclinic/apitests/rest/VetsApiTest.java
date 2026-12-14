package petclinic.apitests.rest;

import static io.restassured.RestAssured.given;
import static io.restassured.module.jsv.JsonSchemaValidator.matchesJsonSchemaInClasspath;
import static org.hamcrest.Matchers.hasItem;
import static org.hamcrest.Matchers.lessThan;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import petclinic.apitests.support.ApiTest;

@Tag("api")
class VetsApiTest extends ApiTest {

    @Test
    void vetsWithSpecialties() {
        given(api).get("/api/vet/vets")
            .then().statusCode(200)
            .time(lessThan(2000L))
            .body(matchesJsonSchemaInClasspath("schemas/vets.json"))
            .body("lastName", hasItem("Carter"))
            .body("specialties.flatten().name", hasItem("radiology"));
    }
}
