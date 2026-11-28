"""
TradeSense Project Report - Part 1 Content (Front Matter + Chapters 1 to 7).
Exact structural, stylistic, and tonal mirror of the NIET SmartPark reference report.
Every technical fact, table, schema, and code excerpt belongs 100% to TradeSense.
"""

METADATA = {
    "title_upper": "TRADESENSE – REAL-TIME PAPER TRADING AND\nANALYTICS PLATFORM",
    "title_inline": "TradeSense – Real-Time Paper Trading and Analytics Platform",
    "course": "ADVANCED JAVA PROGRAMMING (BCSE0551/BCSEH0551/\nBMICSE0551)",
    "semester": "Vth SEMESTER",
    "branch": "COMPUTER SCIENCE & ENGINEERING",
    "branch_title": "Computer Science & Engineering",
    "students": [
        ("Riddhi Vinayak Garg", "2401330100276"),
        ("Prateek Singh Pal", "2401330100253"),
    ],
    "supervisor": "Mr. Ibrar Ahmed",
    "supervisor_designation": "Assistant Professor , CSE",
    "hod": "Dr. Tripti Sharma",
    "institute": "NOIDA INSTITUTE OF ENGINEERING AND TECHNOLOGY",
    "institute_title": "Noida Institute of Engineering and Technology, Greater Noida",
    "university": "DR. A.P.J. ABDUL KALAM TECHNICAL UNIVERSITY, LUCKNOW",
    "session": "2026–2027",
    "month_year": "November, 2026",
}

ABBREVIATIONS = [
    ("API", "Application Programming Interface"),
    ("ATR", "Average True Range"),
    ("CRUD", "Create, Read, Update and Delete"),
    ("CSRF", "Cross-Site Request Forgery"),
    ("CSS", "Cascading Style Sheets"),
    ("CSV", "Comma-Separated Values"),
    ("DAO", "Data Access Object"),
    ("DFD", "Data Flow Diagram"),
    ("EL", "Expression Language"),
    ("EMA", "Exponential Moving Average"),
    ("ER", "Entity Relationship"),
    ("GBM", "Geometric Brownian Motion"),
    ("HTML", "HyperText Markup Language"),
    ("HTTP", "HyperText Transfer Protocol"),
    ("IDE", "Integrated Development Environment"),
    ("JDBC", "Java Database Connectivity"),
    ("JDK", "Java Development Kit"),
    ("JSON", "JavaScript Object Notation"),
    ("JSP", "JavaServer Pages (Jakarta Server Pages)"),
    ("JSTL", "Jakarta Standard Tag Library"),
    ("MACD", "Moving Average Convergence Divergence"),
    ("MVC", "Model–View–Controller"),
    ("NSE", "National Stock Exchange of India"),
    ("OHLCV", "Open, High, Low, Close and Volume"),
    ("PBKDF2", "Password-Based Key Derivation Function 2"),
    ("PK / FK", "Primary Key / Foreign Key"),
    ("RSI", "Relative Strength Index"),
    ("SMA", "Simple Moving Average"),
    ("SQL", "Structured Query Language"),
    ("SSE", "Server-Sent Events"),
    ("UI", "User Interface"),
    ("UML", "Unified Modeling Language"),
]

ABSTRACT_PARAS = [
    (
        "Entering the Indian equity market without structured practice exposes new retail investors to "
        "avoidable capital losses caused by poor order-type selection, undisciplined position sizing and "
        "fragmented analysis tools. Commercial brokerages require funded demat accounts and offer limited "
        "sandbox facilities, while spreadsheet-based mock portfolios lack realistic execution mechanics, "
        "slippage, brokerage charges and real-time price movement. This project presents "
        "<b>TradeSense</b>, a web-based real-time paper trading and technical analytics platform built "
        "around a 20-stock National Stock Exchange (NSE) blue-chip universe that enables traders to "
        "stream live prices, analyse interactive candlestick charts with server-side indicators, submit "
        "realistic order tickets and measure portfolio performance without risking real capital."
    ),
    (
        "TradeSense is implemented with Advanced Java technologies following the Model–View–Controller "
        "(MVC) architecture on Apache Tomcat 11. It deliberately combines all four core enterprise Java "
        "pillars: Jakarta Servlets (including an asynchronous Server-Sent Events servlet, "
        "<code>MarketStreamServlet</code>, and a security/CSRF filter, <code>AuthFilter</code>), "
        "JavaServer Pages (JSP) with the Jakarta Standard Tag Library and a reusable custom tag file "
        "(<code>navbar.tag</code>), raw JDBC <code>PreparedStatement</code> Data Access Objects alongside "
        "Spring 6 <code>JdbcTemplate</code> repositories backed by a HikariCP connection pool, and an "
        "eleven-table H2 relational database in MySQL compatibility mode storing users, stocks, historical "
        "candles, orders, trades, positions, watchlists, price alerts, notifications, equity curves and "
        "an immutable audit log. The front end uses HTML5, CSS3, vanilla JavaScript and TradingView "
        "Lightweight Charts v4."
    ),
    (
        "During NSE market hours, a hybrid market engine polls Yahoo Finance’s public chart endpoint off-"
        "thread for live exchange quotes; outside market hours or when offline, it switches seamlessly to "
        "a multi-factor Geometric Brownian Motion (GBM) simulator with sector correlations, macro regimes "
        "and news shocks while labelling the active feed honestly in the interface. Registered traders "
        "receive ₹10,00,000 in paper capital and can place Market, Limit, Stop, Stop-Limit and Trailing "
        "Stop orders with DAY or GTC validity. A server-side matching engine executes fills inside "
        "<code>@Transactional</code> boundaries using optimistic locking (a <code>version</code> column) "
        "to prevent double fills, applies 0.08% slippage and 0.05% brokerage (minimum ₹5.00), updates "
        "average-cost positions and computes Sharpe ratio, maximum drawdown, win rate, sector allocation "
        "and equity curves. Nine technical indicators — SMA, EMA, Wilder RSI, MACD, Bollinger Bands, "
        "Wilder ATR, Stochastic %K/%D, OBV and VWAP — are calculated in pure Java and combined into a "
        "weighted composite signal. An administrator console controls engine execution, volatility modes "
        "and news events and inspects the trader leaderboard and audit trail."
    ),
    (
        "The system was verified with <b>58 automated JUnit 5 test cases</b> covering 10 unit tests, 15 "
        "database and matching-engine integration tests (including a concurrent two-thread fill test "
        "verifying optimistic locking), 10 direct schema constraint tests and 23 end-to-end HTTP system "
        "tests against Tomcat 11; all 58 passed. All funds are simulated paper money and order matching "
        "is price-cross based without Level-2 order-book depth; these and other extensions are discussed "
        "as future scope."
    ),
]
ABSTRACT_KEYWORDS = (
    "paper trading, real-time analytics, NSE equities, Java Servlets, Server-Sent Events, "
    "JSP, JDBC, Spring 6, technical indicators, optimistic locking, Apache Tomcat."
)

# ----------------------------------------------------------------------
# CHAPTER 1 .. CHAPTER 7 SECTIONS
# Block types:
#   ("h1", "CHAPTER 1", "INTRODUCTION")
#   ("h2", "1.1 Title")
#   ("h3", "Subheading")
#   ("p", "HTML-formatted paragraph text")
#   ("ul", ["item 1", "item 2"])
#   ("ol", ["item 1", "item 2"])
#   ("table", "Table X.Y", "Caption", [headers], [[rows]], [col_widths_pct], font_pt)
#   ("fig", "Figure X.Y", "Caption", "docs/...", width_pct)
#   ("code", "Code X.Y", "Caption", "raw code text")
#   ("note", "Bold lead-in:", "body text")
# ----------------------------------------------------------------------

CHAPTERS_1_TO_7 = [
    # ======================== CHAPTER 1 ========================
    ("h1", "CHAPTER 1", "INTRODUCTION"),
    ("h2", "1.1 Retail Equity Trading and Paper Trading Systems"),
    ("p", "Retail participation in Indian capital markets has expanded rapidly over the past decade, driven by mobile brokerages, zero-brokerage delivery plans and widespread financial literacy initiatives. Yet empirical studies of individual investors show that inexperienced traders consistently underperform market benchmarks because they overtrade, chase momentum without objective entry criteria and misunderstand conditional order types such as stop-loss, stop-limit and trailing stop orders [1], [2]. Learning these mechanics directly with real savings is financially punishing."),
    ("p", "A <b>paper trading system</b> — also called a virtual trading simulator — addresses this problem by letting users practise equity research, order execution and portfolio risk management with simulated capital against realistic market prices. In its complete form, a modern paper trading platform combines real-time price dissemination, historical OHLCV (Open, High, Low, Close, Volume) charting, quantitative technical indicators, a rule-based order matching engine and continuous portfolio analytics [3]."),

    ("h2", "1.2 Overview of Real-Time Market Analytics and Order Matching"),
    ("p", "An end-to-end trading analytics platform coordinates three interconnected subsystems. The first is <b>market data ingestion and dissemination</b>: obtaining current equity prices and historical bars from an exchange feed or a calibrated stochastic price model, and pushing updates to browser clients with low latency using technologies such as Server-Sent Events (SSE) [17]. The second is <b>analytical decision support</b>: transforming raw OHLCV series into trend, momentum, volatility and volume indicators — such as Moving Averages, Wilder’s Relative Strength Index (RSI), MACD and Bollinger Bands — so a trader can evaluate setups objectively [4], [5]. The third is <b>order execution and portfolio accounting</b>: validating buying power and holdings, matching resting conditional orders against live ticks without double execution, modelling realistic slippage and brokerage fees, and maintaining marked-to-market Profit and Loss (P&amp;L) and risk statistics."),
    ("p", "A database-driven matching engine backed by optimistic concurrency control ensures that even when rapid price ticks or concurrent user actions overlap, every order transitions cleanly through its life cycle and every fill is recorded atomically with its corresponding cash and position updates."),

    ("h2", "1.3 Importance of Risk-Free Digital Trading Simulation"),
    ("p", "Structured paper trading transforms market education from passive textbook reading or guesswork into measurable, repeatable practice. Its primary benefits are:"),
    ("ul", [
        "<b>Zero financial risk:</b> new traders test entry, exit and risk-sizing rules with ₹10,00,000 in virtual capital before committing real savings.",
        "<b>Mastery of order mechanics:</b> users observe first-hand how Market, Limit, Stop, Stop-Limit and Trailing Stop orders behave under calm, normal and volatile regimes.",
        "<b>Unified workflow:</b> live market tape, interactive candlestick charts, nine server-side technical indicators, order placement, watchlists and portfolio analytics operate inside one browser window without tab switching.",
        "<b>Objective performance feedback:</b> average-cost accounting, realized and unrealized P&amp;L, equity curve snapshots, win rate, Sharpe ratio and maximum drawdown quantify whether a strategy actually works.",
        "<b>Complete auditability:</b> every login, order placement, fill, cancellation and administrative control action is stored in a relational database for review and export to CSV."
    ]),

    ("h2", "1.4 Introduction to the TradeSense Application"),
    ("p", "<b>TradeSense</b> is a web-based real-time paper trading and technical analytics platform built in Advanced Java. Every registered trader starts with ₹10,00,000 in paper capital and trades a 20-stock NSE blue-chip universe across nine sectors: IT (TCS, INFY, HCLTECH, WIPRO), Banking (HDFCBANK, ICICIBANK, SBIN), Energy (RELIANCE, ONGC), Telecom (BHARTIARTL, IDEA), FMCG (ITC, HINDUNILVR), Infrastructure (LT), Auto (MARUTI, TATAMOTORS), Pharma (SUNPHARMA, CIPLA) and Metals (TATASTEEL, HINDALCO)."),
    ("p", "The dashboard streams live quotes every ~1.5 seconds via Server-Sent Events, refreshing the TS-20 market-cap weighted index, Top Gainers, Top Losers and Most Active panels without page reloads. Each stock opens an interactive TradingView Lightweight Charts v4 terminal with five timeframes, four overlays and a server-side 9-indicator technical panel producing a weighted score from <code>STRONG_SELL</code> to <code>STRONG_BUY</code>. Traders submit five order types, manage watchlists and price alerts, and track marked-to-market risk metrics, while administrators control engine volatility, fire news shocks and inspect the Trader Leaderboard and audit log on Apache Tomcat 11."),

    ("h2", "1.5 Inspiration from Existing Trading Platforms"),
    ("p", "TradeSense draws inspiration from modern Indian retail trading terminals such as <b>Zerodha Kite</b> and <b>TradingView</b> [8], [16], which demonstrated how fast web terminals with clean order tickets, instant brokerage estimates and interactive candlestick overlays outperform legacy desktop clients. TradeSense delivers an academic, zero-risk Advanced Java implementation focused on clean server-side engineering: hybrid live/simulated streaming, nine pure-Java technical indicators, transactional optimistic-locking order matching and full portfolio risk analytics."),

    ("h2", "1.6 Scope of the Project"),
    ("p", "The scope of the implemented TradeSense platform encompasses:"),
    ("ul", [
        "Secure user registration, login and logout with salted PBKDF2-HMAC-SHA256 hashing (210k iterations), session rotation, HttpOnly cookies and per-session CSRF tokens.",
        "Hybrid 20-stock NSE market engine polling Yahoo Finance during NSE hours (09:15–15:30 IST) and switching to a correlated multi-factor GBM simulator after hours, pushing live ticks every ~1.5 seconds over async SSE (<code>/stream/market</code>).",
        "Interactive Market Screener (text search + 9 sector chips) and Stock Terminal with Lightweight Charts candlesticks, 5 timeframes, 4 overlays and 9 server-side pure-Java indicators with weighted composite scoring.",
        "Server-side Order Matching Engine supporting MARKET, LIMIT, STOP, STOP_LIMIT and TRAILING_STOP orders (DAY/GTC), optimistic locking (<code>version</code>), 0.08% slippage and 0.05% brokerage (min ₹5.00).",
        "Portfolio Analytics Engine computing average-cost holdings, realized/unrealized P&amp;L, equity curve, Sharpe ratio, max drawdown, win rate, sector allocation bars and CSV trade exports.",
        "Watchlists, server-side ABOVE/BELOW price alerts, notification center and a role-gated Administrator Console with engine controls, Trader Leaderboard and immutable audit log."
    ]),
    ("p", "Real brokerage routing, real money deposits, derivatives (F&amp;O), short selling, Level-2 depth and native mobile apps are outside scope and discussed in Chapter 13."),

    ("h2", "1.7 Motivation"),
    ("p", "The motivation arose from seeing students and first-time retail investors either risk real savings prematurely on live brokers or rely on static spreadsheets that ignore conditional order triggers, slippage and drawdowns. Academically, TradeSense integrates the full Advanced Java Programming (BCSE0551) syllabus — async Jakarta Servlets, Servlet Filters, JSP/JSTL + custom tags, raw JDBC + HikariCP, and Spring 6 MVC/JdbcTemplate/Transactions/Scheduling — into one cohesive deployable WAR."),

    ("h2", "1.8 Organisation of the Report"),
    ("p", "Chapter 2 states the problem and objectives; Chapter 3 compares existing and proposed systems; Chapter 4 reviews related literature; Chapter 5 lists software, hardware and test environments; Chapter 6 presents system analysis and UML/DFD/ER/MVC diagrams; Chapter 7 documents the 11-table database design; Chapter 8 details all twelve modules; Chapter 9 explains the Advanced Java implementation; Chapter 10 showcases 17 live screenshots; Chapter 11 presents all 58 JUnit 5 tests; Chapter 12 discusses results and latency benchmarks; Chapter 13 covers limitations and future scope; and Chapter 14 concludes the report."),

    # ======================== CHAPTER 2 ========================
    ("h1", "CHAPTER 2", "PROBLEM STATEMENT AND OBJECTIVES"),
    ("h2", "2.1 Problem Statement"),
    ("p", "Aspiring retail traders and finance students lack an accessible, self-contained platform where real Indian equity context, live streaming quotes, quantitative technical analysis, multi-type order execution and rigorous portfolio risk measurement work together without financial risk or paid subscriptions. Spreadsheets cannot simulate live price crossings or conditional triggers, while commercial trading terminals require funded accounts and expose beginners to immediate capital loss. The problem addressed in this project is therefore:"),
    ("p", "<b>To design and implement a web-based real-time paper trading and analytics platform using Advanced Java technologies that streams live NSE equity prices (with realistic correlated simulation fallback), computes server-side technical indicators and composite signals, matches multi-type orders transactionally with optimistic concurrency control, and delivers real-time average-cost portfolio analytics alongside administrative market-simulation controls.</b>"),

    ("h2", "2.2 Problems with Traditional Practice and Fragmented Trading Tools"),
    ("h3", "Fragmented workflow across disconnected tools"),
    ("p", "Without an integrated cockpit, a learner checks quotes on one portal, inspects candlestick charts on a second site, calculates indicator values manually or on a third platform, and logs hypothetical trades in a spreadsheet. Switching tools introduces friction and breaks the link between market analysis and trade execution."),
    ("h3", "Risk of real capital loss during early learning"),
    ("p", "Practising directly on funded brokerage accounts turns routine beginner mistakes — such as placing a Market order during high volatility, setting an inverted Stop-Limit price or concentrating 80% of capital in a single sector — into permanent monetary losses."),
    ("h3", "Unrealistic mock spreadsheets without execution mechanics"),
    ("p", "Manual spreadsheets ignore bid-ask slippage, brokerage commissions, tick-size rounding, resting Limit/Stop/Trailing-Stop triggers and buying-power constraints. Consequently, paper strategies that look profitable on paper often fail immediately under real execution costs."),
    ("h3", "Lack of objective technical and portfolio risk metrics"),
    ("p", "Beginners frequently rely on gut feeling or a single indicator rather than combining trend, momentum, mean-reversion and volume signals. Even fewer track realized versus unrealized P&amp;L, closed-trade win rate, maximum drawdown or sector concentration over time."),
    ("h3", "Limited after-hours demonstrability"),
    ("p", "Indian equity markets operate only from 09:15 to 15:30 IST on weekdays. Any strictly live-feed educational tool becomes static and untestable during evenings, weekends or classroom demonstrations unless backed by a mathematically sound, transparently labelled simulation fallback."),

    ("h2", "2.3 Objectives of the Project"),
    ("p", "The objectives of the TradeSense project are to:"),
    ("ol", [
        "<b>Develop a full-stack Advanced Java trading platform</b> integrating Jakarta Servlets, JSP/JSTL, raw JDBC, Spring 6 MVC, Spring JdbcTemplate, declarative transactions and scheduled background tasks.",
        "<b>Stream real-time NSE market data</b> using a hybrid Yahoo Finance / multi-factor GBM engine and push ticks every ~1.5 seconds to browsers via asynchronous Server-Sent Events.",
        "<b>Provide interactive charting and 9-indicator technical analysis</b> combining SMA, EMA, Wilder RSI, MACD, Bollinger Bands, Wilder ATR, Stochastic %K/%D, OBV and VWAP into a weighted composite signal.",
        "<b>Implement a realistic server-side order matching engine</b> supporting Market, Limit, Stop, Stop-Limit and Trailing Stop orders (DAY/GTC) with slippage, brokerage fees and buying-power/holdings enforcement.",
        "<b>Guarantee concurrency correctness</b> through optimistic locking (<code>version</code> column) inside <code>@Transactional</code> fills so concurrent ticks can never double-fill an order.",
        "<b>Deliver real-time portfolio analytics</b> featuring average-cost position accounting, realized/unrealized P&amp;L, equity curve charting, Sharpe ratio, maximum drawdown, win rate, sector allocation and CSV export.",
        "<b>Provide watchlists, server-side price alerts and an administrator console</b> for controlling engine state, volatility regimes, news shocks, trader leaderboards and immutable audit logs.",
        "<b>Enforce web application security</b> via salted PBKDF2-HMAC-SHA256 hashing (210k iterations), session-ID rotation, HttpOnly cookies, role-based access control, CSRF synchronizer tokens, parameterised SQL and JSTL output escaping."
    ]),

    ("h2", "2.4 Expected Outcomes"),
    ("ul", [
        "A complete, self-contained WAR web application deployable on Apache Tomcat 11 with zero external database setup required (embedded H2 in MySQL mode via HikariCP).",
        "A responsive dark-mode trading cockpit functioning seamlessly across desktop (1366×768) and mobile (390px) viewports.",
        "Accurate real-time streaming, charting, technical signal scoring, conditional order execution and marked-to-market portfolio risk reporting.",
        "A comprehensive automated JUnit 5 test suite (58 tests) verifying every mathematical indicator, matching rule, concurrency lock, database constraint, security defence and end-to-end HTTP workflow."
    ]),

    # ======================== CHAPTER 3 ========================
    ("h1", "CHAPTER 3", "EXISTING SYSTEM AND PROPOSED SYSTEM"),
    ("h2", "3.1 Existing System"),
    ("p", "The existing baseline considered here represents how students and beginner retail investors typically practise equity trading without an integrated server-side simulator."),
    ("h3", "Manual spreadsheet tracking"),
    ("p", "Learners note stock prices from public finance portals and record hypothetical buy/sell dates and quantities in Excel or Google Sheets. Prices must be updated manually, and P&amp;L is recalculated only when the user edits the sheet."),
    ("h3", "Disconnected charting and alert tools"),
    ("p", "Candlestick charts, technical indicators and price alerts reside on separate websites or paid plans. Traders must mentally combine conflicting signals across tabs without a unified weighted breakdown."),
    ("h3", "Absence of conditional order simulation"),
    ("p", "Manual practice cannot realistically test resting Limit orders, Stop-Loss triggers, Stop-Limit bounds or ratcheting Trailing Stops against live price paths, nor does it account for adverse slippage and brokerage commissions."),
    ("h3", "No risk metrics or audit trail"),
    ("p", "Beginners rarely compute equity curves, Sharpe ratios, maximum drawdowns or sector exposure weights. When practising on live brokerage apps instead, every learning error immediately incurs real financial loss."),
    ("h3", "Drawbacks of the existing system"),
    ("ul", [
        "Manual price entry is tedious and cannot evaluate intraday order triggers or price alerts.",
        "Zero modelling of slippage, brokerage minimums or buying-power enforcement distorts practice results.",
        "Fragmented tools scatter quotes, indicators, orders and portfolio health across multiple tabs.",
        "Lack of quantitative risk metrics (drawdown, Sharpe, win rate, sector concentration) hides poor risk habits.",
        "No administrative sandbox exists to stress-test strategies under sudden volatility spikes or corporate news shocks."
    ]),

    ("h2", "3.2 Proposed System"),
    ("p", "The proposed system, <b>TradeSense</b>, unifies real-time market streaming, interactive charting, pure-Java technical analysis, transactional order matching, portfolio risk analytics and administrative simulation controls inside a single Advanced Java web application."),
    ("h3", "Hybrid real-time NSE + correlated GBM engine"),
    ("p", "During NSE sessions (Mon–Fri 09:15–15:30 IST), <code>MarketEngine</code> refreshes quotes off-thread from Yahoo Finance’s public endpoint. When NSE is closed or unreachable, it switches to a single-factor + sector-correlated Geometric Brownian Motion model so all 20 stocks move cohesively and the platform remains demonstrable 24/7 with an honest feed badge."),
    ("h3", "Asynchronous Server-Sent Events (SSE) push"),
    ("p", "<code>MarketStreamServlet</code> uses Jakarta Servlet 6.0 <code>AsyncContext</code> to push JSON tick frames every ~1.5 seconds directly to connected browsers, updating tables, Top Gainers/Losers/Most Active cards, order estimates and live chart price lines without page reloads."),
    ("h3", "Server-side 9-indicator technical analysis"),
    ("p", "<code>TechnicalAnalysisService</code> computes SMA 20/50, EMA 12/26, Wilder RSI (14), MACD (12,26,9), Bollinger Bands (20,2), Wilder ATR (14), Stochastic %K/%D (14,3), OBV and VWAP in pure Java and combines them into a transparent weighted score (-100 to +100)."),
    ("h3", "Transactional matching with optimistic locking"),
    ("p", "<code>MatchingService</code> evaluates all open orders on every tick. Fills run inside Spring <code>@Transactional</code> methods using an optimistic-locking SQL update (<code>WHERE id=? AND version=?</code>), ensuring two overlapping ticks can never double-fill the same order."),
    ("h3", "Average-cost portfolio analytics and admin console"),
    ("p", "<code>PortfolioService</code> marks holdings to market, tracks realized and unrealized P&amp;L (even after positions close to zero), charts equity snapshots, calculates Sharpe ratio, max drawdown, win rate and sector allocation, and exports trades to CSV. Administrators control engine state, volatility modes, news shocks and inspect the Trader Leaderboard and audit trail."),
    ("h3", "Advantages of the proposed system"),
    ("ul", [
        "Complete end-to-end trading workflow in a single browser window with zero capital risk.",
        "Realistic execution mechanics: five order types, DAY/GTC validity, 0.08% slippage and 0.05% brokerage (min ₹5).",
        "Guaranteed concurrency safety via optimistic locking and execution-time funds/holdings validation.",
        "Live NSE authenticity during market hours plus realistic 24/7 correlated simulation after hours.",
        "Comprehensive automated verification (58 JUnit 5 tests) and enterprise-grade security controls."
    ]),

    ("h2", "3.3 Comparison of Existing and Proposed Systems"),
    ("p", "Table 3.1 compares traditional manual practice and fragmented tools with the proposed TradeSense platform across twelve operational dimensions."),
    ("pagebreak",),
    ("table", "Table 3.1", "Comparison between the existing and the proposed system",
     ["Aspect", "Existing (manual / fragmented) approach", "Proposed system (TradeSense)"],
     [
         ["Market quotes", "Manual lookup across finance sites; static refresh", "Live SSE push every ~1.5s across 20 NSE stocks"],
         ["After-hours practice", "Frozen prices; impossible to test live triggers", "Correlated GBM simulator with honest feed badge"],
         ["Charting", "Separate charting site; no link to order ticket", "Embedded TradingView Lightweight Charts v4 + overlays"],
         ["Technical analysis", "Manual or single-indicator guesswork", "9 pure-Java indicators + weighted composite score"],
         ["Order types", "Hypothetical Market entries written in notes", "MARKET, LIMIT, STOP, STOP_LIMIT & TRAILING_STOP"],
         ["Execution costs", "Usually ignored in mock spreadsheets", "0.08% adverse slippage + 0.05% commission (min ₹5)"],
         ["Concurrency safety", "Not applicable / prone to manual errors", "Optimistic locking (version column) in @Transactional fills"],
         ["Position accounting", "Error-prone manual formulas", "Automated average-cost accounting; closed P&L preserved"],
         ["Risk analytics", "Rarely calculated", "Equity curve, Sharpe ratio, max drawdown, win rate, sector weights"],
         ["Price alerts", "Manual monitoring or paid third-party tools", "Server-side ABOVE/BELOW alerts evaluated on every tick"],
         ["Stress testing", "Cannot simulate volatility or news shocks", "Admin Console switches CALM/NORMAL/WILD & fires news"],
         ["Records & audit", "Unstructured spreadsheets", "11-table H2 relational DB + immutable audit log + CSV export"],
     ], [18, 41, 41], 9.5),

    # ======================== CHAPTER 4 ========================
    ("h1", "CHAPTER 4", "LITERATURE REVIEW"),
    ("p", "This chapter reviews published research and industry standards across retail trading behaviour, stochastic asset-price modelling, electronic order execution, technical analysis indicators and modern Java web architectures, and identifies the gap addressed by TradeSense."),

    ("h2", "4.1 Retail Trading Behaviour and Paper Trading Education"),
    ("p", "Barber and Odean analysed tens of thousands of individual brokerage accounts and demonstrated that overconfident retail investors trade excessively and underperform market benchmarks after transaction costs [1]. In a subsequent study of online brokerage adoption, they observed that faster access without disciplined decision frameworks amplified speculative turnover and degraded net returns [2]. These empirical findings directly motivate structured paper trading environments that incorporate realistic transaction costs (slippage and brokerage) and provide immediate quantitative feedback on win rate and drawdown before real capital is committed."),
    ("p", "Portfolio performance evaluation builds on Sharpe’s reward-to-variability ratio, which normalises excess return by return volatility to distinguish skill from luck [6]. Incorporating per-snapshot Sharpe ratio, maximum peak-to-trough drawdown and sector concentration into a retail practice platform aligns beginner habits with institutional risk discipline."),

    ("h2", "4.2 Stochastic Price Modelling and Multi-Factor Market Simulation"),
    ("p", "Continuous-time financial engineering models equity prices using Geometric Brownian Motion (GBM), where log returns follow a drift term plus scaled Gaussian volatility, ensuring strictly positive asset prices [7]. However, simulating stocks with independent random walks violates empirical market structure because real equities co-move with both the broad market index and their industry sector."),
    ("p", "Multi-factor return models address this limitation by decomposing each stock’s return into a beta-weighted market component, a sector shock and an idiosyncratic term: r_i = β_i·r_m + γ·r_sector(i) + σ_i·ε_i [7]. TradeSense implements this exact factor structure during simulated sessions and extends it with Markov-style macro regimes (BULL, BEAR, NEUTRAL) and transient corporate news shocks so simulated price action reflects realistic cross-sectional correlation."),

    ("h2", "4.3 Electronic Order Matching and Execution Mechanics"),
    ("p", "Modern electronic exchanges and retail brokers support a standard hierarchy of order instructions — Market, Limit, Stop, Stop-Limit and Trailing Stop — governed by Time-in-Force (DAY vs GTC) constraints [3]. Harris details how market orders consume immediacy and therefore incur adverse slippage, whereas limit orders control execution price at the cost of fill uncertainty [3]."),
    ("p", "From a software engineering perspective, executing resting orders concurrently against asynchronous price feeds requires atomic state transitions so the same order is never filled twice. Relational optimistic concurrency control — checking and incrementing an integer <code>version</code> column inside the SQL <code>UPDATE</code> statement — provides lock-free conflict detection without holding coarse database table locks across network calls [13]."),

    ("h2", "4.4 Algorithmic Technical Analysis and Composite Signals"),
    ("p", "Technical analysis extracts trend, momentum, volatility and volume signatures from historical OHLCV bars. J. Welles Wilder’s seminal 1978 work introduced Wilder-smoothed Relative Strength Index (RSI) and Average True Range (ATR), establishing smoothing recurrence formulas that differ significantly from naive simple moving averages [4]. John Bollinger formalised Bollinger Bands using a 20-period moving average flanked by ±2 population standard deviations to measure relative price stretch and volatility regimes [5]."),
    ("p", "Combining orthogonal indicator families — trend (SMA crossover, MACD), momentum (Wilder RSI, Stochastic %K/%D), mean reversion (Bollinger %B) and volume confirmation (OBV, VWAP) — into a transparent weighted score mitigates the false signals produced by any single indicator in isolation."),

    ("h2", "4.5 Web-Based Real-Time Financial Applications and SSE"),
    ("p", "Financial dashboards demand continuous sub-second or multi-second price delivery without manual refreshes. While full-duplex WebSockets are useful for bidirectional chat or high-frequency trading, Server-Sent Events (SSE) specified by WHATWG provide lightweight, auto-reconnecting unidirectional push over standard HTTP/1.1 with native browser <code>EventSource</code> support [17]."),
    ("p", "On the Java server side, Jakarta Servlet 6.0 asynchronous processing (<code>AsyncContext</code>) allows a servlet to stream SSE frames without blocking worker threads [9], while Spring Framework 6.2 provides MVC request routing, declarative <code>@Transactional</code> boundaries and <code>JdbcTemplate</code> data access [12]. The classic Model–View–Controller pattern [8] keeps controllers, services, DAOs and JSP views cleanly decoupled."),

    ("h2", "4.6 Existing Solutions and their Limitations"),
    ("p", "Table 4.1 summarises the literature and reference platforms reviewed and highlights their relevance to TradeSense."),
    ("table", "Table 4.1", "Summary of the literature reviewed",
     ["Ref.", "Work / Platform", "Focus / approach", "Limitation or relevance to TradeSense"],
     [
         ["[1]", "Barber & Odean (2000)", "Empirical analysis of individual investor returns and trading frequency", "Motivates cost-aware paper trading and risk feedback"],
         ["[2]", "Barber & Odean (2002)", "Impact of online trading on retail performance", "Shows speed without analytics increases losses"],
         ["[3]", "Harris, Trading & Exchanges (2003)", "Market microstructure, order types, slippage and execution rules", "Basis for 5 order types and slippage/commission model"],
         ["[4]", "Wilder (1978)", "Canonical definitions of Wilder-smoothed RSI and ATR", "Implemented verbatim in Rsi.java and Atr.java"],
         ["[5]", "Bollinger (2001)", "Bollinger Bands (±2σ population stdev) and %B positioning", "Implemented in Bollinger.java and TechnicalAnalysisService"],
         ["[6]", "Sharpe (1966)", "Risk-adjusted portfolio performance measurement", "Basis for Sharpe ratio in PortfolioService"],
         ["[7]", "Hull, Options, Futures & Derivatives", "GBM asset price dynamics and factor correlation models", "Basis for correlated factor-model simulator in MarketEngine"],
         ["[8]", "Krasner & Pope (1988)", "Model–View–Controller architectural separation", "Foundation of TradeSense’s MVC layering"],
         ["[16]", "TradingView Lightweight Charts", "Open-source HTML5 canvas financial charting library", "Integrated locally for candlestick, volume & equity charts"],
         ["[17]", "WHATWG HTML / SSE Spec", "Native HTTP server-push EventSource protocol", "Implemented via Jakarta Servlet AsyncContext in MarketStreamServlet"],
     ], [8, 25, 33, 34], 9.0),
    ("p", "From this review, the main limitations of existing tools for Indian students and beginner traders are:"),
    ("ul", [
        "Commercial Indian brokerages (e.g., Zerodha Kite) require real KYC-verified demat accounts and do not provide a full-featured sandbox matching engine.",
        "Pure live-feed mock apps freeze completely outside NSE hours (09:15–15:30 IST), preventing evening or weekend practice and viva demonstrations.",
        "Many academic trading demos rely on independent random walks, naive SMA-based RSI formulas and single-order Market fills without concurrency safety or security hardening.",
        "Proprietary platforms hide their matching, indicator and accounting logic, preventing learners from studying or verifying how signals and fills are computed."
    ]),

    ("h2", "4.7 Research Gap and Approach of this Project"),
    ("p", "There is a clear gap for an open, self-contained Advanced Java trading platform tailored to Indian NSE equities that unifies genuine exchange data with a correlated multi-factor after-hours simulator, authentic Wilder/Bollinger/MACD server-side technical analysis, five conditional order types with optimistic-locking transactional settlement and comprehensive portfolio risk metrics. TradeSense fills this gap cleanly while demonstrating both classic raw-JDBC DAOs and modern Spring 6 enterprise architecture in one deployable WAR."),

    # ======================== CHAPTER 5 ========================
    ("h1", "CHAPTER 5", "SOFTWARE AND HARDWARE REQUIREMENTS"),
    ("p", "This chapter lists the software and hardware required to develop, build, deploy and operate TradeSense, and documents the exact environment in which the application was tested and benchmarked."),

    ("h2", "5.1 Software Requirements"),
    ("table", "Table 5.1", "Software requirements",
     ["Component", "Requirement / version", "Purpose in TradeSense"],
     [
         ["Java Development Kit", "JDK 17 or later (tested on OpenJDK 21 LTS)", "Compiling (target 17) and running server-side Java code"],
         ["IDE", "IntelliJ IDEA, Eclipse IDE for Enterprise Java, or VS Code", "Editing, debugging and building the Maven project"],
         ["Web server / servlet container", "Apache Tomcat 11.0 (Jakarta Servlet 6.0, JSP 3.1)", "Hosting the WAR, AuthFilter, MarketStreamServlet and Spring MVC"],
         ["Application framework", "Spring Framework 6.2.19 (webmvc, jdbc, context)", "Hybrid XML + JavaConfig IoC, @Controller, @Transactional, @Scheduled"],
         ["Database engine", "H2 Database 2.2.224 (MODE=MySQL, AUTO_SERVER)", "Embedded zero-install relational storage for 11 tables"],
         ["Connection pool", "HikariCP 5.1.0", "High-performance JDBC connection pooling (max 20 connections)"],
         ["Tag library", "Jakarta Standard Tag Library 3.0.1 (GlassFish impl)", "JSTL core/fmt tags, escaping (c:out) and formatting in JSP"],
         ["JSON serialization", "Jackson Databind 2.19.4", "Parsing Yahoo Finance JSON and serializing REST API responses"],
         ["Charting library", "TradingView Lightweight Charts v4 (served locally)", "Interactive OHLCV candlesticks, volume histogram and equity area charts"],
         ["Front-end stack", "HTML5, CSS3 (custom dark terminal), Vanilla JS (ES6)", "Responsive trading UI, SSE client, screener filters and order estimator"],
         ["Build tool", "Apache Maven 3.9+", "Dependency resolution, JUnit 5 execution and WAR packaging (pom.xml)"],
         ["Testing framework", "JUnit 5 (junit-jupiter 5.10.2) + Maven Surefire 3.2.5", "58 automated unit, integration, DB constraint and HTTP system tests"],
         ["Browser", "Chrome, Edge or Firefox (current versions)", "Accessing the trading terminal and SSE event stream"],
         ["Operating system", "Windows 10/11, Linux or macOS", "Development, testing and deployment"],
     ], [22, 34, 44], 9.5),

    ("h3", "Role of each technology"),
    ("ul", [
        "<b>Java 17/21</b> powers the object-oriented domain model, streaming pure-Java technical indicators, multi-threaded <code>MarketEngine</code> scheduler, and <code>PBKDF2WithHmacSHA256</code> security cryptography.",
        "<b>Jakarta Servlets &amp; Filters</b> provide <code>MarketStreamServlet</code> (Servlet 6.0 async SSE push outside Spring MVC) and <code>AuthFilter</code> (UTF-8 encoding, CSRF synchronizer token validation, session checks and <code>/admin</code> role gating).",
        "<b>Spring Framework 6.2</b> manages infrastructure beans via XML (<code>root-context.xml</code>), web controllers via JavaConfig (<code>WebConfig</code>), repository queries via <code>JdbcTemplate</code>, atomic order fills via <code>@Transactional</code>, and periodic equity snapshots/order expiry via <code>@Scheduled</code>.",
        "<b>JSP, JSTL &amp; Custom Tag Files</b> render all 14 server-side HTML views with zero Java scriptlets; <code>navbar.tag</code> encapsulates the responsive navigation bar, unread bell badge and CSRF-protected sign-out form.",
        "<b>JDBC &amp; HikariCP</b> demonstrate both classic raw-JDBC DAOs (<code>UserDao</code>, <code>StockDao</code>, <code>CandleDao</code> using <code>PreparedStatement</code> and batch inserts) and Spring <code>JdbcTemplate</code> DAOs sharing one HikariCP connection pool over H2 in MySQL compatibility mode.",
        "<b>HTML5, CSS3, Vanilla JS &amp; TradingView Lightweight Charts</b> build a zero-framework, dark trading-terminal interface that adapts cleanly from 1366px desktop monitors down to 390px smartphones."
    ]),
    ("note", "Why Tomcat 11 &amp; Jakarta EE 10+:",
     "Spring Framework 6.2 requires Jakarta EE 10 (<code>jakarta.servlet.*</code>, Servlet 6.0, JSP 3.1) and Java 17+. Apache Tomcat 11 natively implements Servlet 6.1 / JSP 4.0 in the <code>jakarta.*</code> namespace and runs TradeSense’s asynchronous SSE servlet and JSTL 3.0 views without namespace conversion. The application will not run on Tomcat 9 (which uses legacy <code>javax.servlet</code>)."),

    ("h2", "5.2 Hardware Requirements"),
    ("p", "Table 5.2 specifies the minimum and recommended hardware configurations for developing, hosting and using TradeSense."),
    ("table", "Table 5.2", "Hardware requirements",
     ["Component", "Minimum", "Recommended"],
     [
         ["Processor", "Dual-core 64-bit CPU, 2.0 GHz (Intel Core i3 / Ryzen 3)", "Quad-core 64-bit CPU, 2.5 GHz+ (Intel Core i5 / Ryzen 5 or better)"],
         ["RAM", "4 GB", "8 GB or more (IDE, Tomcat 11 and browser running concurrently)"],
         ["Storage", "5 GB free space (JDK, Maven, Tomcat, H2 DB, project)", "15 GB free space, preferably SSD"],
         ["Display", "1366 × 768 resolution", "1920 × 1080 (Full HD) or higher"],
         ["Network", "Optional (offline GBM simulation fallback works locally)", "Broadband 10 Mbps+ for live NSE Yahoo Finance quotes and historical sync"],
         ["Client device", "Any modern browser with viewport width 360 px or wider", "Desktop, laptop or smartphone with an up-to-date browser"],
     ], [20, 40, 40], 9.5),

    ("h2", "5.3 Development and Test Environment Used"),
    ("p", "Table 5.3 records the exact hardware and software environment in which TradeSense was compiled, deployed, tested and benchmarked for this report."),
    ("table", "Table 5.3", "Environment used for development and testing",
     ["Item", "Version / details"],
     [
         ["Operating system", "Microsoft Windows 11 (64-bit)"],
         ["Java Development Kit", "Eclipse Temurin OpenJDK 21.0.12.1 LTS; bytecode compiled with target 17"],
         ["Build tool", "Apache Maven 3.9.16 (maven-war-plugin 3.4.0, maven-surefire-plugin 3.2.5)"],
         ["Servlet container", "Apache Tomcat 11.0.25 (HTTP port 8080, context path /tradesense)"],
         ["Database engine", "H2 Database 2.2.224 (file mode with MODE=MySQL; in-memory mode for unit/integration tests)"],
         ["Connection pool", "HikariCP 5.1.0 (maximumPoolSize = 20)"],
         ["Spring & Web libraries", "Spring 6.2.19, Jakarta JSTL 3.0.1, Jackson 2.19.4, Lightweight Charts v4"],
         ["Test framework", "JUnit 5 (junit-jupiter 5.10.2) + Java 21 java.net.http.HttpClient"],
         ["Browser for screenshots", "Headless Chromium via Playwright (1366 × 768 desktop and 390 × 780 mobile)"],
         ["Diagram toolchain", "Vector SVG rendered via Chromium at 2.5× retina DPI"],
     ], [32, 68], 9.5),
    ("pagebreak",),
    ("h3", "Build, Packaging and Runtime Deployment"),
    ("p", "TradeSense is packaged as a single self-contained Web Application Archive (<code>target/tradesense.war</code>) using Apache Maven (<code>mvn package</code>). Copying this WAR into Apache Tomcat 11’s <code>webapps/</code> directory automatically explodes and boots the context at <code>/tradesense</code>. During startup, <code>DatabaseSeeder</code> executes <code>src/main/resources/schema.sql</code> idempotently, seeds the 20-stock NSE universe with accurate share counts and historical daily candles, and creates the default <code>demo</code> and <code>admin</code> accounts with salted PBKDF2 hashes."),
    ("p", "Runtime configuration supports JVM system property overrides without recompiling: passing <code>-Dtradesense.db.url=...</code> redirects HikariCP to an alternate H2 file, in-memory test database or standalone MySQL 8.0 server. Outbound HTTPS calls to Yahoo Finance use conservative connect/read timeouts so offline environments transition cleanly to the multi-factor GBM engine within milliseconds."),
    ("note", "Note on H2 in MySQL compatibility mode:",
     "TradeSense ships with embedded H2 (<code>MODE=MySQL;AUTO_SERVER=TRUE</code>) so the entire application deploys with a single WAR file and zero manual database installation. Because all DAOs rely solely on standard JDBC <code>PreparedStatement</code> and Spring <code>JdbcTemplate</code> over a single HikariCP <code>DataSource</code> bean in <code>root-context.xml</code>, migrating to standalone MySQL 8.0 or PostgreSQL requires changing only the driver dependency and JDBC URL configuration."),

    # ======================== CHAPTER 6 ========================
    ("h1", "CHAPTER 6", "SYSTEM ANALYSIS AND DESIGN"),
    ("h2", "6.1 System Analysis"),
    ("h3", "Feasibility"),
    ("ul", [
        "<b>Technical feasibility:</b> all core components — JDK 17/21, Jakarta Servlets, JSP/JSTL, Spring 6, HikariCP, H2 and TradingView Lightweight Charts — are mature, open-source and well documented, running comfortably on standard student laptops.",
        "<b>Economic feasibility:</b> every dependency is free and open-source, Yahoo Finance’s public chart endpoint requires no paid API key, and H2 eliminates database licensing and server hosting overhead.",
        "<b>Operational feasibility:</b> the web interface mirrors familiar retail trading workflows (Dashboard → Market Screener → Stock Chart/TA → Order Ticket → Portfolio), requiring only a web browser and zero client installation."
    ]),
    ("h3", "Functional requirements"),
    ("table", "Table 6.1", "Functional requirements",
     ["ID", "Requirement"],
     [
         ["FR-1", "A visitor shall be able to register with full name, unique username, unique email and password (receiving ₹10,00,000 paper capital), and log in and out securely."],
         ["FR-2", "Authenticated traders shall see a live Trading Cockpit with TS-20 index, market regime, feed badge, equity KPIs, Top Gainers/Losers/Most Active and an SSE-updated 20-stock NSE tape."],
         ["FR-3", "Traders shall be able to filter the 20-stock Market Screener by search keyword and sector chips across 9 NSE sectors."],
         ["FR-4", "For each stock, the system shall render an interactive candlestick + volume chart across 5 timeframes with toggleable SMA 20, EMA 20, Bollinger Bands and VWAP overlays."],
         ["FR-5", "The system shall compute 9 technical indicators server-side in pure Java (SMA, EMA, Wilder RSI, MACD, Bollinger, Wilder ATR, Stochastic, OBV, VWAP) and output a weighted composite signal."],
         ["FR-6", "A trader shall be able to place MARKET, LIMIT, STOP, STOP_LIMIT and TRAILING_STOP orders (BUY/SELL, DAY/GTC) with real-time cost/brokerage preview and validation against cash and holdings."],
         ["FR-7", "The server-side matching engine shall evaluate open orders on every tick, apply 0.08% slippage on market/stop fills and 0.05% commission (min ₹5.00), and never double-fill an order under concurrency."],
         ["FR-8", "A trader shall be able to view open orders and order history, cancel open orders before execution, and view executed trade fills."],
         ["FR-9", "The Portfolio page shall calculate marked-to-market equity, average-cost holdings, realized and unrealized P&L (preserving closed P&L), equity curve, Sharpe ratio, max drawdown, win rate, sector allocation and CSV trade export."],
         ["FR-10", "A trader shall be able to maintain a personal watchlist with live SSE quotes, create/cancel server-side ABOVE/BELOW price alerts, and read triggered order/alert notifications."],
         ["FR-11", "An administrator shall be able to pause/resume the market engine, switch volatility modes (CALM/NORMAL/WILD) and fire corporate news shocks."],
         ["FR-12", "An administrator shall be able to inspect platform activity metrics, all registered users, the ranked Trader Leaderboard and the immutable audit log."],
     ], [10, 90], 9.2),

    ("h3", "Non-functional requirements"),
    ("ul", [
        "<b>Security:</b> salted PBKDF2-HMAC-SHA256 password hashes (210,000 iterations), session-ID rotation on login, HttpOnly cookies, per-session CSRF synchronizer tokens on all POST forms, parameterised SQL queries, JSTL <code>c:out</code> XSS escaping and strict <code>/admin</code> role enforcement.",
        "<b>Concurrency correctness:</b> simultaneous engine ticks or race conditions must never double-fill an order or overdraft cash/holdings.",
        "<b>Responsiveness and latency:</b> server page renders and REST APIs should respond in well under 100 ms locally, with SSE quote updates pushing every ~1.5 seconds.",
        "<b>Usability:</b> a clean dark terminal interface usable on both desktop (1366×768) and mobile (390px) viewports with clear flash validation messages.",
        "<b>Maintainability:</b> clean separation of concerns across controllers, services, engines, raw JDBC DAOs, Spring <code>JdbcTemplate</code> DAOs and JSP views."
    ]),

    ("h2", "6.2 System Architecture"),
    ("p", "TradeSense follows a layered three-tier web architecture with an asynchronous real-time push channel, illustrated in Figure 6.1. The <b>client tier</b> is the trader’s web browser rendering HTML5/CSS3 pages, TradingView Lightweight Charts v4 canvases and an <code>EventSource</code> SSE client. The <b>application tier</b> runs inside Apache Tomcat 11, hosting <code>AuthFilter</code>, the raw asynchronous <code>MarketStreamServlet</code>, Spring MVC’s <code>DispatcherServlet</code> and seven <code>@Controller</code> classes, the <code>MarketEngine</code>, <code>MatchingService</code>, <code>PortfolioService</code>, <code>TechnicalAnalysisService</code>, and dual DAO layers (raw JDBC + Spring <code>JdbcTemplate</code>) sharing a HikariCP pool. The <b>data and external tier</b> comprises the eleven-table H2 relational database (MySQL mode) and outbound off-thread HTTPS polling to Yahoo Finance’s NSE chart endpoint."),
    ("fig", "Figure 6.1", "System architecture of TradeSense", "docs/diagrams/fig6_1_architecture.png", 94),
    ("p", "Every HTTP request passes through <code>AuthFilter</code> first. Static assets proceed directly; HTML and form requests receive a session-bound CSRF token (validated on every POST), unauthenticated requests to protected routes redirect to <code>/login?next=...</code>, and non-admin access to <code>/admin/**</code> receives HTTP 403. Meanwhile, <code>MarketEngine</code> ticks every 1.5 seconds on a dedicated daemon scheduler thread, notifying both <code>MarketStreamServlet</code> (which broadcasts SSE JSON frames to all connected browsers) and <code>MatchingService</code> (which scans open orders and price alerts)."),

    ("h2", "6.3 Use Case Diagram"),
    ("p", "Figure 6.2 depicts the three system actors and their interactions. A <b>Visitor</b> can register and log in. A <b>Registered Trader</b> inherits visitor actions and can view the live cockpit and market screener, inspect candlestick charts and 9-indicator technical analysis, place multi-type orders (which include server-side matching and average-cost settlement), cancel open orders, view trade history, analyse portfolio risk metrics and CSV exports, and manage watchlists and price alerts. An <b>Administrator</b> accesses the role-gated console to pause/resume the engine, switch volatility modes, fire news shocks, and review the user roster, Trader Leaderboard and audit log."),
    ("fig", "Figure 6.2", "Use case diagram of TradeSense", "docs/diagrams/fig6_2_usecase.png", 90),

    ("h2", "6.4 Data Flow Diagram – Level 0"),
    ("p", "The Level 0 context diagram in Figure 6.3 models TradeSense as a single central process interacting with three external entities: the Trader, the Administrator and Yahoo Finance’s NSE market feed. Traders send credentials, order tickets, cancellations, watchlist edits and alert thresholds, and receive live SSE quotes, interactive charts, TA scores, fill notifications, portfolio analytics and CSV exports. Administrators send engine control commands and receive platform KPIs, leaderboard rankings and audit trails. Yahoo Finance supplies real NSE quotes and historical OHLCV bars."),
    ("fig", "Figure 6.3", "Data flow diagram – Level 0 (context diagram)", "docs/diagrams/fig6_3_dfd_level0.png", 90),

    ("h2", "6.5 Data Flow Diagram – Level 1"),
    ("p", "The Level 1 DFD decomposes TradeSense into eight core processes across its relational data stores, drawn in two parts for readability. Figure 6.4 details trader-facing processes: Process 1.0 authenticates users against D1 (<code>users</code>); Process 2.0 streams quotes and runs technical analysis from D2 (<code>stocks</code>) and D3 (<code>candles</code>); Process 3.0 validates and records orders in D4 (<code>orders</code>); Process 4.0 matches open orders transactionally, writing fills to D5 (<code>trades</code>), updating average-cost holdings in D6 (<code>positions</code>) and recording notifications/equity in D8; and Process 5.0 computes portfolio analytics and manages watchlists and alerts in D7."),
    ("fig", "Figure 6.4", "Data flow diagram – Level 1 (a): trader processes", "docs/diagrams/fig6_4_dfd_level1a.png", 96),
    ("pagebreak",),
    ("p", "Figure 6.5 illustrates the administrative and background processes. Process 6.0 applies engine start/pause, volatility changes and news shocks while recording every event in D9 (<code>audit_log</code>). Process 7.0 aggregates user balances, holdings and trade counts for the Admin Console and Trader Leaderboard. Process 8.0 executes scheduled background jobs: 30-second equity curve snapshots, 24-hour DAY order expiry and periodic Yahoo Finance daily OHLCV synchronization."),
    ("fig", "Figure 6.5", "Data flow diagram – Level 1 (b): administrator and engine processes", "docs/diagrams/fig6_5_dfd_level1b.png", 96),

    ("h2", "6.6 Entity Relationship Diagram"),
    ("p", "Figure 6.6 shows all eleven entities in the TradeSense relational schema with primary keys, foreign keys, unique constraints and cardinalities. A user places zero or more orders, executes zero or more trades, holds zero or more stock positions, watches zero or more stocks, configures price alerts, receives notifications, accumulates equity snapshots and generates audit events. Each listed stock has many historical daily candles and participates in orders and positions. Chapter 7 documents every table and constraint in detail."),
    ("fig", "Figure 6.6", "Entity relationship diagram of the TradeSense database", "docs/diagrams/fig6_6_erd.png", 96),

    ("pagebreak",),
    ("h2", "6.7 Activity Diagram"),
    ("p", "Figure 6.7 presents the two-part swimlane activity workflow for order placement and tick-driven settlement. In part (a), the trader submits an order ticket; <code>AuthFilter</code> verifies the authenticated session and per-session CSRF synchronizer token; <code>TradeController</code> validates symbol, order type, quantity and conditional price bounds, then verifies deployable cash (for BUY) or owned shares (for SELL). Invalid tickets re-render with a descriptive error banner, while valid orders are persisted as <code>OPEN</code> with <code>version = 0</code> and followed by an HTTP 302 Post/Redirect/Get redirect."),
    ("p", "In part (b), on each 1.5-second tick <code>MarketEngine</code> invokes <code>MatchingService</code>, which evaluates price and trailing-stop triggers, applies 0.08% slippage on market/stop fills and 0.05% brokerage (minimum ₹5.00), re-validates cash and holdings against live database state, and executes an optimistic-locking <code>UPDATE orders ... WHERE id=? AND version=?</code>. Only if <code>rows == 1</code> does the transaction proceed to insert the immutable trade ledger entry, upsert average-cost positions, update cash balance, append an equity snapshot and dispatch a fill notification; any concurrent race seeing <code>rows == 0</code> aborts cleanly without duplicating trades."),
    ("pagebreak",),
    ("fig", "Figure 6.7", "Activity diagram of order placement and tick-driven matching", "docs/diagrams/fig6_7_activity.png", 96),

    ("pagebreak",),
    ("h2", "6.8 Sequence Diagram"),
    ("p", "Figure 6.8 traces the exact method and SQL interactions across the browser, <code>AuthFilter</code>, <code>TradeController</code>, <code>OrderDao</code>, <code>MatchingService</code>, <code>PositionDao</code>/<code>UserDao</code> and the H2 relational database when a logged-in trader submits an order and the matching engine settles it on the next market tick."),
    ("p", "First, the browser posts the CSRF-protected ticket to <code>/orders</code>; <code>AuthFilter</code> validates the synchronizer token and session, and <code>TradeController</code> checks buying power or holdings before calling <code>OrderDao.insert()</code> (retrieving the generated primary key via <code>KeyHolder</code>) and issuing HTTP 302. On the subsequent 1.5-second tick, <code>MarketEngine</code> invokes <code>MatchingService.onTick()</code>, which opens a Spring <code>@Transactional</code> boundary, runs <code>OrderDao.updateStateOptimistic()</code>, inserts the fill into <code>trades</code>, upserts <code>positions</code>, updates <code>users.cash_balance</code> and commits atomically."),
    ("p", "If a concurrent thread attempts to fill the same resting order simultaneously, the second thread’s <code>UPDATE orders ... WHERE id=? AND version=?</code> returns zero affected rows and immediately aborts without writing a duplicate trade or debiting cash twice, guaranteeing strict financial consistency across every market tick."),
    ("pagebreak",),
    ("fig", "Figure 6.8", "Sequence diagram for placing and matching an order", "docs/diagrams/fig6_8_sequence.png", 98),

    ("pagebreak",),
    ("h2", "6.9 MVC Architecture"),
    ("p", "TradeSense applies the Model–View–Controller pattern [8] across Spring MVC and Jakarta Servlets. Figure 6.9 traces a stock terminal request (<code>GET /stock/TCS</code>) through Controller, Model and View, and Table 6.2 enumerates the components in every layer."),
    ("fig", "Figure 6.9", "MVC and SSE request flow for the stock terminal", "docs/diagrams/fig6_9_mvc.png", 92),
    ("table", "Table 6.2", "MVC components of TradeSense",
     ["Layer", "Components", "Responsibility"],
     [
         ["Model", "6 domain models (Stock, Candle, Tick, Order, Trade, Position); 9 TA indicator classes + TechnicalAnalysisService; MarketEngine, YahooFeedService, IntradayCache; MatchingService, PortfolioService, ScheduledJobs; 4 raw JDBC DAOs + 4 Spring JdbcTemplate DAOs; DatabaseSeeder", "Domain state, market simulation, technical math, order matching, portfolio accounting and all SQL"],
         ["View", "14 JSP pages under /WEB-INF/jsp/ (including error/404.jsp and leaderboard.jsp) + 1 custom tag file (navbar.tag) + app.css, app.js, chart.js + Lightweight Charts v4", "HTML presentation via JSTL/EL (zero Java scriptlets), interactive charts and SSE DOM updates"],
         ["Controller", "7 Spring @Controller classes (Auth, Market, Trade, Portfolio, Watchlist, Notification, Admin), 1 raw async HttpServlet (MarketStreamServlet), 1 Filter (AuthFilter), WebConfig", "Request routing, input validation, CSRF/auth enforcement, model orchestration and view selection"],
     ], [14, 52, 34], 9.2),
    ("p", "This strict layering delivers clear engineering benefits: controllers contain zero raw SQL; raw JDBC and Spring <code>JdbcTemplate</code> DAOs share one pooled <code>DataSource</code> and remain completely independent of HTTP; and JSP pages can be restyled without modifying a single line of business logic."),

    # ======================== CHAPTER 7 ========================
    ("h1", "CHAPTER 7", "DATABASE DESIGN"),
    ("p", "TradeSense persists all platform state in an H2 relational database configured in MySQL compatibility mode (<code>MODE=MySQL;AUTO_SERVER=TRUE</code>), initialized idempotently at startup by <code>src/main/resources/schema.sql</code> via <code>DatabaseSeeder</code>. The schema comprises eleven normalised tables protected by primary keys, unique constraints, foreign keys and five secondary indexes. In the schema tables below, PK denotes primary key, FK foreign key and UQ unique key."),

    ("h2", "7.1 Users Table"),
    ("p", "The <code>users</code> table stores both trader and administrator accounts. Usernames and emails are unique; passwords are stored exclusively as salted PBKDF2-HMAC-SHA256 strings (210,000 iterations), and every newly registered account starts with ₹10,00,000 in virtual cash."),
    ("table", "Table 7.1", "Structure of the users table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["id", "BIGINT AUTO_INCREMENT", "PK", "Unique identifier of the account"],
         ["username", "VARCHAR(40)", "UQ", "Unique login handle (3–32 chars)"],
         ["password_hash", "VARCHAR(160)", "", "pbkdf2:210000:<base64salt>:<base64hash>"],
         ["full_name", "VARCHAR(100)", "", "Display name shown in cockpit and leaderboard"],
         ["email", "VARCHAR(120)", "UQ", "Unique email address (stored in lower case)"],
         ["role", "VARCHAR(10)", "", "TRADER or ADMIN (default TRADER)"],
         ["cash_balance", "DECIMAL(16,2)", "", "Deployable paper cash (default 1000000.00)"],
         ["created_at", "TIMESTAMP", "", "Account creation timestamp"],
         ["last_login_at", "TIMESTAMP", "", "Timestamp of most recent authentication"],
     ], [20, 26, 8, 46], 9.2),

    ("h2", "7.2 Stocks Table"),
    ("p", "The <code>stocks</code> table defines the 20-stock NSE equity universe along with each security’s sector classification, reference price, annualised volatility (σ), market beta (β), shares outstanding (for market-cap and TS-20 index weighting) and previous closing price."),
    ("table", "Table 7.2", "Structure of the stocks table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["symbol", "VARCHAR(12)", "PK", "NSE ticker symbol (e.g. TCS, INFY, RELIANCE)"],
         ["name", "VARCHAR(100)", "", "Company name"],
         ["sector", "VARCHAR(60)", "", "Industry sector (IT, Banking, Energy, etc.)"],
         ["reference_price", "DECIMAL(12,2)", "", "Anchor price for startup / fallback simulation"],
         ["volatility", "DECIMAL(6,4)", "", "Annualised idiosyncratic volatility σ"],
         ["beta", "DECIMAL(5,3)", "", "Sensitivity β to the broad market factor"],
         ["shares_outstanding", "BIGINT", "", "Total shares (used for market cap & TS-20 index)"],
         ["prev_close", "DECIMAL(12,2)", "", "Previous trading session closing price"],
         ["active", "BOOLEAN", "", "Whether security is active in the universe"],
     ], [22, 22, 8, 48], 9.2),

    ("h2", "7.3 Candles Table"),
    ("p", "The <code>candles</code> table stores historical OHLCV bars for every symbol. A composite primary key <code>(symbol, bar_interval, ts)</code> and index <code>idx_candles_symbol</code> make historical lookups fast and periodic Yahoo Finance merges idempotent."),
    ("table", "Table 7.3", "Structure of the candles table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["symbol", "VARCHAR(12)", "PK", "Stock ticker symbol"],
         ["bar_interval", "VARCHAR(4)", "PK", "Candle granularity ('1d')"],
         ["ts", "TIMESTAMP", "PK", "Bar timestamp (indexed ascending for charts/TA)"],
         ["open", "DECIMAL(12,2)", "", "Opening price"],
         ["high", "DECIMAL(12,2)", "", "Highest price during bar"],
         ["low", "DECIMAL(12,2)", "", "Lowest price during bar"],
         ["close", "DECIMAL(12,2)", "", "Closing price"],
         ["volume", "BIGINT", "", "Traded share volume"],
     ], [20, 22, 8, 50], 9.2),

    ("h2", "7.4 Orders Table"),
    ("p", "The <code>orders</code> table is the core of the trading workflow. It supports five order types, DAY and GTC validity, trailing-stop peak/trough tracking (<code>trail_ref_price</code>) and an integer <code>version</code> column used for optimistic locking during concurrent fill attempts. Table 7.5 summarises the order state machine."),
    ("table", "Table 7.4", "Structure of the orders table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["id", "BIGINT AUTO_INCREMENT", "PK", "Unique order identifier"],
         ["user_id", "BIGINT", "FK", "References users(id) (fk_order_user)"],
         ["symbol", "VARCHAR(12)", "FK", "References stocks(symbol) (fk_order_stock)"],
         ["type", "VARCHAR(14)", "", "MARKET | LIMIT | STOP | STOP_LIMIT | TRAILING_STOP"],
         ["side", "VARCHAR(4)", "", "BUY | SELL"],
         ["quantity / filled_qty", "INT", "", "Total requested shares and executed shares"],
         ["limit_price / stop_price", "DECIMAL(12,2)", "", "Limit price bound and stop trigger price"],
         ["trail_percent / trail_ref_price", "DECIMAL", "", "Trailing offset % and running extreme price"],
         ["tif", "VARCHAR(3)", "", "Time in force: DAY or GTC"],
         ["status", "VARCHAR(16)", "", "Lifecycle state (Table 7.5)"],
         ["version", "INT", "", "Optimistic-locking counter incremented on every update"],
         ["placed_at / updated_at", "TIMESTAMP", "", "Order creation and last state-change timestamps"],
     ], [26, 22, 8, 44], 9.0),
    ("table", "Table 7.5", "Life cycle of an order",
     ["Status", "Meaning", "Next status and trigger"],
     [
         ["OPEN", "Order validated and resting in the order book", "FILLED on price cross; CANCELLED by trader; REJECTED if execution-time cash/holdings fail; EXPIRED after 24h (DAY)"],
         ["PARTIALLY_FILLED", "Portion of quantity filled; remainder still active", "FILLED when remaining quantity executes; CANCELLED or EXPIRED"],
         ["FILLED", "Entire quantity executed and settled into positions/cash", "Final state; immutable"],
         ["CANCELLED", "Cancelled by trader before execution", "Final state; ignored by matching engine"],
         ["REJECTED", "Rejected at execution time due to insufficient cash/holdings", "Final state; notification sent to trader"],
         ["EXPIRED", "Unfilled DAY order expired after 24 hours by ScheduledJobs", "Final state; GTC orders never expire"],
     ], [24, 32, 44], 9.2),

    ("h2", "7.5 Trades Table"),
    ("p", "Every executed fill inserts an immutable record into <code>trades</code> linking back to both <code>orders(id)</code> and <code>users(id)</code>, recording the actual post-slippage fill price and brokerage commission."),
    ("table", "Table 7.6", "Structure of the trades table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["id", "BIGINT AUTO_INCREMENT", "PK", "Unique trade execution identifier"],
         ["order_id", "BIGINT", "FK", "References orders(id) (fk_trade_order)"],
         ["user_id", "BIGINT", "FK", "References users(id) (fk_trade_user)"],
         ["symbol", "VARCHAR(12)", "", "Executed stock symbol"],
         ["side", "VARCHAR(4)", "", "BUY or SELL"],
         ["quantity", "INT", "", "Filled share count"],
         ["price", "DECIMAL(12,2)", "", "Actual execution price (incl. slippage, ₹0.05 tick)"],
         ["commission", "DECIMAL(10,2)", "", "Brokerage fee (0.05% of gross, min ₹5.00)"],
         ["executed_at", "TIMESTAMP", "", "Execution timestamp (indexed with user_id)"],
     ], [20, 24, 8, 48], 9.2),

    ("h2", "7.6 Positions Table"),
    ("p", "The <code>positions</code> table maintains each user’s aggregated average-cost holding per symbol using a composite primary key <code>(user_id, symbol)</code>. When a position is fully sold (<code>quantity = 0</code>), its row is retained so cumulative <code>realized_pnl</code> remains accurately reflected in portfolio analytics."),
    ("table", "Table 7.7", "Structure of the positions table",
     ["Field name", "Data type", "Key", "Description"],
     [
         ["user_id", "BIGINT", "PK, FK", "References users(id) (fk_pos_user)"],
         ["symbol", "VARCHAR(12)", "PK, FK", "References stocks(symbol) (fk_pos_stock)"],
         ["quantity", "INT", "", "Current net shares held (0 when closed)"],
         ["avg_cost", "DECIMAL(12,4)", "", "Weighted average purchase cost per share"],
         ["realized_pnl", "DECIMAL(16,2)", "", "Cumulative realized P&L net of brokerage"],
     ], [20, 22, 12, 46], 9.2),

    ("h2", "7.7 Watchlist and Price Alerts Tables"),
    ("p", "Traders bookmark symbols in <code>watchlist</code> (composite PK <code>(user_id, symbol)</code>) and configure automated server-side price triggers in <code>price_alerts</code> evaluated on every engine tick."),
    ("table", "Table 7.8", "Structure of the watchlist and price_alerts tables",
     ["Table / Field", "Data type", "Key", "Description"],
     [
         ["watchlist.user_id", "BIGINT", "PK", "Owner user ID"],
         ["watchlist.symbol", "VARCHAR(12)", "PK", "Watched NSE ticker"],
         ["watchlist.added_at", "TIMESTAMP", "", "Time added to watchlist"],
         ["price_alerts.id", "BIGINT AUTO_INCREMENT", "PK", "Unique alert identifier"],
         ["price_alerts.user_id", "BIGINT", "FK", "References users(id) (fk_alert_user)"],
         ["price_alerts.symbol", "VARCHAR(12)", "", "Monitored stock symbol"],
         ["price_alerts.direction", "VARCHAR(5)", "", "ABOVE or BELOW trigger direction"],
         ["price_alerts.threshold", "DECIMAL(12,2)", "", "Target trigger price in rupees"],
         ["price_alerts.status", "VARCHAR(10)", "", "ACTIVE | TRIGGERED | CANCELLED"],
         ["price_alerts.created_at / triggered_at", "TIMESTAMP", "", "Alert creation and trigger timestamps"],
     ], [30, 22, 8, 40], 9.0),

    ("h2", "7.8 Notifications, Equity Curve and Audit Log Tables"),
    ("p", "Three auxiliary tables support user feedback, time-series performance tracking and administrative governance: <code>notifications</code> stores unread/read order and alert messages; <code>equity_curve</code> records marked-to-market total equity on every fill and every 30 seconds; and <code>audit_log</code> captures an append-only trail of logins, registrations, orders, fills, cancellations and admin engine actions."),
    ("table", "Table 7.9", "Structure of notifications, equity_curve and audit_log tables",
     ["Table / Field", "Data type", "Key", "Description"],
     [
         ["notifications.id / user_id", "BIGINT", "PK / -", "Notification ID and recipient user"],
         ["notifications.message / kind", "VARCHAR(400) / (12)", "", "Event text and badge kind (ORDER | ALERT | INFO | ADMIN)"],
         ["notifications.read / created_at", "BOOLEAN / TIMESTAMP", "", "Unread flag (indexed with user_id) and timestamp"],
         ["equity_curve.user_id / ts", "BIGINT / TIMESTAMP", "PK", "Composite key per user snapshot timestamp"],
         ["equity_curve.equity", "DECIMAL(16,2)", "", "Total marked-to-market equity (cash + holdings)"],
         ["audit_log.id / user_id", "BIGINT", "PK / -", "Audit sequence ID and actor user ID (NULL for system jobs)"],
         ["audit_log.action / detail / at", "VARCHAR / TIMESTAMP", "", "Action code (LOGIN, FILL, ENGINE_WILD, NEWS_FIRED) & detail"],
     ], [30, 22, 10, 38], 9.0),

    ("h2", "7.9 Database Relationships"),
    ("p", "Table 7.10 summarises the referential integrity relationships and composite indexes defined in <code>schema.sql</code>. The design is in third normal form: every non-key attribute depends solely on its table’s primary key, while derived analytics such as unrealized P&amp;L, market cap, Sharpe ratio and technical indicator scores are computed dynamically rather than duplicated."),
    ("table", "Table 7.10", "Relationships between the tables",
     ["Parent table", "Child table", "Cardinality", "Foreign key / constraint"],
     [
         ["users", "orders", "1 : N", "user_id -> users(id) (fk_order_user)"],
         ["stocks", "orders", "1 : N", "symbol -> stocks(symbol) (fk_order_stock)"],
         ["orders", "trades", "1 : N", "order_id -> orders(id) (fk_trade_order)"],
         ["users", "trades", "1 : N", "user_id -> users(id) (fk_trade_user)"],
         ["users", "positions", "1 : N", "user_id -> users(id) (fk_pos_user); PK (user_id, symbol)"],
         ["stocks", "positions", "1 : N", "symbol -> stocks(symbol) (fk_pos_stock)"],
         ["users", "price_alerts", "1 : N", "user_id -> users(id) (fk_alert_user)"],
         ["stocks", "candles", "1 : N", "symbol indexed via composite PK (symbol, bar_interval, ts)"],
         ["users", "watchlist / equity_curve", "1 : N", "Composite PK (user_id, symbol) and (user_id, ts)"],
     ], [18, 22, 13, 47], 9.2),

    ("h2", "7.10 JDBC Connectivity and HikariCP Pooling"),
    ("p", "All database access flows through a single HikariCP connection pool configured in <code>root-context.xml</code> (Code 7.2). Raw-JDBC DAOs (<code>UserDao</code>, <code>StockDao</code>, <code>CandleDao</code>) borrow connections via <code>ConnectionManager</code> (Code 7.1) using try-with-resources blocks, while Spring DAOs (<code>OrderDao</code>, <code>TradeDao</code>, <code>PositionDao</code>, <code>MiscDao</code>) share the exact same <code>DataSource</code> via <code>JdbcTemplate</code> and <code>DataSourceTransactionManager</code>."),
    ("code", "Code 7.1", "ConnectionManager.java – JDBC connection provider over HikariCP",
"""public class ConnectionManager {
    private final DataSource dataSource;

    public ConnectionManager(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    public Connection getConnection() throws SQLException {
        return dataSource.getConnection();
    }

    public DataSource getDataSource() {
        return dataSource;
    }
}"""),
    ("code", "Code 7.2", "root-context.xml – HikariCP DataSource and transaction manager",
"""<context:property-placeholder ignore-unresolvable="true"/>

<bean id="dataSource" class="com.zaxxer.hikari.HikariDataSource" destroy-method="close">
  <property name="jdbcUrl"
            value="${tradesense.db.url:jdbc:h2:file:C:/Users/Rishab/tradesense-db/tradesense;MODE=MySQL;AUTO_SERVER=TRUE}"/>
  <property name="username" value="sa"/>
  <property name="password" value=""/>
  <property name="driverClassName" value="org.h2.Driver"/>
  <property name="maximumPoolSize" value="20"/>
  <property name="poolName" value="tradesense-pool"/>
</bean>

<bean id="transactionManager"
      class="org.springframework.jdbc.datasource.DataSourceTransactionManager">
  <property name="dataSource" ref="dataSource"/>
</bean>
<tx:annotation-driven transaction-manager="transactionManager"/>"""),
    ("p", "Every raw-JDBC DAO method follows the same disciplined resource pattern: it borrows a pooled connection via <code>ConnectionManager.getConnection()</code> inside a Java try-with-resources block, binds parameters using typed <code>PreparedStatement</code> setters (<code>setString</code>, <code>setLong</code>, <code>setDouble</code>, <code>setTimestamp</code>) and maps each <code>ResultSet</code> row cleanly into a domain model. For bulk historical ingestion, <code>CandleDao.insertBatch()</code> disables auto-commit, batches up to 260 daily OHLCV rows per stock using <code>addBatch()</code>/<code>executeBatch()</code>, commits atomically and restores auto-commit inside a <code>finally</code> guard."),
    ("p", "For multi-table trade settlement, <code>MatchingService.fillOrder()</code> runs inside a Spring <code>@Transactional</code> boundary managed by <code>DataSourceTransactionManager</code>. If any step — the optimistic-lock order update, trade ledger insertion, average-cost position upsert or cash debit/credit — throws a runtime exception, the entire unit of work rolls back cleanly so cash balances and holdings never drift out of sync."),
    ("note", "Connection pooling:",
     "Using HikariCP with 20 pooled connections avoids TCP/file-lock setup overhead on every HTTP request and every 1.5-second matching-engine tick. Because both raw-JDBC DAOs and Spring <code>JdbcTemplate</code> DAOs obtain connections from the same pool, transactional integrity and connection reuse work uniformly across the entire application."),
]
