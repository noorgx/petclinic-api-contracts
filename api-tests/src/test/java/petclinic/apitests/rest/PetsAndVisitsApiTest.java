package petclinic.apitests.rest;

import static io.restassured.RestAssured.given;
import static io.restassured.module.jsv.JsonSchemaValidator.matchesJsonSchemaInClasspath;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.hasItem;
import static org.hamcrest.Matchers.hasSize;

import java.time.LocalDate;
import java.util.Map;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import petclinic.apitests.support.ApiTest;

@Tag("api")
class PetsAndVisitsApiTest extends ApiTest {

    @Test
    void petTypesAreListed() {
        given(api).get("/api/customer/petTypes")
            .then().statusCode(200).body("name", hasItem("dog")).body("size()", equalTo(6));
    }

    @Test
    void addPetThenVisitsShowUpInGatewayOwnerView() {
        int ownerId = given(api).body(newOwner()).post("/api/customer/owners").then().statusCode(201).extract().path("id");
        int petId = given(api).body(Map.of("name", "Rex", "birthDate", "2020-05-01", "typeId", 2))
            .post("/api/customer/owners/{o}/pets", ownerId)
            .then().statusCode(201).body("name", equalTo("Rex")).body("type.name", equalTo("dog"))
            .extract().path("id");

        given(api).body(Map.of("date", LocalDate.now().toString(), "description", "annual check"))
            .post("/api/visit/owners/{o}/pets/{p}/visits", ownerId, petId)
            .then().statusCode(201).body("petId", equalTo(petId));

        given(api).get("/api/visit/owners/{o}/pets/{p}/visits", ownerId, petId)
            .then().statusCode(200).body("$", hasSize(1));

        // The gateway joins customers-service and visits-service into one view.
        given(api).get("/api/gateway/owners/{o}", ownerId)
            .then().statusCode(200)
            .body(matchesJsonSchemaInClasspath("schemas/owner-details.json"))
            .body("pets[0].name", equalTo("Rex"))
            .body("pets[0].visits", hasSize(1))
            .body("pets[0].visits[0].description", equalTo("annual check"));
    }

    @Test
    void petNameIsRequired() {
        int ownerId = given(api).body(newOwner()).post("/api/customer/owners").then().statusCode(201).extract().path("id");
        given(api).body(Map.of("name", "", "birthDate", "2020-05-01", "typeId", 2))
            .post("/api/customer/owners/{o}/pets", ownerId).then().statusCode(400);
    }

    @Test
    void futureBirthDateIsRejected() {
        int ownerId = given(api).body(newOwner()).post("/api/customer/owners").then().statusCode(201).extract().path("id");
        given(api).body(Map.of("name", "Future", "birthDate", LocalDate.now().plusDays(3).toString(), "typeId", 2))
            .post("/api/customer/owners/{o}/pets", ownerId).then().statusCode(400);
    }

    @Test
    void visitDescriptionOver8192CharsIsRejected() {
        // The only rule on a visit is @Size(max = 8192); an empty description is allowed by design.
        given(api).body(Map.of("date", "2024-01-01", "description", "x".repeat(8193)))
            .post("/api/visit/owners/1/pets/1/visits").then().statusCode(400);
    }

    @Test
    void addingPetToUnknownOwnerIs404() {
        given(api).body(Map.of("name", "Ghost", "birthDate", "2020-05-01", "typeId", 2))
            .post("/api/customer/owners/{o}/pets", 999_999).then().statusCode(404);
    }
}
