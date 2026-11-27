# TradeSense — Real-Time Paper Trading & Analytics Platform

**Advanced Java Programming (5th sem) project** — Servlets · JSP · JDBC · Spring

A paper-trading platform on **real NSE (National Stock Exchange) data**. Live quotes come from Yahoo Finance's free public endpoint (no API key, no registration); orders execute against those real prices through a rule-based matching engine; portfolios are tracked with real average-cost accounting. A simulation fallback keeps the platform demonstrable when the market is closed.

## Real-time data flow

| Market state | What you see |
|---|---|
| **NSE open** (Mon–Fri 09:15–15:30 IST) | Badge shows **LIVE · NSE via Yahoo**. Every stock refreshes from the exchange feed every few seconds; prices, volumes, day high/low are actual market values. |
| **NSE closed** | Real last-traded prices + real 1-year daily history (change-%, charts, indicators all genuine); a clearly-labelled simulation drifts prices so the demo stays alive. |
| **Feed unreachable** | Automatic fallback to the simulation model; UI badge states it honestly. |

20-stock NSE universe: TCS, INFY, RELIANCE, HDFCBANK, ICICIBANK, SBIN, BHARTIARTL, ITC, HINDUNILVR, LT, MARUTI, TATAMOTORS, SUNPHARMA, CIPLA, TATASTEEL, HINDALCO, ONGC, WIPRO, HCLTECH, IDEA.

## Feature highlights

| Area | What it does |
|---|---|
| **Live market** | 20-stock Indian-market universe (TCS, INFY, RELIANCE…) priced by a GBM engine with bull/bear regimes, sector correlation, per-stock news events (earnings beats, downgrades, scandals) |
| **Real-time quotes** | SSE stream (`/stream/market`) pushes every tick; prices flash green/red; volume, high/low, market cap, TS index |
| **Order engine** | MARKET / LIMIT / STOP / STOP_LIMIT / TRAILING_STOP orders, DAY/GTC validity, optimistic-locking state machine, slippage + commission model, funds/holding checks |
| **Technical analysis** | 9 indicators in pure Java — SMA, EMA, RSI (Wilder), MACD, Bollinger Bands, ATR, Stochastic %K/%D, OBV, VWAP — combined into a weighted STRONG_BUY→STRONG_SELL signal with per-indicator vote breakdown |
| **Portfolio analytics** | Average-cost positions, realized/unrealized P&L, equity curve, Sharpe ratio, max drawdown, win rate, sector allocation |
| **Alerts & watchlist** | Server-side price alerts (crosses above / falls below) evaluated on every engine tick; watchlists; in-app notification center |
| **Admin console** | Start/pause engine, switch volatility modes (calm/normal/wild), fire news events, user list, full audit log |
| **Security** | PBKDF2-HMAC-SHA256 password hashing (210k iterations, per-user salt), session auth filter, role-based access (trader vs admin) |

## Stack (exactly the syllabus four)

- **Servlets**: `MarketStreamServlet` (async SSE, Servlet 3.0+ style), `AuthFilter`, `DispatcherServlet`
- **JSP**: 13 JSP pages + JSTL (`jakarta.tags.core`) + a custom tag file (`navbar.tag`)
- **JDBC**: raw `PreparedStatement` DAOs (`StockDao`, `UserDao`, `CandleDao`) with manual connection/transaction handling over HikariCP
- **Spring 6**: hybrid config — XML root context (dataSource, tx manager, scheduler) + JavaConfig web context (`@Controller`), `JdbcTemplate` DAOs (`OrderDao`, `TradeDao`, `PositionDao`, `MiscDao`), `@Transactional` fills, `@Scheduled` jobs

Plus: H2 embedded database (zero install), hand-rolled candlestick chart (no JS chart library), dark trading-terminal UI.

## Run it

### Prerequisites
- JDK 17+ (built and tested on 21)
- Maven 3.9+ (or use the bundled scripts with your own paths)

### Option A: Maven + any Servlet 6 container (Tomcat 11)
```bash
mvn package
# deploy target/tradesense.war to Tomcat's webapps/ and start Tomcat
# open http://localhost:8080/tradesense/
```

### Option B: Quick scripts (Windows, paths as on the dev machine)
```bash
tools/tomcat-run.bat        # starts Tomcat with the app
```

## Demo accounts

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | ADMIN (engine controls + audit) |
| `demo` | `demo123` | TRADER |

New users can register (each gets Rs 10,00,000 paper capital).

## Suggested demo flow (2 minutes)

1. **Login** as `demo` → dashboard: live prices, gainers/losers/most-active, market regime badge
2. Click **TCS** → 180-day candlestick chart + technical analysis panel: every indicator's vote and the weighted composite signal
3. **Trade** → place a MARKET BUY 10 INFY → within ~2s the order fills; notification bell shows the fill
4. **Trade** → place a LIMIT BUY at a price below market → watch it rest OPEN in Orders; cancel it
5. **Portfolio** → position with avg cost, unrealized P&L, sector allocation, equity curve filling up (snapshots every 30s)
6. Login as `admin` in another tab → **Admin** → switch volatility to WILD → prices go crazy; fire a news event → headline appears on the quote and price reacts; audit log records everything

## Architecture

```
Browser ──SSE──> MarketStreamServlet ─┐
Browser ──HTTP─> DispatcherServlet   │
                                     ▼
        Controllers (Spring @Controller)
                 │
        ┌────────┴─────────┐
        ▼                  ▼
  MarketEngine       MatchingService ──tick──> order book scan
  (GBM, regimes,     (fills, avg-cost positions,
   sector corr,       cash, commissions, alerts)
   news events)              │
        │                   ▒
        └──> TickListeners (SSE clients, matching)
                 │
        DAO layer: raw JDBC (classic) + Spring JdbcTemplate
                 │
        H2 (file DB) via HikariCP
```

On boot, `DatabaseSeeder` creates the schema, users, the 20-stock universe and 180 days of factor-model price history, so charts and indicators have data immediately.

## Design decisions worth defending in a viva

- **Correlated simulation, not random noise**: `r_i = β_i·r_m + 0.6·r_sector(i) + σ_i·ε_i` — the market moves together, sectors move together; that's why a single factor model is used
- **Optimistic locking on orders** (`version` column): two ticks can't double-fill the same order; the UPDATE's WHERE clause enforces it
- **Wilder smoothing for RSI/ATR** (not naive SMA): the original published method, matching real trading platforms
- **Average-cost position accounting**: the industry-standard method for retail brokers
- **Hybrid Spring config**: XML for infrastructure (auditable in one file), annotations for web logic — a deliberate demonstration of both styles
- **Raw JDBC next to JdbcTemplate**: the brief demands JDBC; showing both the classic pattern and the Spring abstraction (same DataSource, same pool) proves understanding rather than framework reliance

## Known scope limits

- Single-server (no clustering); H2 file DB is intentional for zero-install demo
- Order matching is price-cross based (no order-book depth/queue priorities)
- No short selling (sells require holdings)
- SSE has no auth token (session cookie based, fine for the demo)
