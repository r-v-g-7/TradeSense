"""
TradeSense Project Report - Part 2 Content (Chapters 8 to 14 + References).
Exact structural, stylistic, and tonal mirror of the NIET SmartPark reference report.
Every module, code listing, screenshot, test output, and latency figure is 100% verified from TradeSense.
"""

CHAPTERS_8_TO_14 = [
    # ======================== CHAPTER 8 ========================
    ("h1", "CHAPTER 8", "SYSTEM MODULES"),
    ("p", "TradeSense is organised into twelve functional modules spanning trader workflows, real-time analytics and administrative governance. Table 8.1 maps every module to its URLs, controller/servlet classes, JSP views and service/DAO components; the subsections below explain each module’s behaviour and workflow."),
    ("table", "Table 8.1", "Modules and their implementing components",
     ["Module", "URL(s)", "Controller / Servlet", "View (JSP)", "Service / DAO"],
     [
         ["1. Registration & login", "/, /register, /login, /logout", "AuthController, AuthFilter", "login, register", "UserDao, MiscDao, PasswordHasher"],
         ["2. Trading cockpit", "/dashboard", "MarketController", "dashboard", "MarketEngine, PortfolioService, MiscDao"],
         ["3. Real-time SSE stream", "/stream/market, /api/quotes", "MarketStreamServlet, MarketController", "— (SSE / JSON)", "MarketEngine, YahooFeedService"],
         ["4. Market screener", "/market", "MarketController", "market", "MarketEngine, MiscDao"],
         ["5. Stock chart terminal", "/stock/{sym}, /api/ohlc/{sym}", "MarketController", "stock", "CandleDao, YahooFeedService, CandleJson"],
         ["6. Technical analysis", "/stock/{sym}", "MarketController", "stock", "TechnicalAnalysisService (9 indicators)"],
         ["7. Order ticket & placement", "/trade, POST /orders", "TradeController", "trade", "OrderDao, UserDao, PositionDao, MiscDao"],
         ["8. Order book & matching", "/orders, /orders/cancel, /trades", "TradeController, MatchingService", "orders, trades", "OrderDao, TradeDao, PositionDao"],
         ["9. Portfolio analytics", "/portfolio, /portfolio/export", "PortfolioController", "portfolio (+ CSV)", "PortfolioService, PositionDao, TradeDao"],
         ["10. Watchlist & alerts", "/watchlist, /alerts, /alerts/cancel", "WatchlistController", "watchlist", "MiscDao, MarketEngine, MatchingService"],
         ["11. Notification center", "/notifications", "NotificationController", "notifications", "MiscDao"],
         ["12. Admin console & board", "/admin, /admin/engine, /admin/leaderboard", "AdminController", "admin, leaderboard", "MarketEngine, UserDao, OrderDao, TradeDao, MiscDao"],
     ], [20, 20, 20, 16, 24], 8.6),

    ("h2", "8.1 User Registration and Login Module"),
    ("p", "This module creates trader accounts and establishes authenticated HTTP sessions. The registration form collects full name, username, email and password. HTML5 attributes give immediate browser feedback, and <code>AuthController.doRegister()</code> repeats every rule on the server: full name ≥ 3 characters, username 3–32 alphanumeric/punctuation characters, valid email syntax, password ≥ 6 characters, and case-insensitive uniqueness on both username and email."),
    ("ol", [
        "On valid submission, <code>PasswordHasher.hash()</code> derives a 256-bit PBKDF2-HMAC-SHA256 hash using a random 16-byte salt and 210,000 iterations.",
        "<code>UserDao.insert()</code> creates the <code>TRADER</code> row with ₹10,00,000 starting paper capital and records a <code>REGISTER</code> event in <code>audit_log</code>.",
        "On login, <code>AuthController.doLogin()</code> verifies the supplied password in constant time via <code>MessageDigest.isEqual()</code>; invalid credentials return a single generic error so account existence is never leaked.",
        "Upon authentication, <code>request.changeSessionId()</code> rotates the session identifier to defeat session fixation, stores user attributes in the session, ensures a CSRF token, updates <code>last_login_at</code> and redirects to a validated application-relative <code>next</code> path or <code>/dashboard</code>."
    ]),
    ("p", "Sign-out is submitted via a CSRF-protected <code>POST /logout</code> form inside <code>navbar.tag</code>, invalidating the session and recording a <code>LOGOUT</code> audit entry."),

    ("h2", "8.2 Trading Cockpit (Dashboard) Module"),
    ("p", "The Trading Cockpit (<code>/dashboard</code>) serves as the authenticated trader’s real-time command center. Before the JSP renders, <code>MarketController.dashboard()</code> computes marked-to-market portfolio totals via <code>PortfolioService</code>, reads unread notification counts from <code>MiscDao</code> and passes the live 20-stock snapshot from <code>MarketEngine</code>:"),
    ("ul", [
        "<b>Header Strip:</b> displays the live TS-20 market-cap weighted index, active macro regime badge (<code>BULL</code>, <code>BEAR</code> or <code>NEUTRAL</code>) and honest feed status badge (<code>LIVE | NSE via Yahoo</code> during exchange hours or <code>SIMULATED | market closed</code> after hours).",
        "<b>Portfolio KPI Cards:</b> four summary cards show Total Equity, Available Cash, Total P&amp;L (unrealized plus realized) and Unread Alerts with instant links to Portfolio and Notifications.",
        "<b>Live Market Movers &amp; Tape:</b> three dynamically re-sorted cards highlight Top Gainers, Top Losers and Most Active symbols by volume above the full 20-stock NSE Market Tape with one-click Chart and Trade actions."
    ]),

    ("h2", "8.3 Real-Time SSE Streaming Module"),
    ("p", "<code>MarketStreamServlet</code> is mapped to <code>/stream/market</code> using Jakarta Servlet 6.0 asynchronous support (<code>&lt;async-supported&gt;true&lt;/async-supported&gt;</code>). When a browser opens <code>new EventSource('/tradesense/stream/market')</code>, the servlet calls <code>req.startAsync()</code> with infinite timeout, immediately transmits an <code>event: snapshot</code> JSON payload so tables paint on first byte, and registers a <code>TickListener</code> with <code>MarketEngine</code>. On every ~1.5-second tick, each connected browser receives an <code>event: tick</code> frame containing index value, regime, feed label and updated symbol quotes, triggering brief green/red CSS flashes on changed prices. An <code>AsyncListener</code> automatically prunes closed connections to prevent memory leaks, while <code>app.js</code> falls back to polling <code>/api/quotes</code> if a proxy buffers SSE."),

    ("h2", "8.4 Market Screener Module"),
    ("p", "The Market Screener (<code>/market</code>) lists all 20 NSE stocks with company name, sector badge, live price, rupee and percentage change, day high/low, volume and market capitalization in crores (computed accurately from <code>shares_outstanding × last_price</code>). Traders can combine instant text filtering (matching symbol, company name or sector) with one-click sector filter chips (All Sectors, IT, Banking, Energy, Telecom, FMCG, Auto, Pharma, Metals, Infrastructure) to isolate sector themes without full page reloads, while SSE continues updating every visible row live."),

    ("h2", "8.5 Stock Chart Terminal Module"),
    ("p", "Selecting any symbol opens <code>/stock/{symbol}</code>, powered locally by TradingView Lightweight Charts v4. The chart displays green/red candlesticks alongside a scaled volume histogram, interactive crosshair OHLC+volume legend and a dashed live price line that tracks incoming SSE ticks in real time. Five timeframe buttons (<code>1D</code>, <code>5D</code>, <code>1M</code>, <code>6M</code>, <code>1Y</code>) fetch OHLCV bars from <code>/api/ohlc/{symbol}</code> — switching seamlessly to database-stored daily bars whenever NSE intraday feeds are closed — and four client-side overlay toggles plot SMA 20, EMA 20, Bollinger Bands (20,2) and VWAP directly on the price canvas without server round-trips."),

    ("h2", "8.6 Technical Analysis Engine Module"),
    ("p", "Alongside the chart, <code>TechnicalAnalysisService</code> runs nine streaming pure-Java technical indicators over up to 260 historical daily candles: SMA 20/50 Crossover (20% weight), Price vs SMA 20 (10%), MACD 12/26/9 histogram (10%), Wilder RSI 14 (15%), Bollinger %B (15%), Stochastic %K/%D (15%), OBV trend slope (10%), VWAP position (5%) and Wilder ATR 14 (informational volatility). Each indicator votes <code>BUY</code>, <code>SELL</code> or <code>NEUTRAL</code>; the weighted sum produces a composite score from -100 to +100 mapped to five discrete recommendations (<code>STRONG_BUY</code> ≥ +50, <code>BUY</code> ≥ +15, <code>NEUTRAL</code>, <code>SELL</code> ≤ -15, <code>STRONG_SELL</code> ≤ -50), displayed visually on a colour-graded gauge alongside a per-indicator explanation table and a Quote &amp; Quick Actions card."),

    ("h2", "8.7 Order Ticket and Placement Module"),
    ("p", "The Order Ticket (<code>/trade</code>) guides traders through realistic order entry with live pre-trade validation:"),
    ("ol", [
        "The trader selects a symbol, BUY or SELL side, order type (<code>MARKET</code>, <code>LIMIT</code>, <code>STOP</code>, <code>STOP_LIMIT</code>, <code>TRAILING_STOP</code>), Time in Force (<code>DAY</code> or <code>GTC</code>) and quantity (1–100,000).",
        "Dynamic JavaScript reveals only the conditional price inputs required for the chosen order type, refreshes the Live Quick Quote panel (last price, day change, range, volume and held shares) and estimates gross value, 0.05% brokerage (minimum ₹5.00) and total outlay live.",
        "On <code>POST /orders</code>, <code>TradeController</code> verifies CSRF, parameter bounds, available cash (for BUY) or held shares (for SELL), inserts the <code>OPEN</code> row via <code>OrderDao.insert()</code> using generated keys and redirects via Post/Redirect/Get with a flash confirmation banner."
    ]),

    ("h2", "8.8 Order Book, Matching Engine and Trade History Module"),
    ("p", "<code>MatchingService</code> subscribes to <code>MarketEngine</code> ticks and scans all <code>OPEN</code> and <code>PARTIALLY_FILLED</code> orders every ~1.5 seconds:"),
    ("ul", [
        "<b>MARKET</b> orders execute immediately at last price ± 0.08% adverse slippage rounded to ₹0.05 ticks.",
        "<b>LIMIT</b> orders execute at <code>min(price, limit)</code> for BUY when <code>price ≤ limit</code>, and <code>max(price, limit)</code> for SELL when <code>price ≥ limit</code>.",
        "<b>STOP</b> orders arm and fill with slippage once price crosses the stop threshold; <b>STOP_LIMIT</b> requires both trigger and limit satisfaction.",
        "<b>TRAILING_STOP</b> continuously ratchets <code>trail_ref_price</code> upward on new highs (SELL) or downward on new lows (BUY) and executes when price reverses by <code>trail_percent%</code>."
    ]),
    ("p", "Every fill executes inside a Spring <code>@Transactional</code> method guarded by optimistic locking (<code>WHERE id=? AND version=?</code>) and execution-time cash/holding verification. Traders inspect open orders, cancel resting orders (<code>POST /orders/cancel</code>) and review every execution on <code>/trades</code>."),

    ("h2", "8.9 Portfolio Analytics Module"),
    ("p", "<code>PortfolioController</code> and <code>PortfolioService</code> provide institutional-style visibility on <code>/portfolio</code>: four KPI cards (Total Equity, Cash Balance, Unrealized P&amp;L, Realized P&amp;L), an Open Holdings table with average cost, live market value, unrealized P&amp;L, P&amp;L% and portfolio weight%, a Risk &amp; Performance panel (period return, per-snapshot Sharpe ratio, maximum peak-to-trough drawdown, closed-trade win rate and snapshot count), horizontal Sector Allocation progress bars summing to 100%, an interactive Lightweight Charts area Equity Curve rendered from deduplicated snapshots, and a one-click <code>/portfolio/export</code> RFC-4180 CSV ledger download."),

    ("h2", "8.10 Watchlist and Price Alerts Module"),
    ("p", "On <code>/watchlist</code>, traders maintain a curated list of symbols persisted with idempotent SQL <code>MERGE</code> statements whose prices and percentages update live over SSE. Below the watchlist, traders create server-side <code>ABOVE</code> or <code>BELOW</code> price alerts with rupee thresholds and cancel active alerts at any time via CSRF-protected POST actions. <code>MatchingService.checkAlerts()</code> evaluates all active alerts on every engine tick, transitions crossed alerts to <code>TRIGGERED</code> with a timestamp and dispatches an in-app alert notification."),

    ("h2", "8.11 Notification Center Module"),
    ("p", "The Notification Center (<code>/notifications</code>) displays a reverse-chronological feed of <code>ORDER</code> (fills and execution-time rejections), <code>ALERT</code> (crossed server-side price thresholds) and <code>INFO</code> events generated by the background engines. Unread items are visually highlighted and summed in the navigation bar’s red bell badge; visiting <code>/notifications</code> automatically calls <code>MiscDao.markAllRead()</code> so the counter resets cleanly without losing historical messages."),

    ("h2", "8.12 Administrator Console and Trader Leaderboard Module"),
    ("p", "Restricted strictly to the <code>ADMIN</code> role by <code>AuthFilter</code> (non-admin accounts receive HTTP 403), the Admin Console (<code>/admin</code>) gives instructors and administrators complete real-time control over the simulation environment:"),
    ("ul", [
        "<b>Engine &amp; Volatility Controls:</b> one-click CSRF-protected buttons pause or resume the 1.5-second tick scheduler and switch annualised volatility between <code>CALM</code> (10%), <code>NORMAL</code> (16%) and <code>WILD</code> (45%) while displaying active macro regime and drift.",
        "<b>Corporate News Shock Simulator:</b> clicking <b>Fire News Shock</b> injects a transient drift and volatility impulse (earnings beat, analyst downgrade, contract win or governance probe) onto a target NSE stock and logs a <code>NEWS_FIRED</code> audit record.",
        "<b>Exchange Telemetry &amp; Audit Trail:</b> summary cards report total fills, total orders, active open orders and gross rupee turnover above the registered account table and the latest 50 immutable <code>audit_log</code> entries (<code>LOGIN</code>, <code>REGISTER</code>, <code>ORDER</code>, <code>FILL</code>, <code>CANCEL</code>, <code>ENGINE_*</code>).",
        "<b>Trader Leaderboard:</b> clicking <b>Trader Leaderboard</b> opens <code>/admin/leaderboard</code>, dynamically marking every registered account’s open holdings to live engine prices and ranking traders by total equity, return percentage and executed trade count."
    ]),
    ("p", "Because every administrative mutation is routed through <code>AuthFilter</code>’s CSRF synchronizer check and persisted to <code>audit_log</code> with the administrator’s user ID and timestamp, instructors can safely run live classroom volatility drills and audit every intervention afterwards."),

    # ======================== CHAPTER 9 ========================
    ("h1", "CHAPTER 9", "IMPLEMENTATION"),
    ("p", "This chapter details how TradeSense is engineered using Advanced Java technologies. All source code listings are verbatim excerpts from the submitted codebase. The application comprises 44 main Java source files (4,399 lines), 16 JSP pages and custom tag files (1,328 lines), one 134-line SQL schema, one 295-line dark-terminal CSS stylesheet, two custom front-end scripts (598 lines) and 5 JUnit 5 test classes (1,229 lines)."),

    ("h2", "9.1 Project Structure"),
    ("p", "TradeSense follows the standard Apache Maven web application layout shown in Code 9.1, organised cleanly by responsibility across configuration, models, raw JDBC DAOs, Spring JdbcTemplate DAOs, market engine, technical analysis, trading services and web controllers."),
    ("code", "Code 9.1", "Project directory structure",
"""tradesense/
├── pom.xml, README.md
├── src/
│   ├── main/java/com/tradesense/
│   │   ├── config/         DatabaseSeeder
│   │   ├── model/          Stock, Candle, Tick, Order, Trade, Position
│   │   ├── dao/            ConnectionManager, UserDao, StockDao, CandleDao
│   │   │   └── spring/     OrderDao, TradeDao, PositionDao, MiscDao
│   │   ├── market/         MarketEngine, YahooFeedService, IntradayCache, NewsType
│   │   ├── ta/             Sma, Ema, Rsi, Macd, Bollinger, Atr, Stochastic,
│   │   │                   Obv, Vwap, TechnicalAnalysisService
│   │   ├── trade/          MatchingService, PortfolioService, ScheduledJobs
│   │   └── web/            AuthFilter, MarketStreamServlet, WebConfig
│   │       └── controller/ AuthController, MarketController, TradeController,
│   │                       PortfolioController, WatchlistController,
│   │                       NotificationController, AdminController,
│   │                       PasswordHasher, CandleJson
│   ├── main/resources/     schema.sql (11 tables + 5 indexes)
│   ├── main/webapp/
│   │   ├── WEB-INF/        web.xml, spring/root-context.xml, tags/navbar.tag
│   │   │   └── jsp/        login, register, dashboard, market, stock, trade,
│   │   │                   orders, trades, portfolio, watchlist, notifications,
│   │   │                   admin, leaderboard, error/404
│   │   ├── css/            app.css
│   │   └── js/             app.js, chart.js, lightweight-charts.standalone.production.js
│   └── test/java/com/tradesense/
│       ├── unit/           TradeSenseUnitTest (10 unit tests)
│       ├── integration/    TradeSenseIntegrationTest (15), DatabaseConstraintTest (10)
│       └── system/         TradeSenseSystemTest (23), PerformanceBenchmarkTest"""),

    ("h2", "9.2 Jakarta Servlet and Spring MVC Implementation"),
    ("p", "TradeSense combines raw Jakarta Servlets with Spring 6 MVC deliberately in <code>web.xml</code>. <code>ContextLoaderListener</code> loads the XML root application context (<code>/WEB-INF/spring/root-context.xml</code>) containing HikariCP, transaction management, task scheduling, DAOs and domain engines. <code>DispatcherServlet</code> loads the JavaConfig web context (<code>WebConfig</code>) scanning all seven <code>@Controller</code> classes and resolving logical view names to <code>/WEB-INF/jsp/&lt;name&gt;.jsp</code>. State-changing POST endpoints follow the Post/Redirect/Get (PRG) pattern with Spring <code>RedirectAttributes</code> flash messages so browser refreshes never resubmit orders."),
    ("p", "A typical authenticated request — such as opening <code>GET /stock/TCS</code> — flows cleanly through the MVC layers in six steps:"),
    ("ol", [
        "The browser sends an HTTP request with its <code>HttpOnly</code> session cookie to Apache Tomcat 11.",
        "<code>AuthFilter</code> sets UTF-8 encoding, attaches security headers, ensures a session CSRF token and verifies the authenticated <code>userId</code> attribute.",
        "Spring’s <code>DispatcherServlet</code> dispatches the route to <code>MarketController.stock()</code>.",
        "The controller fetches the live quote from <code>MarketEngine</code>, up to 260 daily candles from <code>CandleDao</code> and the 9-indicator composite report from <code>TechnicalAnalysisService</code>.",
        "The controller populates the Spring <code>Model</code> with domain attributes and returns the logical view name <code>\"stock\"</code>.",
        "Tomcat renders <code>/WEB-INF/jsp/stock.jsp</code> with JSTL/EL and returns HTML; the browser then opens an async SSE stream to <code>MarketStreamServlet</code> for continuous live price ticks."
    ]),

    ("h2", "9.3 JSP Page Development and Custom Tag File"),
    ("p", "All 14 JSP views contain zero Java scriptlets; presentation relies exclusively on JSTL 3.0 (<code>jakarta.tags.core</code> and <code>jakarta.tags.fmt</code>), Expression Language and the reusable custom tag <code>/WEB-INF/tags/navbar.tag</code>. Code 9.2 shows the technical indicator breakdown loop in <code>stock.jsp</code>, demonstrating XSS-safe <code>&lt;c:out&gt;</code> escaping, conditional badge styling and clean percentage formatting."),
    ("code", "Code 9.2", "stock.jsp – rendering server-side technical indicator votes with JSTL",
"""<c:forEach items="${analysis.readings}" var="r">
  <tr>
    <td><strong>${r.name}</strong></td>
    <td class="num">${r.value}</td>
    <td>
      <span class="badge ${r.vote == 'BUY' ? 'badge-up'
                           : r.vote == 'SELL' ? 'badge-down' : 'badge-neutral'}">
        ${r.vote}
      </span>
    </td>
    <td class="num w-col">
      <fmt:formatNumber value="${r.weight * 100}" maxFractionDigits="0"/>%
    </td>
    <td class="muted small"><c:out value="${r.note}"/></td>
  </tr>
</c:forEach>"""),

    ("h2", "9.4 Hybrid Raw JDBC and Spring JdbcTemplate Layer"),
    ("p", "To demonstrate mastery of both classic JDBC and Spring JDBC, TradeSense implements <code>UserDao</code>, <code>StockDao</code> and <code>CandleDao</code> with raw <code>PreparedStatement</code> and try-with-resources (including transactional JDBC batching in <code>CandleDao.insertBatch()</code>), while <code>OrderDao</code>, <code>TradeDao</code>, <code>PositionDao</code> and <code>MiscDao</code> use Spring <code>JdbcTemplate</code> over the same HikariCP pool. Every raw-JDBC query binds user parameters exclusively through typed setters so input values never participate in SQL parsing, and releases connections deterministically back to HikariCP on block exit. Code 9.3 shows parameterised user insertion in <code>UserDao.insert()</code>."),
    ("code", "Code 9.3", "UserDao.java – raw JDBC insert with PreparedStatement",
"""public void insert(UserRow u) throws SQLException {
    String sql = "INSERT INTO users (username, password_hash, full_name, email, role, cash_balance) "
               + "VALUES (?,?,?,?,?,?)";
    try (Connection c = cm.getConnection();
         PreparedStatement ps = c.prepareStatement(sql)) {
        ps.setString(1, u.username);
        ps.setString(2, u.passwordHash);
        ps.setString(3, u.fullName);
        ps.setString(4, u.email);
        ps.setString(5, u.role);
        ps.setDouble(6, u.cashBalance);
        ps.executeUpdate();
    }
}"""),

    ("h2", "9.5 Asynchronous Server-Sent Events (SSE) Streaming"),
    ("p", "Code 9.4 shows the core tick-push handler inside <code>MarketStreamServlet</code>. Each connected browser holds an asynchronous servlet context (<code>req.startAsync()</code>) registered as a <code>MarketEngine.TickListener</code>. On every tick, the servlet serialises the TS-20 index, macro regime, feed label and updated symbol deltas as UTF-8 bytes and flushes immediately; any broken pipe automatically invokes <code>removeClient()</code> to unregister the listener."),
    ("code", "Code 9.4", "MarketStreamServlet.java – asynchronous SSE tick broadcast",
"""@Override
public void onTick(List<Tick> ticks, double indexValue, String regimeLabel) {
    if (closed) return;
    try {
        StringBuilder sb = new StringBuilder(2048);
        sb.append("event: tick\\n");
        sb.append("data: {\\"index\\":").append(round2(indexValue))
          .append(",\\"regime\\":\\"").append(escape(regimeLabel)).append("\\"")
          .append(",\\"feed\\":\\"").append(escape(engineRef.feedLabel())).append("\\"")
          .append(",\\"quotes\\":[");
        boolean first = true;
        for (Tick t : ticks) {
            Map<String, Object> q = engineRef.quoteOf(t.getSymbol());
            if (q == null) continue;
            if (!first) sb.append(',');
            first = false;
            sb.append("{\\"s\\":\\"").append(q.get("symbol"))
              .append("\\",\\"p\\":").append(q.get("last"))
              .append(",\\"chg\\":").append(q.get("change"))
              .append(",\\"chgp\\":").append(q.get("changePercent"))
              .append(",\\"h\\":").append(q.get("high"))
              .append(",\\"l\\":").append(q.get("low"))
              .append(",\\"v\\":").append(q.get("volume")).append('}');
        }
        sb.append("]}\\n\\n");
        synchronized (async) {
            if (closed) return;
            ServletOutputStream out = async.getResponse().getOutputStream();
            out.write(sb.toString().getBytes(StandardCharsets.UTF_8));
            out.flush();
        }
    } catch (Exception e) {
        removeClient(this);
    }
}"""),

    ("h2", "9.6 Session Management"),
    ("p", "HTTP sessions are configured in <code>web.xml</code> with a 60-minute inactivity timeout, <code>&lt;http-only&gt;true&lt;/http-only&gt;</code> cookies and cookie-only tracking so session IDs never leak into URLs. Code 9.5 shows <code>AuthController.doLogin()</code>, which rotates the session identifier via <code>request.changeSessionId()</code> to eliminate session fixation and validates the optional <code>next</code> parameter against open redirects."),
    ("code", "Code 9.5", "AuthController.java – authentication, session rotation and safe redirect",
"""@PostMapping("/login")
public String doLogin(@RequestParam String username, @RequestParam String password,
                      @RequestParam(required = false) String next,
                      HttpServletRequest request, Model model) {
    UserDao.UserRow u = username == null ? null : userDao.findByUsername(username.trim());
    if (u == null || !PasswordHasher.verify(password, u.passwordHash)) {
        model.addAttribute("error", "Invalid username or password");
        return "login";
    }
    request.changeSessionId(); // prevents session fixation
    HttpSession session = request.getSession(true);
    AuthFilter.ensureCsrfToken(session);
    session.setAttribute("userId", u.id);
    session.setAttribute("username", u.username);
    session.setAttribute("fullName", u.fullName);
    session.setAttribute("role", u.role);
    userDao.updateLastLogin(u.id);
    miscDao.audit(u.id, "LOGIN", "user " + u.username + " logged in");
    return isSafeNext(next) ? "redirect:" + next : "redirect:/dashboard";
}"""),

    ("h2", "9.7 Authentication, Password Hashing and CSRF Protection"),
    ("h3", "PBKDF2-HMAC-SHA256 password hashing"),
    ("p", "<code>PasswordHasher</code> (Code 9.6) implements NIST SP 800-132 [18] and OWASP guidance using 210,000 iterations of PBKDF2-HMAC-SHA256 with a cryptographically random 16-byte salt per password and constant-time comparison via <code>MessageDigest.isEqual()</code>."),
    ("code", "Code 9.6", "PasswordHasher.java – salted PBKDF2 hashing and constant-time verification",
"""public static String hash(String password) {
    byte[] salt = new byte[16];
    RNG.nextBytes(salt);
    PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, 210_000, 256);
    SecretKeyFactory f = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256");
    byte[] hash = f.generateSecret(spec).getEncoded();
    return "pbkdf2:210000:" + Base64.getEncoder().encodeToString(salt)
           + ":" + Base64.getEncoder().encodeToString(hash);
}

public static boolean verify(String password, String stored) {
    String[] parts = stored.split(":");
    if (parts.length != 4 || !"pbkdf2".equals(parts[0])) return false;
    int iters = Integer.parseInt(parts[1]);
    byte[] salt = Base64.getDecoder().decode(parts[2]);
    byte[] expected = Base64.getDecoder().decode(parts[3]);
    PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, iters, 256);
    byte[] actual = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")
                    .generateSecret(spec).getEncoded();
    return MessageDigest.isEqual(expected, actual);
}"""),

    ("h3", "Centralised AuthFilter and CSRF synchronizer tokens"),
    ("p", "<code>AuthFilter</code> (Code 9.7) intercepts all requests (<code>/*</code>), enforces UTF-8 encoding, attaches security headers (<code>X-Content-Type-Options: nosniff</code>, <code>X-Frame-Options: SAMEORIGIN</code>), validates the per-session synchronizer CSRF token on every POST request [19] (returning HTTP 403 on mismatch), redirects unauthenticated users to <code>/login?next=...</code> and blocks non-admin accounts from <code>/admin/**</code> with HTTP 403."),
    ("code", "Code 9.7", "AuthFilter.java – CSRF validation, session guard and role enforcement",
"""HttpSession session = request.getSession(true);
String token = ensureCsrfToken(session);
request.setAttribute(CSRF_REQUEST_ATTR, token);

if ("POST".equalsIgnoreCase(request.getMethod())) {
    String supplied = request.getParameter("csrf");
    if (supplied == null) supplied = request.getHeader("X-CSRF-Token");
    if (supplied == null || !token.equals(supplied)) {
        response.sendError(HttpServletResponse.SC_FORBIDDEN,
                "Invalid or missing form security token. Please reload the page.");
        return;
    }
}
if (!publicPath && session.getAttribute("userId") == null) {
    response.sendRedirect(request.getContextPath() + "/login?next=" + encoded);
    return;
}
if (path.startsWith("/admin") && !"ADMIN".equals(session.getAttribute("role"))) {
    response.sendError(HttpServletResponse.SC_FORBIDDEN, "Admin access required");
    return;
}"""),

    ("h2", "9.8 CRUD Operations"),
    ("p", "Table 9.1 summarises the Create, Read, Update and Delete operations across TradeSense’s entities and DAO classes."),
    ("table", "Table 9.1", "CRUD operations by entity",
     ["Entity", "Create", "Read", "Update", "Delete"],
     [
         ["User", "UserDao.insert()", "findByUsername(), findByEmail(), findById(), findAll()", "updateLastLogin(), updateCashBalance()", "— (history retained)"],
         ["Stock", "StockDao.insert()", "findAll(), findBySymbol(), exists()", "shares_outstanding heal in seeder", "StockDao.delete()"],
         ["Candle", "CandleDao.insertBatch() (batch)", "findDaily(symbol, limit), countDaily()", "MERGE INTO candles (Yahoo sync)", "—"],
         ["Order", "OrderDao.insert() (KeyHolder)", "findById(), findOpenAll(), findOpenByUser(), findByUser()", "updateStateOptimistic(), updateTrailRef(), cancel(), expireDayOrders()", "— (status CANCELLED / EXPIRED)"],
         ["Trade", "TradeDao.insert()", "findByUser(), findRecent(), countByUser(), totalTurnover()", "— (immutable ledger)", "—"],
         ["Position", "PositionDao.upsert() (MERGE)", "findByUser(), findAllByUser(), findByUserAndSymbol()", "PositionDao.upsert()", "— (qty=0 preserves realized P&L)"],
         ["Watchlist", "MiscDao.addToWatchlist() (MERGE)", "MiscDao.watchlist()", "—", "MiscDao.removeFromWatchlist()"],
         ["Price Alert", "MiscDao.createAlert()", "activeAlerts(), alertsByUser()", "markAlertTriggered(), cancelAlert()", "— (status CANCELLED)"],
         ["Notification / Audit", "notify(), audit(), recordEquity()", "notificationsByUser(), unreadCount(), equityHistory(), recentAudit()", "markAllRead()", "—"],
     ], [14, 21, 27, 22, 16], 8.6),
    ("p", "<code>CandleDao.insertBatch()</code> demonstrates classic JDBC batching: all historical OHLCV bars for a symbol are queued with <code>ps.addBatch()</code> and flushed inside a single manual transaction (<code>setAutoCommit(false)</code> / <code>commit()</code>), making startup seeding of 5,000+ candles complete in under 200 ms. Similarly, <code>OrderDao.insert()</code> uses Spring’s <code>GeneratedKeyHolder</code> with explicit column name <code>new String[]{\"id\"}</code> so H2 2.2 returns the generated order primary key deterministically across MySQL compatibility mode."),

    ("h2", "9.9 SQL Queries and Optimistic Locking"),
    ("p", "All SQL queries use bound <code>?</code> placeholders so user inputs can never alter query syntax. Code 9.8 shows the optimistic-locking update in <code>OrderDao.updateStateOptimistic()</code>: the <code>WHERE id=? AND version=? AND status IN ('OPEN','PARTIALLY_FILLED')</code> predicate guarantees that if two concurrent threads inspect the same open order simultaneously, only the first update modifies the row (returning 1); the second returns 0 and aborts cleanly."),
    ("code", "Code 9.8", "OrderDao.java – optimistic-locking state transition",
"""public int updateStateOptimistic(long id, int expectedVersion,
                                 Order.Status newStatus, int filledQty) {
    String sql = "UPDATE orders SET status=?, filled_qty=?, version=version+1, "
               + "updated_at=CURRENT_TIMESTAMP "
               + "WHERE id=? AND version=? AND status IN ('OPEN','PARTIALLY_FILLED')";
    return jdbc.update(sql, newStatus.name(), filledQty, id, expectedVersion);
}"""),

    ("h2", "9.10 Hybrid Live NSE and Multi-Factor GBM Market Engine"),
    ("p", "<code>MarketEngine</code> schedules <code>runTick()</code> every 1.5 seconds. When <code>YahooFeedService.isMarketOpen()</code> is true (Mon–Fri 09:15–15:30 IST), <code>liveTick()</code> dispatches batched quote refreshes to a 4-thread background pool so outbound HTTP latency never stalls the tick loop. Outside market hours, <code>runTick()</code> evolves every stock using the correlated factor equation <code>r = beta * rM + 0.6 * sectorR + idio + drift * dt</code> (Code 9.9), rounding prices to realistic ₹0.05 NSE ticks."),
    ("code", "Code 9.9", "MarketEngine.java – correlated multi-factor GBM simulation step",
"""double rM = regimeDrift * DT_YEARS + marketVol() * SQRT_DT * rng.nextGaussian();
Map<String, Double> sectorReturns = new HashMap<>();
for (String sector : sectors()) {
    sectorReturns.put(sector, marketVol() * 0.8 * SQRT_DT * rng.nextGaussian());
}
for (StockState st : stocks.values()) {
    double idio = st.stock.getVolatility() * st.volMult * SQRT_DT * rng.nextGaussian();
    double sectorR = sectorReturns.getOrDefault(st.stock.getSector(), 0.0);
    double r = st.stock.getBeta() * rM + 0.6 * sectorR + idio + st.drift * DT_YEARS;
    st.price = Math.max(0.05, st.price * Math.exp(r));
    st.price = Math.round(st.price * 20) / 20.0; // Rs 0.05 NSE tick size
    long vol = volumeForTick(st);
    st.volume += vol;
    if (st.price > st.dayHigh) st.dayHigh = st.price;
    if (st.price < st.dayLow) st.dayLow = st.price;
    ticks.add(new Tick(st.stock.getSymbol(), st.price, vol, LocalDateTime.now()));
}"""),

    ("h2", "9.11 Order Matching and Average-Cost Settlement"),
    ("p", "Code 9.10 shows <code>MatchingService.fillOrder()</code>. Annotated with Spring’s <code>@Transactional</code>, it computes post-slippage price and brokerage, re-checks cash or holdings against current database state (rejecting insufficient orders cleanly), acquires the optimistic lock on the order row, inserts the immutable trade ledger entry, updates average-cost holdings and cash balance, records an equity snapshot and notifies the trader."),
    ("code", "Code 9.10", "MatchingService.java – transactional fill with optimistic locking and risk guards",
"""@Transactional
public boolean fillOrder(Order o, double rawPrice, int qty) {
    if (qty <= 0 || o.getRemainingQty() <= 0) return false;
    double price = executionPrice(o.getType(), o.getSide(), rawPrice);
    double gross = price * qty;
    double commission = commissionFor(gross);

    UserDao.UserRow u = userDao.findById(o.getUserId());
    Position current = positionDao.findByUserAndSymbol(o.getUserId(), o.getSymbol());
    if (current == null) current = new Position(o.getUserId(), o.getSymbol(), 0, 0, 0);

    if (o.getSide() == Order.Side.BUY && u.cashBalance + 1e-6 < gross + commission) {
        orderDao.updateStateOptimistic(o.getId(), o.getVersion(), Order.Status.REJECTED, o.getFilledQty());
        return false;
    }
    if (o.getSide() == Order.Side.SELL && current.getQuantity() < qty) {
        orderDao.updateStateOptimistic(o.getId(), o.getVersion(), Order.Status.REJECTED, o.getFilledQty());
        return false;
    }

    int newFilled = o.getFilledQty() + qty;
    Order.Status next = newFilled >= o.getQuantity() ? Order.Status.FILLED : Order.Status.PARTIALLY_FILLED;
    int rows = orderDao.updateStateOptimistic(o.getId(), o.getVersion(), next, newFilled);
    if (rows == 0) return false; // optimistic-lock conflict: another thread filled it

    Trade t = new Trade();
    t.setOrderId(o.getId()); t.setUserId(o.getUserId()); t.setSymbol(o.getSymbol());
    t.setSide(o.getSide()); t.setQuantity(qty); t.setPrice(price); t.setCommission(commission);
    tradeDao.insert(t);
    applyPositionAndCash(o, u, current, price, qty, commission);
    return true;
}"""),

    ("h2", "9.12 Technical Analysis Indicator Engine"),
    ("p", "All nine indicators in <code>com.tradesense.ta</code> are implemented as streaming O(1)-per-bar state machines with zero third-party TA libraries. <code>Rsi</code> and <code>Atr</code> implement Wilder’s authentic recurrence smoothing [4]; <code>Bollinger</code> maintains running sum and sum-of-squares over a sliding deque for population standard deviation [5]; <code>TechnicalAnalysisService.analyze()</code> (Code 9.11) feeds every historical bar sequentially, collects each indicator’s BUY/SELL/NEUTRAL vote and computes the weighted composite score from -100 to +100."),
    ("code", "Code 9.11", "TechnicalAnalysisService.java – streaming indicator loop and weighted votes",
"""for (Candle c : asc) {
    lastSma20 = pushOrKeep(sma20, c.getClose(), lastSma20);
    lastSma50 = pushOrKeep(sma50, c.getClose(), lastSma50);
    lastMacd  = macd.push(c.getClose());
    lastRsi   = rsi.push(c.getClose());
    lastBb    = bb.push(c.getClose());
    lastAtr   = atr.push(c.getHigh(), c.getLow(), c.getClose());
    lastStoch = stoch.push(c.getHigh(), c.getLow(), c.getClose());
    obvPrev   = obvNow;
    obvNow    = obv.push(c.getClose(), c.getVolume());
    lastVwap  = vwap.push(c.getHigh(), c.getLow(), c.getClose(), c.getVolume());
}
// Weighted votes: SMA 20/50 (20%), RSI (15%), Bollinger (15%), Stochastic (15%),
// Price vs SMA20 (10%), MACD (10%), OBV (10%), VWAP (5%); ATR informational
if (!Double.isNaN(lastRsi)) {
    String vote = lastRsi < 30 ? "BUY" : (lastRsi > 70 ? "SELL" : "NEUTRAL");
    rd.add(new IndicatorReading("RSI (14)", fmt(lastRsi), vote, 0.15,
            lastRsi < 30 ? "Oversold zone" : lastRsi > 70 ? "Overbought zone" : "Mid-range"));
}"""),

    ("h2", "9.13 Portfolio Risk Analytics and Equity Curve"),
    ("p", "<code>PortfolioService.portfolio()</code> aggregates open holdings from <code>positions</code> (marked to live <code>MarketEngine</code> prices) alongside cumulative realized P&amp;L across both open and closed positions. From the <code>equity_curve</code> time series, Code 9.12 computes period return, per-snapshot Sharpe ratio (mean return divided by return standard deviation) and maximum peak-to-trough drawdown, while <code>winRate()</code> replays executed trades chronologically by <code>executed_at, id</code> and <code>equityCurveJson()</code> emits deduplicated strictly-ascending epoch-second JSON for Lightweight Charts."),
    ("code", "Code 9.12", "PortfolioService.java – Sharpe ratio and maximum peak-to-trough drawdown",
"""double[] rets = new double[values.length - 1];
double mean = 0;
for (int i = 1; i < values.length; i++) {
    rets[i - 1] = values[i - 1] > 0 ? (values[i] / values[i - 1] - 1.0) : 0.0;
    mean += rets[i - 1];
}
mean /= rets.length;
double var = 0;
for (double x : rets) var += (x - mean) * (x - mean);
double sd = Math.sqrt(var / rets.length);
sharpe = sd > 1e-12 ? mean / sd : 0;

double peak = values[0];
for (double v : values) {
    if (v > peak) peak = v;
    if (peak > 0) {
        double dd = (peak - v) / peak;
        if (dd > mdd) mdd = dd;
    }
}
out.put("sharpe", round2(sharpe));
out.put("maxDrawdown", round2(mdd * 100.0));"""),
    ("p", "Background housekeeping is handled declaratively by <code>ScheduledJobs</code> (Code 9.13) using Spring’s <code>@Scheduled</code> task executor configured in <code>root-context.xml</code>. Every 30 seconds it records marked-to-market equity snapshots for all accounts; every two minutes it injects spontaneous market news; and every hour it expires unfilled <code>DAY</code> orders older than 24 hours and synchronises fresh daily OHLCV bars from Yahoo Finance."),
    ("code", "Code 9.13", "ScheduledJobs.java – Spring @Scheduled background snapshots and DAY order expiry",
"""@Scheduled(fixedRate = 30_000)
public void equitySnapshots() {
    for (UserDao.UserRow u : userDao.findAll()) {
        portfolioService.recordEquitySnapshot(u.id);
    }
}

@Scheduled(fixedRate = 3_600_000)
public void expireDayOrders() {
    int expired = orderDao.expireDayOrders();
    if (expired > 0) {
        miscDao.audit(null, "EXPIRE_DAY_ORDERS", expired + " DAY order(s) expired");
    }
}"""),
    ("p", "Alongside periodic snapshots and order expiry, <code>ScheduledJobs.refreshDailyHistory()</code> refreshes daily OHLCV bars and closing prices from Yahoo Finance every 30 minutes using idempotent H2 <code>MERGE INTO candles KEY(symbol, bar_interval, ts)</code> statements. Because every scheduled task catches transient network or database exceptions cleanly without propagating uncaught errors to Spring’s scheduler thread, an offline network never interrupts background equity snapshots or order expiry."),
    ("p", "All front-end interactivity is delivered by two concise ES6 scripts (<code>app.js</code> and <code>chart.js</code>) with zero third-party UI frameworks: <code>app.js</code> maintains the auto-reconnecting <code>EventSource</code> stream, flashes live price deltas, drives instant Market Screener search/sector chips and computes live Order Ticket brokerage estimates, while <code>chart.js</code> mounts TradingView Lightweight Charts v4 with dynamic timeframe switching and client-side SMA, EMA, Bollinger and VWAP overlays."),

    ("pagebreak",),
    ("h2", "9.14 Summary of Security Measures"),
    ("p", "Table 9.2 summarises the nine defence-in-depth security controls implemented and verified across TradeSense."),
    ("table", "Table 9.2", "Security measures implemented in TradeSense",
     ["Threat", "Measure implemented in TradeSense"],
     [
         ["Password database theft", "Salted PBKDF2-HMAC-SHA256 hashes, 210,000 iterations, 16-byte random salt, constant-time MessageDigest.isEqual()"],
         ["SQL injection", "PreparedStatement / Spring JdbcTemplate bound ? parameters on every query"],
         ["Cross-site scripting (XSS)", "All user-supplied fields escaped via JSTL <c:out value=.../>"],
         ["Cross-site request forgery", "Per-session 192-bit SecureRandom synchronizer token validated on every POST by AuthFilter (HTTP 403 on failure)"],
         ["Session hijacking / fixation", "HttpOnly cookies, cookie-only tracking, request.changeSessionId() on login, 60-minute timeout"],
         ["Unauthorised admin access", "AuthFilter enforces role == 'ADMIN' on /admin/**, returning HTTP 403 to traders"],
         ["Cross-user data tampering", "Order/alert cancellation and portfolio queries always scope by session userId"],
         ["Open redirect", "Login next parameter validated as single-slash application-relative path without CR/LF"],
         ["Double fills & overdrafts", "Optimistic locking (version column) in @Transactional fills + execution-time balance/holdings check"],
     ], [28, 72], 9.2),
    ("note", "Honest scope:",
     "TradeSense executes strictly with virtual paper capital (₹10,00,000 default). No real brokerage API is invoked, no real funds are deposited or transferred, and order matching evaluates live price crossings rather than Level-2 exchange depth queues. Extending the platform to real broker APIs is discussed in Chapter 13."),

    # ======================== CHAPTER 10 ========================
    ("h1", "CHAPTER 10", "USER INTERFACE AND SCREENSHOTS"),
    ("p", "The TradeSense user interface is built with JSP, JSTL 3.0, a custom dark trading-terminal stylesheet (<code>app.css</code>) and TradingView Lightweight Charts v4. Every authenticated page shares a unified sticky navigation bar via <code>navbar.tag</code> showing active-page highlighting, an unread notification bell counter, the trader’s display name and a CSRF-protected Sign Out button; administrators see an additional Admin tab. Validation errors appear in high-contrast red banners and successful actions in green flash banners."),
    ("p", "All screenshots in this chapter were captured directly from the live application deployed on Apache Tomcat 11.0.25 using headless Chromium at 1366 × 768 pixels (and 390 × 780 pixels for the mobile responsive showcase) with live NSE historical data and simulated after-hours ticks."),

    ("h2", "10.1 Login Page"),
    ("p", "The login page (Figure 10.1) presents a centered authentication card with username and password fields, CSRF token protection, a link to registration and quick reference credentials for the demo trader and administrator accounts."),
    ("fig", "Figure 10.1", "Login page", "docs/screenshots/fig10_01_login.png", 92),

    ("h2", "10.2 Registration Page"),
    ("p", "The registration page (Figure 10.2) collects full name, username, email and password, informing new traders that every account starts with ₹10,00,000 in paper capital across 20 NSE blue-chips. Server-side validation lists all errors together in one banner."),
    ("fig", "Figure 10.2", "Registration page", "docs/screenshots/fig10_02_register.png", 92),

    ("h2", "10.3 Trading Cockpit (Dashboard)"),
    ("p", "After login, the Trading Cockpit (Figure 10.3) displays the TS-20 Index, market regime and feed badges, four portfolio KPI cards (Total Equity, Available Cash, Total P&amp;L, Unread Alerts), live Top Gainers, Top Losers and Most Active cards, and the SSE-streaming NSE Market Tape with green/red price-change highlights."),
    ("fig", "Figure 10.3", "Trading Cockpit (Dashboard)", "docs/screenshots/fig10_03_dashboard.png", 94),

    ("h2", "10.4 Market Screener"),
    ("p", "The Market Screener (Figure 10.4) lists all 20 NSE stocks with company name, sector badge, live price, change%, day high/low, volume and market capitalization in crores. Figure 10.5 shows the screener filtered instantly to the IT sector using the interactive sector chip bar."),
    ("fig", "Figure 10.4", "Market Screener (all 20 NSE equities)", "docs/screenshots/fig10_04_market.png", 94),
    ("fig", "Figure 10.5", "Market Screener filtered by IT sector chip", "docs/screenshots/fig10_05_market_filtered.png", 94),

    ("h2", "10.5 Stock Chart Terminal"),
    ("p", "Figure 10.6 displays the TCS stock terminal with a 6-month interactive TradingView Lightweight Charts candlestick chart, volume histogram, SMA 20 (blue) and Bollinger Bands (grey) overlays, crosshair OHLC+volume readout and a dashed live SSE price line."),
    ("fig", "Figure 10.6", "Stock Chart Terminal (TCS – 6M candles, SMA 20 and Bollinger Bands)", "docs/screenshots/fig10_06_stock_chart.png", 94),

    ("h2", "10.6 Technical Analysis Panel"),
    ("p", "Scrolling below the chart on the stock terminal (Figure 10.7) reveals the server-side Technical Analysis panel showing the composite signal badge, visual -100 to +100 score gauge, all nine pure-Java indicator readings with votes, weights and plain-English interpretations, alongside the Quote &amp; Quick Actions card."),
    ("fig", "Figure 10.7", "Technical Analysis 9-indicator breakdown and Quote panel", "docs/screenshots/fig10_07_stock_ta.png", 94),

    ("h2", "10.7 Order Ticket (Trade Page)"),
    ("p", "On the Order Ticket page (Figure 10.8), the trader views available cash at the top right, chooses symbol, BUY/SELL side, order type, Time in Force, quantity and conditional price fields, and inspects live estimated gross value, brokerage commission and holdings in the Live Quick Quote panel."),
    ("fig", "Figure 10.8", "Order Ticket (LIMIT BUY with live brokerage estimator and Quick Quote)", "docs/screenshots/fig10_08_trade.png", 94),

    ("h2", "10.8 Order Book Page"),
    ("p", "The Order Book page (Figure 10.9) separates active resting orders (each with a CSRF-protected Cancel button) from the latest 50 historical orders displaying colour-coded FILLED, CANCELLED, REJECTED or EXPIRED status badges."),
    ("fig", "Figure 10.9", "Order Book page (open orders and order history)", "docs/screenshots/fig10_09_orders.png", 94),

    ("h2", "10.9 Trade History Page"),
    ("p", "The Trade History page (Figure 10.10) lists every fill produced by <code>MatchingService</code> with trade ID, parent order ID, timestamp, symbol, side, quantity, post-slippage fill price, gross value, brokerage commission and a one-click Export CSV button."),
    ("fig", "Figure 10.10", "Trade History page", "docs/screenshots/fig10_10_trades.png", 94),

    ("h2", "10.10 Portfolio Analytics Page"),
    ("p", "The Portfolio Analytics page summarises Total Equity, Cash Balance, Unrealized P&amp;L and Realized P&amp;L alongside the Open Holdings table and Risk &amp; Performance metrics (Sharpe ratio, max drawdown and closed-trade win rate) in Figure 10.11, followed by Sector Allocation progress bars and the interactive Equity Curve area chart in Figure 10.12."),
    ("fig", "Figure 10.11", "Portfolio Analytics – KPIs, Open Holdings and Risk & Performance", "docs/screenshots/fig10_11_portfolio.png", 86),
    ("fig", "Figure 10.12", "Portfolio Analytics – Sector Allocation and Interactive Equity Curve", "docs/screenshots/fig10_12_portfolio_equity.png", 86),

    ("h2", "10.11 Watchlist and Price Alerts Page"),
    ("p", "Figure 10.13 shows the trader’s personal watchlist receiving live SSE quote updates alongside the server-side Price Alerts table (displaying ACTIVE, TRIGGERED and CANCELLED alerts with one-click cancellation and creation forms)."),
    ("fig", "Figure 10.13", "Watchlist and Price Alerts page", "docs/screenshots/fig10_13_watchlist.png", 86),

    ("h2", "10.12 Notification Center Page"),
    ("p", "The Notification Center (Figure 10.14) displays a chronological feed of ORDER and ALERT notifications generated by the server-side engines, automatically resetting the navbar unread counter upon viewing."),
    ("fig", "Figure 10.14", "Notification Center page", "docs/screenshots/fig10_14_notifications.png", 86),

    ("h2", "10.13 Administrator Console and Trader Leaderboard"),
    ("p", "Figure 10.15 shows the role-gated Administrator Console with live engine start/pause toggle, Calm/Normal/Wild volatility switches, macro regime readout, Fire News Shock trigger, exchange activity counters, registered user table and immutable audit trail. Figure 10.16 shows the Trader Leaderboard ranking accounts by total equity and percentage return."),
    ("fig", "Figure 10.15", "Administrator Console", "docs/screenshots/fig10_15_admin.png", 86),
    ("fig", "Figure 10.16", "Trader Leaderboard (/admin/leaderboard)", "docs/screenshots/fig10_16_leaderboard.png", 86),

    ("h2", "10.14 Responsive Layout"),
    ("p", "Using CSS Grid media queries and horizontal scroll wrappers (<code>.table-wrap</code>), TradeSense adapts seamlessly to smartphone screens: the navigation bar collapses into a hamburger menu, KPI cards stack vertically and tables remain scrollable without breaking page width. Figure 10.17 shows three core pages rendered at a 390-pixel mobile width."),
    ("fig", "Figure 10.17", "Pages rendered on a 390-pixel-wide mobile screen", "docs/screenshots/fig10_17_mobile_responsive.png", 94),

    # ======================== CHAPTER 11 ========================
    ("h1", "CHAPTER 11", "TESTING"),
    ("p", "TradeSense was verified across five complementary testing layers using automated JUnit 5 suites [20] so every code change can be regression-tested repeatably. The complete suite contains <b>58 automated test cases</b>: 10 unit tests, 15 DAO/matching/portfolio integration tests against an isolated H2 test database, 10 direct schema constraint tests and 23 end-to-end HTTP system tests driving the live Apache Tomcat 11 deployment. In the final verification run, <b>all 58 tests passed with zero failures and zero errors</b>. Every “Actual output” in this chapter was emitted verbatim by the test runner and saved in <code>docs/test-results-*.txt</code>."),

    ("h2", "11.1 Test Environment and Approach"),
    ("ul", [
        "<b>Unit tests</b> (<code>src/test/java/com/tradesense/unit/TradeSenseUnitTest.java</code>) exercise all nine pure-Java technical indicators, <code>TechnicalAnalysisService</code>, <code>PasswordHasher</code>, slippage/commission math and <code>CandleJson</code> without needing a database or servlet container.",
        "<b>Integration tests</b> (<code>.../integration/TradeSenseIntegrationTest.java</code>) execute against an isolated in-memory H2 database (<code>MODE=MySQL</code>) recreated from <code>schema.sql</code> and reset before every test, verifying DAOs, all five order types, optimistic-locking concurrency, average-cost accounting, price alerts and portfolio analytics.",
        "<b>Database constraint tests</b> (<code>.../integration/DatabaseConstraintTest.java</code>) issue direct SQL violations against the live H2 schema to confirm primary, unique and foreign key integrity independent of Java code.",
        "<b>System tests</b> (<code>.../system/TradeSenseSystemTest.java</code>) use Java 21’s <code>HttpClient</code> with a cookie store and CSRF token extraction to drive 23 end-to-end black-box scenarios against <code>http://localhost:8080/tradesense</code>.",
        "<b>User interface tests</b> inspect all 17 live rendered views in headless Chromium at both 1366 × 768 desktop and 390 × 780 mobile resolutions."
    ]),
    ("p", "Executing <code>mvn test</code> ran all 35 unit, integration and DB constraint tests in 2.78 seconds (35 passed, 0 failed); executing <code>TradeSenseSystemTest</code> against Tomcat 11 completed all 23 end-to-end HTTP tests in 4.09 seconds (23 passed, 0 failed)."),

    ("h2", "11.2 Unit Testing"),
    ("p", "Unit tests validate every quantitative indicator, cryptographic helper and pricing utility in isolation. Code 11.1 illustrates the Wilder RSI unit test, and Table 11.1 summarises all 10 unit test cases."),
    ("code", "Code 11.1", "Unit test UT-03 from TradeSenseUnitTest.java",
"""@Test
@DisplayName("UT-03 Wilder RSI(14) bounds on monotonic uptrend and downtrend")
void ut03Rsi() {
    Rsi up = new Rsi(14);
    Rsi down = new Rsi(14);
    double upVal = Double.NaN, downVal = Double.NaN;
    for (int i = 0; i < 20; i++) {
        upVal = up.push(100 + i * 2.0);
        downVal = down.push(200 - i * 2.0);
    }
    assertEquals(100.0, upVal, 1e-6);
    assertEquals(0.0, downVal, 1e-6);
}"""),
    ("table", "Table 11.1", "Unit test cases",
     ["ID", "Test scenario", "Input", "Expected output", "Actual output (recorded)", "Status"],
     [
         ["UT-01", "SMA(3) rolling window", "10, 20, 30, 40", "NaN, NaN, 20.0, 30.0", "sma[3]=20.0, sma[4]=30.0", "Pass"],
         ["UT-02", "EMA(3) exponential smoothing", "100, 110, 120 (α=0.5)", "100.0, 105.0, 112.5", "e1=100.0, e2=105.0, e3=112.5", "Pass"],
         ["UT-03", "Wilder RSI(14) bounds", "20 rising & 20 falling bars", "Uptrend 100.0; downtrend 0.0", "uptrend RSI=100.0, downtrend RSI=0.0", "Pass"],
         ["UT-04", "MACD(12,26,9) sign", "45 rising & 45 falling bars", "Uptrend >0; downtrend <0", "uptrend macd=19.74 hist=0.54 | downtrend -19.74 hist=-0.54", "Pass"],
         ["UT-05", "Bollinger Bands(20,2)", "20 alternating 100/110 bars", "mid 105, upper 115, lower 95", "mid=105.00, upper=115.00, lower=95.00", "Pass"],
         ["UT-06", "Wilder ATR(14) & Stochastic", "25 bars H=c+4, L=c-4", "ATR=8.00; %K,%D in [0,100]", "ATR(14)=8.00, Stoch %K=80.95 %D=80.95", "Pass"],
         ["UT-07", "OBV sign & VWAP weighting", "2 bars with volumes 1k, 3k", "OBV 2000->1500; VWAP 107.50", "OBV=2000 -> 1500 | VWAP=107.50", "Pass"],
         ["UT-08", "TechnicalAnalysisService", "80 bullish & 80 bearish bars", "9 readings; bull>0, bear<0", "bull score=10.0 (9 readings) | bear score=-10.0", "Pass"],
         ["UT-09", "PBKDF2 salted hashing", "“TradeSense@2026” hashed 2×", "Salts differ; verify true; wrong case false", "pbkdf2:210000:..., hashesDiffer=true, wrongCase=false", "Pass"],
         ["UT-10", "Slippage, commission & CandleJson", "px=1000; gross 5k/100k; 2 dup-date bars", "1000.80/999.20; ₹5/₹50; ISO date", "buyPx=1000.80, sellPx=999.20, comm=5/50, time=\"2026-11-25\"", "Pass"],
     ], [7, 19, 17, 19, 29, 9], 8.0),

    ("h2", "11.3 Integration Testing"),
    ("p", "Integration tests verify DAOs, HikariCP, H2 SQL statements, <code>MatchingService</code> and <code>PortfolioService</code> working together across all order types, average-cost settlement, concurrency control, expiry jobs and risk metrics (Table 11.2)."),
    ("table", "Table 11.2", "Integration test cases (DAO, matching engine and database)",
     ["ID", "Test scenario", "Input", "Expected output", "Actual output (recorded)", "Status"],
     [
         ["IT-01", "User storage & email lookup", "trader1, aarav@tradesense.local", "₹10L cash, pbkdf2:210000 hash", "id=1, user=trader1, cash=1000000.0, hashPrefix=pbkdf2:210000", "Pass"],
         ["IT-02", "Batch candle insert & sort", "3 daily TCS bars", "3 bars returned oldest-first", "inserted=3, fetched=3, firstClose=3800.0, lastClose=3850.0", "Pass"],
         ["IT-03", "MARKET BUY fill mechanics", "BUY 10 TCS @ 3800", "0.08% slip, 0.05% comm, cash debited", "status=FILLED, fillPx=3803.05, qty=10, cash=961950.48, comm=19.02", "Pass"],
         ["IT-04", "Average-cost BUY averaging", "10 INFY @ 1600 + 10 @ 1700", "qty=20, avgCost=1650.00", "qty=20, avgCost=1650.00 (expected 1650.00)", "Pass"],
         ["IT-05", "Full SELL realized P&L", "Buy 10 @ 1600, sell 10 @ 1700", "0 holdings, realized ₹991.50, win 100%", "openHoldings=0, realizedPnl=991.50, winRate=100.0%", "Pass"],
         ["IT-06", "LIMIT BUY trigger", "Limit 3700; ticks 3800 -> 3690", "OPEN at 3800; FILLED @ 3690", "at 3800 -> OPEN; at 3690 -> FILLED, tradePrice=3690.0", "Pass"],
         ["IT-07", "LIMIT SELL trigger", "Limit 3900; ticks 3800 -> 3920", "OPEN at 3800; FILLED @ 3920", "at 3800 -> OPEN; at 3920 -> FILLED", "Pass"],
         ["IT-08", "STOP_LIMIT dual check", "Stop 1550, Lim 1540; 1530 -> 1545", "OPEN at 1530; FILLED at 1545", "at 1530 -> OPEN (below limit 1540); at 1545 -> FILLED", "Pass"],
         ["IT-09", "TRAILING_STOP ratchet", "2% trail; 1700->2000->1950", "Ratchet 2000 OPEN; fill @ 1950", "peakRatchet=2000.00 -> OPEN; pullback 1950 -> FILLED", "Pass"],
         ["IT-10", "Concurrent fill race (2 threads)", "2 threads fill same order #1", "1 succeeds, 1 conflicts, 1 trade", "succeeded=1, conflicted=1, trades=1, orderVersion=1", "Pass"],
         ["IT-11", "Execution-time funds guard", "Cash ₹1000; BUY 10 TCS", "Order REJECTED, cash untouched", "filled=false, status=REJECTED, cashUnchanged=1000.0", "Pass"],
         ["IT-12", "Execution-time holdings guard", "0 TCS held; SELL 5 TCS", "Order REJECTED", "filled=false, status=REJECTED", "Pass"],
         ["IT-13", "Order cancellation blocks fill", "Cancel OPEN order, then fill", "CANCELLED; post-cancel fill false", "cancelledRows=1, postCancelFill=false, status=CANCELLED", "Pass"],
         ["IT-14", "DAY order 24h expiry", "26h-old DAY & GTC orders", "DAY EXPIRED, GTC stays OPEN", "expiredCount=1, dayStatus=EXPIRED, gtcStatus=OPEN", "Pass"],
         ["IT-15", "Watchlist, alerts & portfolio", "2 watched, alert hit, 2 sectors", "TRIGGERED alert, sector % > 60%", "watchlist=2, alert=TRIGGERED, metricsAvailable=true, IT 69.1%", "Pass"],
     ], [7, 19, 17, 18, 30, 9], 8.0),

    ("h3", "Concurrency test"),
    ("p", "Test IT-10 (Code 11.2) verifies TradeSense’s most critical transactional invariant: preventing double execution when two concurrent threads attempt to fill the same order simultaneously. Both threads read identical snapshots of order #1 (<code>version = 0</code>), wait on a <code>CountDownLatch</code> and invoke <code>MatchingService.fillOrder()</code> at the exact same instant. Because <code>OrderDao.updateStateOptimistic()</code> predicates on <code>WHERE id=? AND version=?</code>, exactly one thread succeeds (bumping <code>version</code> to 1), the second sees 0 rows updated and aborts, and only one trade row is stored."),
    ("code", "Code 11.2", "IT-10 – two threads racing to fill the same order simultaneously",
"""ExecutorService pool = Executors.newFixedThreadPool(2);
CountDownLatch go = new CountDownLatch(1);
AtomicInteger succeeded = new AtomicInteger(), conflicted = new AtomicInteger();
Future<?> f1 = pool.submit(() -> {
    try { go.await(); } catch (InterruptedException ignored) {}
    if (matchingService.fillOrder(snapshot1, 3800.0, 10)) succeeded.incrementAndGet();
    else conflicted.incrementAndGet();
});
Future<?> f2 = pool.submit(() -> {
    try { go.await(); } catch (InterruptedException ignored) {}
    if (matchingService.fillOrder(snapshot2, 3800.0, 10)) succeeded.incrementAndGet();
    else conflicted.incrementAndGet();
});
go.countDown(); f1.get(); f2.get(); pool.shutdown();
assertEquals(1, succeeded.get());
assertEquals(1, conflicted.get());
assertEquals(1, tradeDao.countByUser(traderId));"""),

    ("h2", "11.4 System Testing"),
    ("p", "System testing exercises the live Apache Tomcat 11 deployment as a black box over HTTP. Every test parses the session CSRF token from rendered HTML, sends real GET/POST requests with cookies and inspects HTTP status codes, redirect targets, SSE streams and response bodies (Table 11.3)."),
    ("table", "Table 11.3", "System test cases (end-to-end over HTTP)",
     ["ID", "Test scenario", "Input", "Expected output", "Actual output (recorded)", "Status"],
     [
         ["ST-01", "Root URL redirect", "GET / without session", "302 to /login", "HTTP 302 -> /tradesense/login", "Pass"],
         ["ST-02", "Protected page redirect", "GET /portfolio without session", "302 to /login?next=%2Fportfolio", "HTTP 302 -> /tradesense/login?next=%2Fportfolio", "Pass"],
         ["ST-03", "Registration validation", "name A, user ab, bad email, pwd 123", "HTTP 200 with validation errors", "HTTP 200, errorsPresent=true", "Pass"],
         ["ST-04", "Successful registration", "Valid Priya Nair account", "302 to /login", "HTTP 302 -> /tradesense/login", "Pass"],
         ["ST-05", "Duplicate email refused", "Same email in upper case", "HTTP 200, already exists error", "HTTP 200, refused=true", "Pass"],
         ["ST-06", "Wrong password", "Valid user, wrong password", "HTTP 200 generic invalid error", "HTTP 200, msg=true", "Pass"],
         ["ST-07", "SQL injection in login", "username = ' OR '1'='1", "HTTP 200 rejected as data", "HTTP 200, rejected=true", "Pass"],
         ["ST-08", "Successful login", "Valid credentials + CSRF", "302 to /dashboard; name shown", "login HTTP 302 -> /dashboard; dash HTTP 200", "Pass"],
         ["ST-09", "POST without CSRF", "POST /watchlist/add no token", "HTTP 403 Forbidden", "HTTP 403", "Pass"],
         ["ST-10", "Market screener loads", "GET /market", "HTTP 200 with 20 NSE rows", "HTTP 200, stocksRendered=20", "Pass"],
         ["ST-11", "Stock terminal & OHLC API", "GET /stock/TCS & /api/ohlc/TCS", "200, 9 TA indicators, JSON bars", "/stock/TCS HTTP 200, TA=true, ohlcBytes=2559", "Pass"],
         ["ST-12", "SSE stream valid JSON", "GET /stream/market", "event: snapshot, valid JSON", "event: snapshot | dataLen=1744, noDoubleComma=true", "Pass"],
         ["ST-13", "MARKET BUY end-to-end", "POST /orders BUY 5 INFY, wait 2.5s", "302; fill in /trades & /portfolio", "orderPost=302, tradeLogged=true, holdingInPortfolio=true", "Pass"],
         ["ST-14", "LIMIT BUY & cancellation", "POST LIMIT ₹100; POST /orders/cancel", "Resting OPEN then CANCELLED", "placedOrderId=41, cancelStatus=302, nowCancelled=true", "Pass"],
         ["ST-15", "Insufficient funds blocked", "BUY 5000 MARUTI", "302 + flash Insufficient funds", "post=302, errorShown=true", "Pass"],
         ["ST-16", "Short selling blocked", "SELL 10 unheld WIPRO", "302 + flash short selling error", "post=302, shortBlocked=true", "Pass"],
         ["ST-17", "Watchlist & price alerts", "Add RELIANCE, alert ₹99999, remove", "Added, alert saved, removed", "added=true, alertSet=true, removed=true", "Pass"],
         ["ST-18", "Notifications & CSV export", "GET /notifications & /portfolio/export", "200 + CSV header", "notifHTTP=200, csvHeader=true", "Pass"],
         ["ST-19", "Trader blocked from admin", "GET /admin as TRADER", "HTTP 403 Forbidden", "GET /admin as trader -> HTTP 403", "Pass"],
         ["ST-20", "XSS escaping test", "fullName = <script>alert(1)</script>", "HTML-escaped; no raw script tag", "escapedPresent=true, rawScriptPresent=false", "Pass"],
         ["ST-21", "Admin console & leaderboard", "Login admin; GET /admin & leaderboard", "HTTP 200 on both pages", "/admin HTTP 200, /admin/leaderboard HTTP 200", "Pass"],
         ["ST-22", "Admin volatility & news", "POST wild -> news -> normal", "Mode toggled & NEWS_FIRED logged", "toggled WILD->NORMAL, auditHasNews=true", "Pass"],
         ["ST-23", "POST logout", "POST /logout; GET /dashboard", "302 home; dashboard requires login", "logout=302, postLogoutDashboard=302 -> /login?next=%2Fdashboard", "Pass"],
     ], [7, 18, 18, 18, 30, 9], 7.8),

    ("h2", "11.5 Functional Testing"),
    ("p", "Functional testing confirms that every functional requirement defined in Chapter 6 (Table 6.1) is backed by executable automated assertions. Table 11.4 traces each requirement FR-1 through FR-12 to the unit, integration and end-to-end HTTP test cases that exercise it; all twelve requirements are verified as Met."),
    ("table", "Table 11.4", "Traceability of functional requirements to test cases",
     ["Requirement", "Description (short)", "Verified by", "Result"],
     [
         ["FR-1", "Registration, login, PBKDF2 hashing and logout", "ST-01 to ST-08, ST-23, IT-01, UT-09", "Met"],
         ["FR-2", "Trading Cockpit KPIs, TS-20 index and live SSE tape", "ST-08, ST-12", "Met"],
         ["FR-3", "Market Screener search and 9-sector chips", "ST-10", "Met"],
         ["FR-4", "Candlestick chart, 5 timeframes and overlays", "ST-11, UT-10, IT-02", "Met"],
         ["FR-5", "9 pure-Java technical indicators and composite score", "UT-01 to UT-08, ST-11", "Met"],
         ["FR-6", "5 order types, validation and buying-power/holdings check", "ST-13 to ST-16, IT-06 to IT-09", "Met"],
         ["FR-7", "Server-side matching, slippage, brokerage & optimistic lock", "IT-03, IT-10, IT-11, IT-12, UT-10", "Met"],
         ["FR-8", "Order book, cancellation, DAY expiry and trade history", "ST-13, ST-14, IT-13, IT-14", "Met"],
         ["FR-9", "Portfolio P&L, Sharpe, drawdown, win rate, sector & CSV", "IT-04, IT-05, IT-15, ST-13, ST-18", "Met"],
         ["FR-10", "Watchlist, server-side price alerts and notifications", "IT-15, ST-17, ST-18", "Met"],
         ["FR-11", "Admin engine start/pause, volatility modes and news shocks", "ST-21, ST-22", "Met"],
         ["FR-12", "Admin metrics, user roster, Trader Leaderboard and audit log", "ST-19, ST-21, ST-22", "Met"],
     ], [15, 43, 32, 10], 8.8),

    ("h2", "11.6 Database Testing"),
    ("p", "Database testing confirms that the relational schema protects data integrity independently of Java controller validation. In addition to the DAO integration tests in Table 11.2, ten direct SQL constraint tests in <code>DatabaseConstraintTest</code> (Table 11.5) were executed against H2 in MySQL compatibility mode to attempt invalid insertions and parent deletions."),
    ("table", "Table 11.5", "Direct database constraint tests",
     ["ID", "Operation attempted", "Expected result", "Actual result (H2 message)"],
     [
         ["DB-01", "Insert second user with existing username", "Rejected (UNIQUE)", "Unique index violation on USERS(USERNAME)"],
         ["DB-02", "Insert second user with existing email", "Rejected (UNIQUE)", "Unique index violation on USERS(EMAIL)"],
         ["DB-03", "Insert duplicate stock symbol TCS", "Rejected (PK)", "Primary key violation on STOCKS(SYMBOL)"],
         ["DB-04", "Insert order for non-existent user 999", "Rejected (FK)", "Referential integrity violation: FK_ORDER_USER"],
         ["DB-05", "Insert order for non-existent stock NOSTOCK", "Rejected (FK)", "Referential integrity violation: FK_ORDER_STOCK"],
         ["DB-06", "Insert trade for non-existent order 999", "Rejected (FK)", "Referential integrity violation: FK_TRADE_ORDER"],
         ["DB-07", "Insert position for non-existent stock FAKE", "Rejected (FK)", "Referential integrity violation: FK_POS_STOCK"],
         ["DB-08", "Insert price alert for non-existent user 999", "Rejected (FK)", "Referential integrity violation: FK_ALERT_USER"],
         ["DB-09", "Insert duplicate candle (TCS, 1d, same ts)", "Rejected (PK)", "Primary key violation on CANDLES(SYMBOL, BAR_INTERVAL, TS)"],
         ["DB-10", "Delete user 1 who has existing orders", "Rejected (FK)", "Referential integrity violation: FK_ORDER_USER"],
     ], [8, 35, 17, 40], 8.4),
    ("p", "Every attempt to store duplicate accounts, duplicate historical bars or orphaned orders, trades, positions and alerts was rejected immediately by the database engine, and parent account deletion was blocked while dependent order records existed."),

    ("h2", "11.7 User Interface Testing"),
    ("p", "All 14 JSP views were inspected programmatically and visually in headless Chromium at both 1366 × 768 desktop and 390 × 780 mobile dimensions (Chapter 10). Automated Playwright checks confirmed that candlestick charts, Bollinger/SMA/EMA/VWAP overlays, equity curves, live SSE price flashes, sector filter chips, validation banners and responsive hamburger navigation rendered cleanly with zero console errors, zero horizontal page overflow and zero unescaped markup."),
    ("ul", [
        "<b>Desktop layout (1366 × 768):</b> verified multi-column grids on the Trading Cockpit, Order Ticket, Stock Terminal, Portfolio Analytics and Admin Console without clipped text or overlapping cards.",
        "<b>Mobile layout (390 × 780):</b> verified collapsible hamburger navigation, single-column KPI card stacking and horizontally scrollable tables via <code>.table-wrap</code> across Dashboard, Market Screener and Portfolio views.",
        "<b>Client-side security &amp; XSS:</b> system test ST-20 confirmed that <code>&lt;script&gt;alert(1)&lt;/script&gt;</code> entered as a user display name is rendered literally as escaped text via JSTL <code>&lt;c:out&gt;</code>."
    ]),
    ("p", "After final refinement and verification, all 58 automated test cases across all five testing layers passed without a single failure, error or skipped test."),
    ("p", "<b>Testing Limitations:</b> Automated verification ran on a single local Windows 11 machine using headless Chromium and Java HttpClient. Cross-browser rendering on Safari/Firefox, physical smartphone testing and sustained multi-user internet load testing are recommended for future production deployment."),

    # ======================== CHAPTER 12 ========================
    ("h1", "CHAPTER 12", "RESULTS AND DISCUSSION"),
    ("p", "This chapter evaluates what TradeSense achieves based exclusively on observed runtime evidence: the 58 automated JUnit 5 tests in Chapter 11, the 17 live application screenshots in Chapter 10 and the localhost latency benchmark recorded in Section 12.7."),

    ("h2", "12.1 Successful Implementation of the System"),
    ("p", "TradeSense was built and deployed on Apache Tomcat 11.0.25 as a complete Advanced Java web application consisting of 44 main Java classes (4,399 lines), 16 JSP/tag files (1,328 lines), an eleven-table relational schema (134 lines), custom dark-terminal styling and two front-end scripts. All four core syllabus technologies — Jakarta Servlets (async SSE + AuthFilter), JSP/JSTL + custom tags, raw JDBC + HikariCP, and Spring 6 MVC/JdbcTemplate/Transactions/Scheduling — operate cohesively inside one WAR. All 58 automated tests passed and every functional requirement FR-1 through FR-12 was verified."),

    ("h2", "12.2 Real-Time Market Streaming and Screener"),
    ("p", "<code>MarketStreamServlet</code> delivers valid UTF-8 JSON SSE frames every ~1.5 seconds (ST-12), keeping the TS-20 index, Top Gainers/Losers/Most Active cards, Dashboard tape, Watchlist and Stock Terminal live price line synchronised without full page refreshes. During NSE trading hours the engine polls Yahoo Finance off-thread; after hours it transitions transparently to the multi-factor GBM simulator and updates the feed badge honestly. On the Market Screener (Figure 10.4–10.5), all 20 NSE stocks render with accurate market capitalizations and filter instantaneously by text and sector chip."),

    ("h2", "12.3 Order Matching and Portfolio Accounting"),
    ("p", "End-to-end and integration tests verified every order-engine and accounting rule:"),
    ("ul", [
        "MARKET BUY orders execute on the next engine tick with 0.08% adverse slippage rounded to ₹0.05 ticks and 0.05% brokerage (min ₹5.00), updating positions and cash atomically (IT-03, ST-13).",
        "LIMIT, STOP, STOP_LIMIT and TRAILING_STOP orders rest OPEN until exact price-cross or pullback triggers occur, with trailing stops ratcheting peak references cleanly (IT-06 to IT-09).",
        "Under simultaneous two-thread fill contention (IT-10), optimistic locking (<code>version</code> column) ensured exactly one fill committed and zero duplicate trades were recorded.",
        "Execution-time cash/holdings checks reject overdrafts and unheld short sells cleanly (IT-11, IT-12, ST-15, ST-16), while average-cost accounting preserves realized P&amp;L even after positions close completely to zero shares (IT-04, IT-05).",
        "Portfolio Analytics renders live equity curves, Sharpe ratio, max drawdown, win rate, sector allocation percentages and downloads complete CSV trade ledgers (IT-15, ST-18, Figure 10.11)."
    ]),

    ("h2", "12.4 Technical Analysis Engine"),
    ("p", "All nine streaming pure-Java indicators passed exact mathematical assertions (UT-01 to UT-08), including canonical Wilder smoothing for RSI(14) and ATR(14), population standard deviation for Bollinger Bands(20,2) and chronological cumulative VWAP/OBV. On live stock pages (Figure 10.7), the engine computes all nine readings over up to 260 daily bars in under 5 ms total server render time."),

    ("h2", "12.5 Database Connectivity and Integrity"),
    ("p", "Raw JDBC DAOs (<code>UserDao</code>, <code>StockDao</code>, <code>CandleDao</code>) and Spring <code>JdbcTemplate</code> DAOs (<code>OrderDao</code>, <code>TradeDao</code>, <code>PositionDao</code>, <code>MiscDao</code>) share a 20-connection HikariCP pool cleanly. All 10 direct schema constraint tests (Table 11.5) confirmed that duplicate usernames/emails, duplicate candles and invalid foreign key references are rejected at the database layer itself."),

    ("h2", "12.6 User and Administrator Management"),
    ("p", "Salted PBKDF2-HMAC-SHA256 hashing (210k iterations), session-ID rotation, HttpOnly cookies, CSRF synchronizer tokens (ST-09), SQL parameterisation (ST-07) and JSTL output escaping (ST-20) protect every user flow. Non-admin traders attempting to access <code>/admin</code> receive HTTP 403 (ST-19), whereas administrators can switch volatility modes, fire corporate news shocks, view the ranked Trader Leaderboard and audit every system event (ST-21, ST-22)."),

    ("h2", "12.7 System Performance"),
    ("p", "Server response times were measured on the development machine (Table 5.3) with Apache Tomcat 11 and embedded H2 running locally. After 10 warm-up requests, <code>PerformanceBenchmarkTest</code> timed 100 consecutive GET requests per endpoint and 30 consecutive CSRF-authenticated order submissions. Table 12.1 summarises the observed latencies."),
    ("table", "Table 12.1", "Measured server response times on localhost (milliseconds)",
     ["Request", "Requests timed", "Mean (ms)", "Median (ms)", "95th percentile (ms)", "Maximum (ms)"],
     [
         ["Dashboard (GET /dashboard)", "100", "7.0", "6.9", "9.3", "11.6"],
         ["Market Screener (GET /market)", "100", "3.3", "3.3", "4.2", "5.4"],
         ["Stock Terminal + 9-Indicator TA (GET /stock/TCS)", "100", "4.3", "4.1", "5.5", "8.1"],
         ["Portfolio Analytics (GET /portfolio)", "100", "4.5", "4.4", "6.0", "8.3"],
         ["Quotes JSON API (GET /api/quotes)", "100", "2.2", "2.2", "3.3", "3.8"],
         ["Place Limit Order (POST /orders)", "30", "3.6", "3.5", "4.4", "5.2"],
     ], [36, 13, 12, 13, 14, 12], 9.0),
    ("p", "Every measured endpoint averaged <b>under 7.1 ms</b>, with a worst-case maximum of 11.6 ms across all 530 timed requests. Even full stock-terminal rendering — fetching up to 260 daily candles from H2, computing all nine pure-Java technical indicators and serialising chart JSON — averaged just 4.3 ms. HikariCP connection reuse and indexed queries keep application overhead negligible."),
    ("note", "How to read these figures:",
     "These latencies were captured on localhost with no wide-area network latency, single-client sequential requests and the 20-stock NSE universe. They confirm minimal server-side processing overhead; multi-user internet concurrency and larger ticker universes would require dedicated load testing (e.g., JMeter or k6)."),

    ("h2", "12.8 Discussion"),
    ("p", "The results demonstrate that a realistic, responsive real-time trading simulator can be engineered cleanly with standard Advanced Java technologies without heavy microservices or external message brokers. The combination of Jakarta Servlet async SSE, pure-Java Wilder/Bollinger technical analysis, optimistic-locking transactional matching and HikariCP pooling satisfies every functional and non-functional goal in Chapter 2. Crucially, concurrency safety was verified under real multi-threaded contention (IT-10) using a single relational <code>version</code> predicate inside Spring <code>@Transactional</code> boundaries rather than fragile application-level mutexes."),
    ("p", "Compared with commercial brokerages [3], TradeSense intentionally omits real capital routing, Level-2 order-book depth and derivatives so learners can focus safely on equity strategy, conditional orders and portfolio risk discipline. Compared with pure live-feed demos that freeze outside NSE hours (09:15–15:30 IST), the correlated multi-factor GBM fallback keeps all 20 stocks, charts, alerts and matching rules active 24/7 while transparently displaying the feed source badge at all times."),

    # ======================== CHAPTER 13 ========================
    ("h1", "CHAPTER 13", "LIMITATIONS AND FUTURE SCOPE"),
    ("p", "TradeSense is an academic paper trading platform with documented scope boundaries for future work."),

    ("h2", "13.1 Limitations"),
    ("ol", [
        "<b>Simulated Capital Only:</b> All ₹10,00,000 balances are virtual; no real brokerage or settlement occurs.",
        "<b>Price-Cross Matching Only:</b> Orders fill at last-traded prices rather than Level-2 bid/ask depth queues.",
        "<b>20-Stock NSE Universe:</b> Coverage focuses on 20 NSE blue-chip equities rather than all 2,000+ NSE stocks.",
        "<b>No Short Selling or Derivatives:</b> Sells require owned shares; margin leverage and F&amp;O are excluded.",
        "<b>Public Yahoo Feed Dependency:</b> Live quotes use Yahoo’s free endpoint (backed by batching and GBM).",
        "<b>Single-Node Deployment:</b> Embedded H2 and <code>MarketEngine</code> run on one Tomcat node without clustering.",
        "<b>In-App Notifications Only:</b> Alerts and fills appear in-app rather than via email, SMS or webhooks.",
        "<b>Localhost Benchmark Scope:</b> Latencies were measured locally rather than on a multi-user cloud cluster."
    ]),

    ("h2", "13.2 Future Scope"),
    ("ol", [
        "<b>Expanded Market Coverage:</b> Support NIFTY 50 / NIFTY 500 universes, ETFs and admin symbol onboarding.",
        "<b>Level-2 Order Book &amp; Partial Fills:</b> Add simulated multi-level bid/ask depth with price-time priority.",
        "<b>Strategy Backtesting Engine:</b> Let traders backtest indicator rules (e.g., RSI &lt; 30 and MACD cross).",
        "<b>Short Selling &amp; Intraday Margin:</b> Add margin accounts with square-off rules and borrow accounting.",
        "<b>Standalone DB &amp; Redis Pub/Sub:</b> Migrate H2 to PostgreSQL/MySQL 8.0 and fan out ticks via Redis.",
        "<b>Multi-Channel Alert Delivery:</b> Dispatch email, SMS or webhook alerts when triggers or fills occur.",
        "<b>AI-Assisted Trade Journaling:</b> Provide automated post-trade insights on exits and sector concentration.",
        "<b>Native Mobile Companion App:</b> Expose authenticated JSON/SSE APIs to an Android/iOS trading client."
    ]),
    ("p", "These improvements can evolve TradeSense into a scalable financial-literacy and strategy sandbox."),

    # ======================== CHAPTER 14 ========================
    ("h1", "CHAPTER 14", "CONCLUSION"),
    ("p", "The TradeSense project set out to solve the fragmentation and financial risk faced by aspiring Indian equity traders by uniting real-time NSE quotes, interactive candlestick charting, quantitative technical analysis, multi-type order execution and portfolio risk analytics in one safe web platform. TradeSense achieves this end-to-end as a complete Advanced Java web application running on Apache Tomcat 11."),

    ("h2", "14.1 Project Achievements"),
    ("p", "The platform delivers the full paper-trading lifecycle: secure registration with ₹10,00,000 paper capital, a live SSE-powered Trading Cockpit and 20-stock Market Screener, TradingView Lightweight Charts with five timeframes and four overlays, nine pure-Java technical indicators with weighted composite scoring, five order types (MARKET, LIMIT, STOP, STOP_LIMIT, TRAILING_STOP) with slippage and brokerage modelling, transactional optimistic-locking settlement, average-cost portfolio analytics with equity curves and CSV exports, watchlists, server-side price alerts and a role-gated Admin Console with Trader Leaderboard and audit trail. All twelve functional requirements were met and all 58 JUnit 5 tests passed."),

    ("h2", "14.2 Technical Implementation"),
    ("p", "TradeSense integrates the entire Advanced Java ecosystem cleanly: Jakarta Servlet 6.0 async SSE streaming, a centralised security/CSRF filter, scriptlet-free JSP/JSTL views with a reusable custom tag file, raw-JDBC DAOs alongside Spring 6 <code>JdbcTemplate</code> repositories over one HikariCP pool, hybrid XML + JavaConfig Spring contexts, declarative <code>@Transactional</code> fills guarded by optimistic locking, and <code>@Scheduled</code> background jobs. Defence-in-depth security protects every route via salted PBKDF2-HMAC-SHA256 hashing (210k iterations), session rotation, HttpOnly cookies, CSRF synchronizer tokens, parameterised SQL and output escaping."),

    ("h2", "14.3 Benefits and Practical Applications"),
    ("p", "For students and first-time retail investors, TradeSense replaces guesswork and risky live experimentation with structured, cost-aware practice and objective risk metrics. For university finance clubs, workshops and trading competitions, the Admin Console’s volatility modes, news-shock simulator and live Trader Leaderboard provide a turnkey classroom and hackathon environment."),

    ("h2", "14.4 Learning Outcomes"),
    ("p", "Engineering, debugging, testing and benchmarking TradeSense end-to-end provided deep hands-on mastery of enterprise Java web architecture, asynchronous server push (SSE), financial mathematics (multi-factor GBM, Wilder smoothing, average-cost P&amp;L, Sharpe ratio and drawdown), optimistic concurrency control under multi-threaded contention, web security and multi-tier automated testing — while reinforcing the discipline of documenting scope limits transparently."),
]

REFERENCES = [
    "[1] B. M. Barber and T. Odean, “Trading is hazardous to your wealth: The common stock investment performance of individual investors,” Journal of Finance, vol. 55, no. 2, pp. 773–806, 2000.",
    "[2] B. M. Barber and T. Odean, “Online investors: Do the slow die first?,” Review of Financial Studies, vol. 15, no. 2, pp. 455–488, 2002.",
    "[3] L. Harris, Trading and Exchanges: Market Microstructure for Practitioners. New York: Oxford University Press, 2003.",
    "[4] J. W. Wilder Jr., New Concepts in Technical Trading Systems. Greensboro, NC: Trend Research, 1978.",
    "[5] J. Bollinger, Bollinger on Bollinger Bands. New York: McGraw-Hill, 2001.",
    "[6] W. F. Sharpe, “Mutual fund performance,” Journal of Business, vol. 39, no. 1, pp. 119–138, 1966.",
    "[7] J. C. Hull, Options, Futures, and Other Derivatives, 11th ed. Harlow: Pearson Education, 2022.",
    "[8] G. E. Krasner and S. T. Pope, “A cookbook for using the model-view-controller paradigm,” Journal of Object-Oriented Programming, vol. 1, no. 3, pp. 26–49, 1988.",
    "[9] Eclipse Foundation, Jakarta Servlet Specification 6.0, 2022.",
    "[10] Eclipse Foundation, Jakarta Server Pages Specification 3.1, 2022.",
    "[11] Eclipse Foundation, Jakarta Standard Tag Library Specification 3.0, 2022.",
    "[12] VMware / Broadcom, Spring Framework 6.2 Reference Documentation, 2025.",
    "[13] Oracle, Java SE 21 API and JDBC 4.3 Specification Documentation.",
    "[14] Apache Software Foundation, Apache Tomcat 11.0 Documentation.",
    "[15] H2 Database Engine, H2 2.2 Documentation and MySQL Compatibility Mode Guide.",
    "[16] TradingView, Lightweight Charts v4 Open-Source Documentation. Available: https://tradingview.github.io/lightweight-charts/",
    "[17] WHATWG, HTML Living Standard – Server-Sent Events (EventSource API).",
    "[18] M. S. Turan et al., Recommendation for Password-Based Key Derivation (PBKDF2), NIST Special Publication 800-132, 2010.",
    "[19] OWASP Foundation, Cross-Site Request Forgery Prevention Cheat Sheet & Password Storage Cheat Sheet.",
    "[20] JUnit Team, JUnit 5 User Guide (junit-jupiter 5.10).",
    "[21] B. Wooldridge, HikariCP High-Performance JDBC Connection Pool Documentation.",
    "[22] National Stock Exchange of India (NSE), Market Timings and Equity Segment Overview. Available: https://www.nseindia.com/",
]
