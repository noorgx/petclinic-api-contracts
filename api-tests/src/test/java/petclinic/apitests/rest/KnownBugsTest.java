package petclinic.apitests.rest;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.equalTo;
import static org.hamcrest.Matchers.not;

import java.util.Map;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import petclinic.apitests.support.ApiTest;

/**
 * Each test states the correct behavior for a defect in docs/bugs. They fail today, are excluded from the
 * release gate (tag known-bug) and run in their own CI job, so a fix shows up as a test turning green.
 * Every test creates its own data: no seed row is changed.
 */
@Tag("known-bug")
class KnownBugsTest extends ApiTest {

    private static int newOwnerId() {
        return given(api).body(newOwner()).post("/api/customer/owners").then().statusCode(201).extract().path("id");
    }

    private static int newPet(int ownerId) {
        return given(api).body(Map.of("name", "Rex", "birthDate", "2020-05-01", "typeId", 2))
            .post("/api/customer/owners/{o}/pets", ownerId).then().statusCode(201).extract().path("id");
    }

    @Test
    @DisplayName("BUG-001 unknown owner returns 404, not 200 with body null")
    void unknownOwnerIs404() {
        given(api).get("/api/customer/owners/{id}", 424_242).then().statusCode(404);
    }

    @Test
    @DisplayName("BUG-002 owner field longer than the column returns 400, not 500")
    void tooLongFieldIs400() {
        Map<String, Object> owner = new java.util.HashMap<>(newOwner());
        owner.put("firstName", "a".repeat(31));
        given(api).body(owner).post("/api/customer/owners").then().statusCode(400);
    }

    @Test
    @DisplayName("BUG-003 unknown pet type returns 400, not 500")
    void unknownPetTypeIs400() {
        given(api).body(Map.of("name", "Bob", "birthDate", "2020-05-01", "typeId", 0))
            .post("/api/customer/owners/{o}/pets", newOwnerId()).then().statusCode(400);
    }

    @Test
    @DisplayName("BUG-004 pet without name and birth date is rejected")
    void petNeedsNameAndBirthDate() {
        given(api).body(Map.of("typeId", 2)).post("/api/customer/owners/{o}/pets", newOwnerId()).then().statusCode(400);
    }

    @Test
    @DisplayName("BUG-005 a new visit cannot overwrite an existing visit by sending its id")
    void clientCannotChooseVisitId() {
        int owner = newOwnerId();
        int petA = newPet(owner);
        int petB = newPet(owner);
        int visitId = given(api).body(Map.of("date", "2024-01-01", "description", "original"))
            .post("/api/visit/owners/{o}/pets/{p}/visits", owner, petA).then().statusCode(201).extract().path("id");

        given(api).body(Map.of("id", visitId, "date", "2024-02-02", "description", "overwritten"))
            .post("/api/visit/owners/{o}/pets/{p}/visits", owner, petB).then().statusCode(201);

        given(api).get("/api/visit/owners/{o}/pets/{p}/visits", owner, petA)
            .then().statusCode(200).body("find { it.id == " + visitId + " }.description", equalTo("original"));
    }

    @Test
    @DisplayName("BUG-006 a pet cannot be read or changed under another owner's path")
    void petPathMustMatchOwner() {
        int owner = newOwnerId();
        int other = newOwnerId();
        int pet = newPet(owner);
        given(api).get("/api/customer/owners/{o}/pets/{p}", other, pet).then().statusCode(404);
        given(api).body(Map.of("name", "Stolen", "birthDate", "2020-05-01", "typeId", 2))
            .put("/api/customer/owners/{o}/pets/{p}", other, pet).then().statusCode(not(equalTo(204)));
    }

    @Test
    @DisplayName("BUG-007 visit with an empty date is rejected")
    void visitNeedsDate() {
        int owner = newOwnerId();
        given(api).body(Map.of("date", "", "description", "no date"))
            .post("/api/visit/owners/{o}/pets/{p}/visits", owner, newPet(owner)).then().statusCode(400);
    }

    @Test
    @DisplayName("BUG-008 malformed Content-Type returns 4xx, not 500")
    void malformedContentTypeIs4xx() {
        given().baseUri(petclinic.apitests.support.Env.gateway()).header("Content-Type", "multipart/form-data")
            .get("/api/customer/petTypes").then().statusCode(org.hamcrest.Matchers.both(org.hamcrest.Matchers.greaterThanOrEqualTo(400)).and(org.hamcrest.Matchers.lessThan(500)));
    }
}
