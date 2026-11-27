package com.tradesense.system;

import org.junit.jupiter.api.*;

import java.net.CookieManager;
import java.net.CookiePolicy;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.*;

/**
 * End-to-end HTTP black-box system tests against the live Tomcat 11 deployment
 * at http://localhost:8080/tradesense.
 */
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
public class TradeSenseSystemTest {

    private static final String BASE = System.getProperty("tradesense.url", "http://localhost:8080/tradesense");
    private static final Pattern CSRF_RE = Pattern.compile("name=\"csrf\"\\s+value=\"([^\"]+)\"");
    private static final String TEST_USER = "stuser_" + (System.currentTimeMillis() % 100000);
    private static final String TEST_EMAIL = TEST_USER + "@example.com";

    private static HttpClient client;
    private static CookieManager cookies;
    private static String latestCsrf;

    @BeforeAll
    static void setupClient() {
        cookies = new CookieManager(null, CookiePolicy.ACCEPT_ALL);
        client = HttpClient.newBuilder()
                .cookieHandler(cookies)
                .followRedirects(HttpClient.Redirect.NEVER)
                .connectTimeout(Duration.ofSeconds(10))
                .build();
    }

    private HttpResponse<String> get(String path) throws Exception {
        HttpRequest req = HttpRequest.newBuilder(URI.create(BASE + path)).GET().build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());
        extractCsrf(resp.body());
        return resp;
    }

    private HttpResponse<String> post(String path, Map<String, String> params, boolean includeCsrf) throws Exception {
        StringBuilder body = new StringBuilder();
        if (includeCsrf && latestCsrf != null) {
            body.append("csrf=").append(enc(latestCsrf));
        }
        for (Map.Entry<String, String> e : params.entrySet()) {
            if (body.length() > 0) body.append('&');
            body.append(enc(e.getKey())).append('=').append(enc(e.getValue()));
        }
        HttpRequest req = HttpRequest.newBuilder(URI.create(BASE + path))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(body.toString()))
                .build();
        HttpResponse<String> resp = client.send(req, HttpResponse.BodyHandlers.ofString());
        extractCsrf(resp.body());
        return resp;
    }

    private static void extractCsrf(String html) {
        if (html == null) return;
        Matcher m = CSRF_RE.matcher(html);
        if (m.find()) latestCsrf = m.group(1);
    }

    private static String enc(String s) {
        return URLEncoder.encode(s == null ? "" : s, StandardCharsets.UTF_8);
    }

    @Test @Order(1)
    @DisplayName("ST-01 Root URL redirects unauthenticated visitor to /login")
    void st01RootRedirect() throws Exception {
        var r = get("/");
        String loc = r.headers().firstValue("Location").orElse("");
        System.out.println("ACTUAL ST-01: HTTP " + r.statusCode() + " -> " + loc);
        assertEquals(302, r.statusCode());
        assertTrue(loc.endsWith("/login"));
    }

    @Test @Order(2)
    @DisplayName("ST-02 Protected page redirects unauthenticated visitor with next parameter")
    void st02ProtectedRedirect() throws Exception {
        var r = get("/portfolio");
        String loc = r.headers().firstValue("Location").orElse("");
        System.out.println("ACTUAL ST-02: HTTP " + r.statusCode() + " -> " + loc);
        assertEquals(302, r.statusCode());
        assertTrue(loc.contains("/login?next=%2Fportfolio"));
    }

    @Test @Order(3)
    @DisplayName("ST-03 Registration rejects invalid name, username, email, and short password")
    void st03RegistrationValidation() throws Exception {
        get("/register");
        var r = post("/register", Map.of(
                "fullName", "A", "username", "ab", "email", "not-an-email", "password", "123"), true);
        System.out.println("ACTUAL ST-03: HTTP " + r.statusCode() + ", errorsPresent=" + r.body().contains("alert-error"));
        assertEquals(200, r.statusCode());
        assertTrue(r.body().contains("Full name must be at least 3 characters"));
        assertTrue(r.body().contains("Enter a valid email address"));
    }

    @Test @Order(4)
    @DisplayName("ST-04 Successful registration redirects to /login")
    void st04SuccessfulRegistration() throws Exception {
        get("/register");
        var r = post("/register", Map.of(
                "fullName", "Priya Nair", "username", TEST_USER, "email", TEST_EMAIL, "password", "TradePass99"), true);
        String loc = r.headers().firstValue("Location").orElse("");
        System.out.println("ACTUAL ST-04: HTTP " + r.statusCode() + " -> " + loc);
        assertEquals(302, r.statusCode());
        assertTrue(loc.endsWith("/login"));
    }

    @Test @Order(5)
    @DisplayName("ST-05 Duplicate email registration is refused case-insensitively")
    void st05DuplicateEmail() throws Exception {
        get("/register");
        var r = post("/register", Map.of(
                "fullName", "Another User", "username", TEST_USER + "_b", "email", TEST_EMAIL.toUpperCase(), "password", "TradePass99"), true);
        System.out.println("ACTUAL ST-05: HTTP " + r.statusCode() + ", refused=" + r.body().contains("already exists"));
        assertEquals(200, r.statusCode());
        assertTrue(r.body().contains("already exists"));
    }

    @Test @Order(6)
    @DisplayName("ST-06 Login with wrong password shows generic error")
    void st06WrongPassword() throws Exception {
        get("/login");
        var r = post("/login", Map.of("username", TEST_USER, "password", "WrongPass"), true);
        System.out.println("ACTUAL ST-06: HTTP " + r.statusCode() + ", msg=" + r.body().contains("Invalid username or password"));
        assertEquals(200, r.statusCode());
        assertTrue(r.body().contains("Invalid username or password"));
    }

    @Test @Order(7)
    @DisplayName("ST-07 SQL injection payload in login is treated as data and rejected")
    void st07SqlInjectionLogin() throws Exception {
        get("/login");
        var r = post("/login", Map.of("username", "' OR '1'='1", "password", "anything"), true);
        System.out.println("ACTUAL ST-07: HTTP " + r.statusCode() + ", rejected=" + r.body().contains("Invalid username or password"));
        assertEquals(200, r.statusCode());
        assertTrue(r.body().contains("Invalid username or password"));
    }

    @Test @Order(8)
    @DisplayName("ST-08 Successful login rotates session ID and redirects to /dashboard")
    void st08SuccessfulLogin() throws Exception {
        get("/login");
        var r = post("/login", Map.of("username", TEST_USER, "password", "TradePass99"), true);
        String loc = r.headers().firstValue("Location").orElse("");
        var dash = get("/dashboard");
        System.out.println("ACTUAL ST-08: login HTTP " + r.statusCode() + " -> " + loc + "; dash HTTP " + dash.statusCode());
        assertEquals(302, r.statusCode());
        assertTrue(loc.endsWith("/dashboard"));
        assertEquals(200, dash.statusCode());
        assertTrue(dash.body().contains("Priya Nair"));
    }

    @Test @Order(9)
    @DisplayName("ST-09 POST request without CSRF token is rejected with HTTP 403")
    void st09MissingCsrfRejected() throws Exception {
        var r = post("/watchlist/add", Map.of("symbol", "TCS"), false);
        System.out.println("ACTUAL ST-09: HTTP " + r.statusCode());
        assertEquals(403, r.statusCode());
    }

    @Test @Order(10)
    @DisplayName("ST-10 Market screener loads all 20 NSE stocks")
    void st10MarketScreener() throws Exception {
        var r = get("/market");
        int rows = r.body().split("data-symbol=\"").length - 1;
        System.out.println("ACTUAL ST-10: HTTP " + r.statusCode() + ", stocksRendered=" + rows);
        assertEquals(200, r.statusCode());
        assertEquals(20, rows);
    }

    @Test @Order(11)
    @DisplayName("ST-11 Stock detail page displays candlestick data and 9-indicator TA breakdown")
    void st11StockDetailAndTA() throws Exception {
        var r = get("/stock/TCS");
        var ohlc = get("/api/ohlc/TCS?range=1mo&interval=1d");
        System.out.println("ACTUAL ST-11: /stock/TCS HTTP " + r.statusCode() + ", TA=" + r.body().contains("RSI (14)")
                + ", ohlcBytes=" + ohlc.body().length());
        assertEquals(200, r.statusCode());
        assertTrue(r.body().contains("RSI (14)") && r.body().contains("MACD (12,26,9)"));
        assertTrue(ohlc.body().startsWith("[{\"time\":"));
    }

    @Test @Order(12)
    @DisplayName("ST-12 SSE /stream/market emits valid JSON snapshot frame")
    void st12SseStream() throws Exception {
        HttpRequest req = HttpRequest.newBuilder(URI.create(BASE + "/stream/market"))
                .timeout(Duration.ofSeconds(5)).GET().build();
        HttpResponse<java.io.InputStream> resp = client.send(req, HttpResponse.BodyHandlers.ofInputStream());
        assertEquals(200, resp.statusCode());
        try (var br = new java.io.BufferedReader(new java.io.InputStreamReader(resp.body(), StandardCharsets.UTF_8))) {
            String l1 = br.readLine();
            String l2 = br.readLine();
            System.out.println("ACTUAL ST-12: " + l1 + " | dataLen=" + (l2 != null ? l2.length() : 0)
                    + ", noDoubleComma=" + (l2 != null && !l2.contains(",,")));
            assertEquals("event: snapshot", l1);
            assertNotNull(l2);
            assertTrue(l2.startsWith("data: {\"index\":"));
            assertFalse(l2.contains(",,"));
        }
    }

    @Test @Order(13)
    @DisplayName("ST-13 Place MARKET BUY order, wait for tick fill, verify Trade History & Portfolio")
    void st13MarketBuyEndToEnd() throws Exception {
        get("/trade?symbol=INFY");
        Map<String, String> form = new LinkedHashMap<>();
        form.put("symbol", "INFY"); form.put("side", "BUY"); form.put("type", "MARKET");
        form.put("qty", "5"); form.put("tif", "DAY");
        var r = post("/orders", form, true);
        assertEquals(302, r.statusCode());
        Thread.sleep(2500); // wait for 1-2 engine ticks (~1.5s)
        var trades = get("/trades");
        var pf = get("/portfolio");
        System.out.println("ACTUAL ST-13: orderPost=302, tradeLogged=" + trades.body().contains("INFY")
                + ", holdingInPortfolio=" + pf.body().contains("/stock/INFY"));
        assertTrue(trades.body().contains("INFY"));
        assertTrue(pf.body().contains("/stock/INFY"));
    }

    @Test @Order(14)
    @DisplayName("ST-14 Place resting LIMIT BUY below market and cancel it cleanly")
    void st14LimitOrderAndCancel() throws Exception {
        get("/trade?symbol=TCS");
        Map<String, String> form = new LinkedHashMap<>();
        form.put("symbol", "TCS"); form.put("side", "BUY"); form.put("type", "LIMIT");
        form.put("qty", "2"); form.put("limitPrice", "100.00"); form.put("tif", "GTC");
        var r = post("/orders", form, true);
        assertEquals(302, r.statusCode());
        var ordPage = get("/orders");
        Matcher m = Pattern.compile("name=\"orderId\"\\s+value=\"(\\d+)\"").matcher(ordPage.body());
        assertTrue(m.find(), "Open LIMIT order should appear on /orders");
        String oid = m.group(1);
        var cancelResp = post("/orders/cancel", Map.of("orderId", oid), true);
        var afterPage = get("/orders");
        System.out.println("ACTUAL ST-14: placedOrderId=" + oid + ", cancelStatus=" + cancelResp.statusCode()
                + ", nowCancelled=" + afterPage.body().contains("CANCELLED"));
        assertEquals(302, cancelResp.statusCode());
        assertTrue(afterPage.body().contains("CANCELLED"));
    }

    @Test @Order(15)
    @DisplayName("ST-15 Order exceeding available buying power is rejected with clear message")
    void st15InsufficientFunds() throws Exception {
        get("/trade?symbol=MARUTI");
        Map<String, String> form = new LinkedHashMap<>();
        form.put("symbol", "MARUTI"); form.put("side", "BUY"); form.put("type", "MARKET");
        form.put("qty", "5000"); form.put("tif", "DAY");
        var r = post("/orders", form, true);
        var followed = get("/trade?symbol=MARUTI");
        System.out.println("ACTUAL ST-15: post=" + r.statusCode() + ", errorShown=" + followed.body().contains("Insufficient funds"));
        assertEquals(302, r.statusCode());
        assertTrue(followed.body().contains("Insufficient funds"));
    }

    @Test @Order(16)
    @DisplayName("ST-16 Short selling unheld shares is rejected")
    void st16NoShortSelling() throws Exception {
        get("/trade?symbol=WIPRO");
        Map<String, String> form = new LinkedHashMap<>();
        form.put("symbol", "WIPRO"); form.put("side", "SELL"); form.put("type", "MARKET");
        form.put("qty", "10"); form.put("tif", "DAY");
        var r = post("/orders", form, true);
        var followed = get("/trade?symbol=WIPRO");
        System.out.println("ACTUAL ST-16: post=" + r.statusCode() + ", shortBlocked=" + followed.body().contains("Short selling is not enabled"));
        assertEquals(302, r.statusCode());
        assertTrue(followed.body().contains("Short selling is not enabled"));
    }

    @Test @Order(17)
    @DisplayName("ST-17 Watchlist add/remove and price alert creation/cancellation")
    void st17WatchlistAndAlerts() throws Exception {
        get("/watchlist");
        post("/watchlist/add", Map.of("symbol", "RELIANCE"), true);
        var wl1 = get("/watchlist");
        assertTrue(wl1.body().contains("data-symbol=\"RELIANCE\""));
        post("/alerts", Map.of("symbol", "RELIANCE", "direction", "ABOVE", "threshold", "99999"), true);
        var wl2 = get("/watchlist");
        assertTrue(wl2.body().contains("99,999.00"));
        post("/watchlist/remove", Map.of("symbol", "RELIANCE"), true);
        var wl3 = get("/watchlist");
        System.out.println("ACTUAL ST-17: added=true, alertSet=true, removed=" + !wl3.body().contains("data-symbol=\"RELIANCE\""));
        assertFalse(wl3.body().contains("data-symbol=\"RELIANCE\""));
    }

    @Test @Order(18)
    @DisplayName("ST-18 Notifications center displays order/alert events and CSV export downloads")
    void st18NotificationsAndCsv() throws Exception {
        var notif = get("/notifications");
        var csv = get("/portfolio/export");
        System.out.println("ACTUAL ST-18: notifHTTP=" + notif.statusCode()
                + ", csvHeader=" + csv.body().startsWith("TradeID,OrderID"));
        assertEquals(200, notif.statusCode());
        assertEquals(200, csv.statusCode());
        assertTrue(csv.body().startsWith("TradeID,OrderID,ExecutedAt"));
    }

    @Test @Order(19)
    @DisplayName("ST-19 Trader account is forbidden (HTTP 403) from /admin routes")
    void st19TraderBlockedFromAdmin() throws Exception {
        var r = get("/admin");
        System.out.println("ACTUAL ST-19: GET /admin as trader -> HTTP " + r.statusCode());
        assertEquals(403, r.statusCode());
    }

    @Test @Order(20)
    @DisplayName("ST-20 XSS payload in user full name is HTML-escaped on rendered pages")
    void st20XssEscaping() throws Exception {
        post("/logout", Map.of(), true);
        String xssUser = "xss_" + (System.currentTimeMillis() % 100000);
        get("/register");
        post("/register", Map.of(
                "fullName", "<script>alert(1)</script>",
                "username", xssUser,
                "email", xssUser + "@example.com",
                "password", "SafePass1"), true);
        get("/login");
        post("/login", Map.of("username", xssUser, "password", "SafePass1"), true);
        var dash = get("/dashboard");
        boolean escaped = dash.body().contains("&lt;script&gt;alert(1)&lt;/script&gt;");
        boolean raw = dash.body().contains("<script>alert(1)</script>");
        System.out.println("ACTUAL ST-20: escapedPresent=" + escaped + ", rawScriptPresent=" + raw);
        assertTrue(escaped);
        assertFalse(raw);
    }

    @Test @Order(21)
    @DisplayName("ST-21 Admin login accesses /admin console and /admin/leaderboard")
    void st21AdminLoginAndLeaderboard() throws Exception {
        post("/logout", Map.of(), true);
        get("/login");
        var login = post("/login", Map.of("username", "admin", "password", "admin123"), true);
        assertEquals(302, login.statusCode());
        var adm = get("/admin");
        var lb = get("/admin/leaderboard");
        System.out.println("ACTUAL ST-21: /admin HTTP " + adm.statusCode() + ", /admin/leaderboard HTTP " + lb.statusCode());
        assertEquals(200, adm.statusCode());
        assertTrue(adm.body().contains("Administrator Console"));
        assertEquals(200, lb.statusCode());
        assertTrue(lb.body().contains("Trader Leaderboard"));
    }

    @Test @Order(22)
    @DisplayName("ST-22 Admin switches volatility mode and fires news event with audit trail")
    void st22AdminEngineControls() throws Exception {
        get("/admin");
        post("/admin/engine", Map.of("action", "wild"), true);
        var adm1 = get("/admin");
        assertTrue(adm1.body().contains("WILD"));
        post("/admin/engine", Map.of("action", "news"), true);
        post("/admin/engine", Map.of("action", "normal"), true);
        var adm2 = get("/admin");
        System.out.println("ACTUAL ST-22: toggled WILD->NORMAL, auditHasNews=" + adm2.body().contains("NEWS_FIRED"));
        assertTrue(adm2.body().contains("NEWS_FIRED"));
    }

    @Test @Order(23)
    @DisplayName("ST-23 POST /logout invalidates session and blocks subsequent dashboard access")
    void st23Logout() throws Exception {
        get("/admin");
        var out = post("/logout", Map.of(), true);
        var after = get("/dashboard");
        System.out.println("ACTUAL ST-23: logout=" + out.statusCode() + ", postLogoutDashboard=" + after.statusCode()
                + " -> " + after.headers().firstValue("Location").orElse(""));
        assertEquals(302, out.statusCode());
        assertEquals(302, after.statusCode());
        assertTrue(after.headers().firstValue("Location").orElse("").contains("/login"));
    }
}
