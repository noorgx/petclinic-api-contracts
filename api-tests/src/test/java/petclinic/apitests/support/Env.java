package petclinic.apitests.support;

/** Where the system under test runs. Defaults fit `docker compose up` on the host. */
public final class Env {
    private Env() {
    }

    public static String get(String name, String fallback) {
        String v = System.getenv(name);
        return v == null || v.isBlank() ? System.getProperty(name, fallback) : v;
    }

    public static String gateway() {
        return get("GATEWAY_URL", "http://localhost:8080");
    }

    public static String customers() {
        return get("CUSTOMERS_URL", "http://localhost:8081");
    }

    public static String visits() {
        return get("VISITS_URL", "http://localhost:8082");
    }

    public static String vets() {
        return get("VETS_URL", "http://localhost:8083");
    }
}
