package com.tradesense.system;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.net.CookieManager;
import java.net.CookiePolicy;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;

/** Measures localhost server response times (ms) for Chapter 12 Table 12.1. */
public class PerformanceBenchmarkTest {

    private static final String BASE = System.getProperty("tradesense.url", "http://localhost:8080/tradesense");
    private static final Pattern CSRF_RE = Pattern.compile("name=\"csrf\"\\s+value=\"([^\"]+)\"");

    @Test
    @DisplayName("Benchmark server response times on localhost")
    void benchmark() throws Exception {
        CookieManager cm = new CookieManager(null, CookiePolicy.ACCEPT_ALL);
        HttpClient client = HttpClient.newBuilder()
                .cookieHandler(cm)
                .followRedirects(HttpClient.Redirect.NEVER)
                .build();

        // Login as demo
        String loginHtml = client.send(HttpRequest.newBuilder(URI.create(BASE + "/login")).GET().build(),
                HttpResponse.BodyHandlers.ofString()).body();
        Matcher m = CSRF_RE.matcher(loginHtml);
        String csrf = m.find() ? m.group(1) : "";
        String loginBody = "csrf=" + URLEncoder.encode(csrf, StandardCharsets.UTF_8)
                + "&username=demo&password=demo123";
        var loginResp = client.send(HttpRequest.newBuilder(URI.create(BASE + "/login"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(loginBody)).build(),
                HttpResponse.BodyHandlers.ofString());
        assertEquals(302, loginResp.statusCode());

        // Fetch fresh CSRF for POST benchmarks
        String tradeHtml = client.send(HttpRequest.newBuilder(URI.create(BASE + "/trade")).GET().build(),
                HttpResponse.BodyHandlers.ofString()).body();
        Matcher m2 = CSRF_RE.matcher(tradeHtml);
        String postCsrf = m2.find() ? m2.group(1) : csrf;

        System.out.println("BENCHMARK_START");
        timeGet(client, "Dashboard (GET /dashboard)", "/dashboard", 100);
        timeGet(client, "Market Screener (GET /market)", "/market", 100);
        timeGet(client, "Stock Terminal + 9-Indicator TA (GET /stock/TCS)", "/stock/TCS", 100);
        timeGet(client, "Portfolio Analytics (GET /portfolio)", "/portfolio", 100);
        timeGet(client, "Quotes JSON API (GET /api/quotes)", "/api/quotes", 100);
        timePostOrder(client, "Place Limit Order (POST /orders)", postCsrf, 30);
        System.out.println("BENCHMARK_END");
    }

    private void timeGet(HttpClient client, String label, String path, int n) throws Exception {
        HttpRequest req = HttpRequest.newBuilder(URI.create(BASE + path)).GET().build();
        for (int i = 0; i < 10; i++) client.send(req, HttpResponse.BodyHandlers.discarding());
        double[] ms = new double[n];
        for (int i = 0; i < n; i++) {
            long t0 = System.nanoTime();
            var r = client.send(req, HttpResponse.BodyHandlers.discarding());
            ms[i] = (System.nanoTime() - t0) / 1e6;
            assertEquals(200, r.statusCode());
        }
        report(label, n, ms);
    }

    private void timePostOrder(HttpClient client, String label, String csrf, int n) throws Exception {
        String body = "csrf=" + URLEncoder.encode(csrf, StandardCharsets.UTF_8)
                + "&symbol=IDEA&side=BUY&type=LIMIT&qty=1&limitPrice=1.00&tif=DAY";
        for (int i = 0; i < 5; i++) {
            client.send(HttpRequest.newBuilder(URI.create(BASE + "/orders"))
                    .header("Content-Type", "application/x-www-form-urlencoded")
                    .POST(HttpRequest.BodyPublishers.ofString(body)).build(),
                    HttpResponse.BodyHandlers.discarding());
        }
        double[] ms = new double[n];
        for (int i = 0; i < n; i++) {
            long t0 = System.nanoTime();
            var r = client.send(HttpRequest.newBuilder(URI.create(BASE + "/orders"))
                    .header("Content-Type", "application/x-www-form-urlencoded")
                    .POST(HttpRequest.BodyPublishers.ofString(body)).build(),
                    HttpResponse.BodyHandlers.discarding());
            ms[i] = (System.nanoTime() - t0) / 1e6;
            assertEquals(302, r.statusCode());
        }
        report(label, n, ms);
    }

    private void report(String label, int n, double[] ms) {
        Arrays.sort(ms);
        double sum = 0;
        for (double v : ms) sum += v;
        double mean = sum / n;
        double median = ms[n / 2];
        double p95 = ms[(int) Math.floor(n * 0.95) - 1];
        double max = ms[n - 1];
        System.out.printf("BENCH|%s|%d|%.1f|%.1f|%.1f|%.1f%n", label, n, mean, median, p95, max);
    }
}
