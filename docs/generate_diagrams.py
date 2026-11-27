"""
Generate crisp, publication-grade Chapter 6 diagrams for TradeSense
matching the exact visual style of SmartPark's PlantUML/Graphviz diagrams:
clean white background, crisp dark strokes, subtle cream (#FFF8E6) and
pale blue (#EEF4FA) fills, clear Arial/Times labels, zero overlaps.

Rendered at 2x DPI via Playwright Chromium from self-contained SVG/HTML.
"""
import os
from playwright.sync_api import sync_playwright

OUT = os.path.join("docs", "diagrams")
os.makedirs(OUT, exist_ok=True)

COMMON_DEFS = """
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 1 L 10 5 L 0 9 z" fill="#222"/>
  </marker>
  <marker id="open-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">
    <path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#222" stroke-width="1.5"/>
  </marker>
  <marker id="tri-empty" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto">
    <path d="M 1 1 L 11 6 L 1 11 z" fill="#fff" stroke="#222" stroke-width="1.3"/>
  </marker>
  <style>
    text { font-family: 'Segoe UI', Arial, Helvetica, sans-serif; fill: #111; }
    .title { font-size: 13px; font-weight: 700; }
    .sub { font-size: 11px; fill: #333; }
    .sm { font-size: 10px; fill: #222; }
    .xs { font-size: 9.5px; fill: #333; }
    .mono { font-family: 'Consolas', 'Courier New', monospace; font-size: 9.5px; fill: #111; }
    .tier { fill: #f9fafc; stroke: #666; stroke-width: 1.2; rx: 6; }
    .box { fill: #eef4fa; stroke: #2c4a70; stroke-width: 1.2; rx: 5; }
    .cream { fill: #fff8e6; stroke: #8a6d3b; stroke-width: 1.2; rx: 5; }
    .green { fill: #edf7ed; stroke: #2e7d32; stroke-width: 1.2; rx: 5; }
    .grp { fill: #ffffff; stroke: #777; stroke-width: 1; stroke-dasharray: 4 3; rx: 5; }
    .line { fill: none; stroke: #222; stroke-width: 1.25; }
    .dash { fill: none; stroke: #333; stroke-width: 1.15; stroke-dasharray: 5 3; }
    .tbl-hdr { fill: #d9dee8; stroke: #333; stroke-width: 1.1; }
    .tbl-body { fill: #ffffff; stroke: #333; stroke-width: 1.1; }
    .actor { fill: none; stroke: #222; stroke-width: 1.5; }
  </style>
</defs>
"""

def stick_actor(cx, top_y, label):
    return f"""
    <circle cx="{cx}" cy="{top_y+10}" r="8" class="actor"/>
    <line x1="{cx}" y1="{top_y+18}" x2="{cx}" y2="{top_y+42}" class="actor"/>
    <line x1="{cx-13}" y1="{top_y+26}" x2="{cx+13}" y2="{top_y+26}" class="actor"/>
    <line x1="{cx}" y1="{top_y+42}" x2="{cx-11}" y2="{top_y+58}" class="actor"/>
    <line x1="{cx}" y1="{top_y+42}" x2="{cx+11}" y2="{top_y+58}" class="actor"/>
    <text x="{cx}" y="{top_y+73}" text-anchor="middle" class="sm" font-weight="700">{label}</text>
    """

def wrap_svg(w, h, inner):
    return f"""<!DOCTYPE html><html><body style="margin:0;padding:0;background:#fff;">
    <svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
    <rect width="{w}" height="{h}" fill="#ffffff"/>
    {COMMON_DEFS}
    {inner}
    </svg></body></html>"""

# ------------------------------------------------------------------
# Figure 6.1: System Architecture of TradeSense
# ------------------------------------------------------------------
FIG_6_1 = wrap_svg(820, 620, """
  <!-- Client Tier -->
  <rect x="210" y="12" width="400" height="84" class="cream"/>
  <text x="410" y="30" text-anchor="middle" class="title">Client Tier (Web Browser)</text>
  <rect x="228" y="38" width="364" height="48" class="box"/>
  <text x="410" y="54" text-anchor="middle" class="sm">HTML5 + CSS3 Dark Terminal UI rendered by JSP / JSTL</text>
  <text x="410" y="68" text-anchor="middle" class="xs">TradingView Lightweight Charts v4 · EventSource (SSE) · Order Ticket Estimator</text>
  <text x="410" y="80" text-anchor="middle" class="xs">Responsive Grid (Desktop 1366px &amp; Mobile 390px)</text>

  <!-- Arrows Client <-> App -->
  <path d="M 355 96 L 355 128" class="line" marker-end="url(#arrow)"/>
  <text x="275" y="116" text-anchor="middle" class="xs">HTTP GET / POST + CSRF</text>
  <path d="M 465 128 L 465 96" class="line" marker-end="url(#arrow)"/>
  <text x="555" y="116" text-anchor="middle" class="xs">HTML Views / JSON / SSE Push</text>

  <!-- Application Tier -->
  <rect x="20" y="130" width="780" height="365" class="tier"/>
  <text x="410" y="149" text-anchor="middle" class="title">Application Tier — Apache Tomcat 11 (Jakarta Servlet 6.0 / JSP 3.1 / Spring 6.2)</text>

  <!-- Filter + Async Servlet row -->
  <rect x="195" y="158" width="275" height="48" class="cream"/>
  <text x="332" y="175" text-anchor="middle" class="sm" font-weight="700">AuthFilter (/*)</text>
  <text x="332" y="190" text-anchor="middle" class="xs">UTF-8 · CSRF Token · Session Guard · /admin Role Gate</text>

  <rect x="505" y="158" width="275" height="48" class="green"/>
  <text x="642" y="175" text-anchor="middle" class="sm" font-weight="700">MarketStreamServlet (/stream/market)</text>
  <text x="642" y="190" text-anchor="middle" class="xs">Jakarta Servlet AsyncContext · Server-Sent Events</text>

  <!-- Spring MVC Controllers -->
  <rect x="40" y="224" width="470" height="72" class="grp"/>
  <text x="275" y="238" text-anchor="middle" class="xs" font-weight="700">Controller Layer (Spring MVC DispatcherServlet + WebConfig)</text>
  <rect x="52" y="245" width="142" height="42" class="box"/>
  <text x="123" y="261" text-anchor="middle" class="xs" font-weight="700">Auth &amp; Market</text>
  <text x="123" y="275" text-anchor="middle" class="xs">AuthController, MarketController</text>
  <rect x="204" y="245" width="146" height="42" class="box"/>
  <text x="277" y="261" text-anchor="middle" class="xs" font-weight="700">Trading &amp; Portfolio</text>
  <text x="277" y="275" text-anchor="middle" class="xs">TradeController, PortfolioController</text>
  <rect x="360" y="245" width="140" height="42" class="box"/>
  <text x="430" y="261" text-anchor="middle" class="xs" font-weight="700">Alerts &amp; Admin</text>
  <text x="430" y="275" text-anchor="middle" class="xs">Watchlist, Notification, Admin</text>

  <!-- Views -->
  <rect x="40" y="312" width="210" height="76" class="cream"/>
  <text x="145" y="328" text-anchor="middle" class="sm" font-weight="700">View Layer (JSP + JSTL)</text>
  <text x="145" y="344" text-anchor="middle" class="xs">14 JSP pages under /WEB-INF/jsp/</text>
  <text x="145" y="358" text-anchor="middle" class="xs">Custom tag: navbar.tag</text>
  <text x="145" y="372" text-anchor="middle" class="xs">Zero Java scriptlets; c:out escaped</text>

  <!-- Domain Engines & Services -->
  <rect x="270" y="312" width="510" height="76" class="grp"/>
  <text x="525" y="326" text-anchor="middle" class="xs" font-weight="700">Service &amp; Real-Time Engine Layer (Spring Root Context)</text>
  <rect x="282" y="334" width="154" height="45" class="green"/>
  <text x="359" y="350" text-anchor="middle" class="xs" font-weight="700">MarketEngine + YahooFeed</text>
  <text x="359" y="364" text-anchor="middle" class="xs">Live NSE poll / GBM Factor Sim</text>
  <rect x="446" y="334" width="160" height="45" class="box"/>
  <text x="526" y="350" text-anchor="middle" class="xs" font-weight="700">Matching &amp; Portfolio</text>
  <text x="526" y="364" text-anchor="middle" class="xs">5 Order Types · Avg Cost · Risk</text>
  <rect x="616" y="334" width="152" height="45" class="box"/>
  <text x="692" y="350" text-anchor="middle" class="xs" font-weight="700">TechnicalAnalysisService</text>
  <text x="692" y="364" text-anchor="middle" class="xs">9 Pure-Java Indicators · Score</text>

  <!-- DAO & Pool Row -->
  <rect x="40" y="406" width="240" height="74" class="box"/>
  <text x="160" y="422" text-anchor="middle" class="sm" font-weight="700">Raw JDBC DAOs</text>
  <text x="160" y="438" text-anchor="middle" class="xs">ConnectionManager · UserDao</text>
  <text x="160" y="452" text-anchor="middle" class="xs">StockDao · CandleDao (batch)</text>
  <text x="160" y="466" text-anchor="middle" class="xs">PreparedStatement + try-with-resources</text>

  <rect x="300" y="406" width="250" height="74" class="box"/>
  <text x="425" y="422" text-anchor="middle" class="sm" font-weight="700">Spring JdbcTemplate DAOs</text>
  <text x="425" y="438" text-anchor="middle" class="xs">OrderDao (Optimistic Locking)</text>
  <text x="425" y="452" text-anchor="middle" class="xs">TradeDao · PositionDao · MiscDao</text>
  <text x="425" y="466" text-anchor="middle" class="xs">@Transactional DataSourceTxManager</text>

  <rect x="570" y="406" width="210" height="74" class="cream"/>
  <text x="675" y="422" text-anchor="middle" class="sm" font-weight="700">Bootstrap &amp; Pool</text>
  <text x="675" y="438" text-anchor="middle" class="xs">HikariCP Pool (max 20 conns)</text>
  <text x="675" y="452" text-anchor="middle" class="xs">DatabaseSeeder (20 NSE stocks)</text>
  <text x="675" y="466" text-anchor="middle" class="xs">ScheduledJobs (snapshots/expiry)</text>

  <!-- Internal Arrows -->
  <path d="M 332 206 L 332 224" class="line" marker-end="url(#arrow)"/>
  <path d="M 145 296 L 145 312" class="line" marker-end="url(#arrow)"/>
  <path d="M 390 296 L 450 312" class="line" marker-end="url(#arrow)"/>
  <path d="M 642 206 L 642 290 L 380 290 L 380 334" class="dash" marker-end="url(#arrow)"/>
  <path d="M 359 379 L 220 406" class="line" marker-end="url(#arrow)"/>
  <path d="M 526 379 L 450 406" class="line" marker-end="url(#arrow)"/>

  <!-- Data & External Tier -->
  <rect x="90" y="528" width="310" height="76" class="cream"/>
  <text x="245" y="548" text-anchor="middle" class="title">Data Tier — H2 Relational Database</text>
  <text x="245" y="566" text-anchor="middle" class="sm">H2 2.2.224 (MODE=MySQL, AUTO_SERVER)</text>
  <text x="245" y="582" text-anchor="middle" class="xs">11 Tables · Foreign Keys · Unique Keys · 5 Indexes</text>

  <rect x="460" y="528" width="280" height="76" class="green"/>
  <text x="600" y="548" text-anchor="middle" class="title">External Feed — Yahoo Finance</text>
  <text x="600" y="566" text-anchor="middle" class="sm">NSE Equity Quotes &amp; OHLCV Candles</text>
  <text x="600" y="582" text-anchor="middle" class="xs">HTTPS Chart API (TCS.NS … IDEA.NS)</text>

  <path d="M 245 495 L 245 528" class="line" marker-end="url(#arrow)"/>
  <text x="175" y="516" text-anchor="middle" class="xs">JDBC / HikariCP</text>
  <path d="M 600 495 L 600 528" class="dash" marker-end="url(#arrow)"/>
  <text x="678" y="516" text-anchor="middle" class="xs">HTTPS JSON (off-thread)</text>
""")

# ------------------------------------------------------------------
# Figure 6.2: Use Case Diagram
# ------------------------------------------------------------------
def uc(cx, cy, rx, ry, t1, t2=""):
    txt = f'<text x="{cx}" y="{cy+4}" text-anchor="middle" class="xs">{t1}</text>' if not t2 else \
          f'<text x="{cx}" y="{cy-2}" text-anchor="middle" class="xs">{t1}</text><text x="{cx}" y="{cy+11}" text-anchor="middle" class="xs">{t2}</text>'
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#eef4fa" stroke="#2c4a70" stroke-width="1.2"/>{txt}'

FIG_6_2 = wrap_svg(780, 620, f"""
  <rect x="155" y="16" width="470" height="588" fill="#ffffff" stroke="#333" stroke-width="1.4" rx="6"/>
  <text x="390" y="34" text-anchor="middle" class="title">TradeSense Paper Trading &amp; Analytics Platform</text>

  <!-- Trader Zone -->
  <rect x="175" y="46" width="430" height="365" class="grp"/>
  <text x="390" y="61" text-anchor="middle" class="xs" font-weight="700">Trader Workspace</text>

  {uc(310, 92, 92, 18, "Register &amp; Log In / Out")}
  {uc(310, 140, 106, 19, "View Live Dashboard &amp;", "Market Screener (SSE)")}
  {uc(310, 190, 108, 19, "Inspect Candlestick Chart", "&amp; 9-Indicator TA Signal")}
  {uc(310, 244, 96, 19, "Place Order (Market/", "Limit/Stop/Trailing)")}
  {uc(512, 244, 78, 19, "Server-Side Match", "&amp; Avg-Cost Fill")}
  {uc(310, 296, 98, 18, "Cancel Open Orders &amp;", "View Trade History")}
  {uc(310, 344, 104, 19, "Analyze Portfolio, Sharpe,", "Drawdown &amp; CSV Export")}
  {uc(310, 388, 102, 17, "Manage Watchlist &amp; Price Alerts")}

  <!-- Admin Zone -->
  <rect x="175" y="424" width="430" height="166" class="grp"/>
  <text x="390" y="439" text-anchor="middle" class="xs" font-weight="700">Administration</text>
  {uc(390, 468, 118, 18, "Pause / Resume Market Engine")}
  {uc(390, 512, 128, 18, "Switch Volatility (Calm/Normal/Wild)", "&amp; Fire News Shocks")}
  {uc(390, 558, 122, 19, "View Users, Trader Leaderboard", "&amp; Immutable Audit Log")}

  <!-- Actors -->
  {stick_actor(65, 65, "Visitor")}
  {stick_actor(65, 225, "Registered Trader")}
  {stick_actor(710, 465, "Administrator")}

  <!-- Generalization Trader -> Visitor -->
  <line x1="65" y1="220" x2="65" y2="145" class="line" marker-end="url(#tri-empty)"/>

  <!-- Visitor links -->
  <line x1="90" y1="95" x2="218" y2="92" class="line"/>

  <!-- Trader links -->
  <line x1="95" y1="250" x2="204" y2="144" class="line"/>
  <line x1="95" y1="254" x2="202" y2="192" class="line"/>
  <line x1="95" y1="258" x2="214" y2="244" class="line"/>
  <line x1="95" y1="262" x2="212" y2="296" class="line"/>
  <line x1="95" y1="268" x2="206" y2="344" class="line"/>
  <line x1="95" y1="274" x2="208" y2="388" class="line"/>

  <!-- Include link -->
  <line x1="406" y1="244" x2="434" y2="244" class="dash" marker-end="url(#open-arrow)"/>
  <text x="420" y="236" text-anchor="middle" class="xs">&laquo;include&raquo;</text>

  <!-- Admin links -->
  <line x1="685" y1="490" x2="508" y2="468" class="line"/>
  <line x1="685" y1="498" x2="518" y2="512" class="line"/>
  <line x1="685" y1="508" x2="512" y2="558" class="line"/>
""")

# ------------------------------------------------------------------
# Figure 6.3: DFD Level 0 (Context Diagram)
# ------------------------------------------------------------------
FIG_6_3 = wrap_svg(760, 470, """
  <!-- External Entity: Trader -->
  <rect x="305" y="18" width="150" height="46" class="cream"/>
  <text x="380" y="38" text-anchor="middle" class="sm" font-weight="700">Trader</text>
  <text x="380" y="53" text-anchor="middle" class="xs">(Retail Learner)</text>

  <!-- Central Process -->
  <circle cx="380" cy="232" r="76" fill="#eef4fa" stroke="#2c4a70" stroke-width="1.6"/>
  <text x="380" y="206" text-anchor="middle" class="title">0</text>
  <text x="380" y="226" text-anchor="middle" class="title">TradeSense</text>
  <text x="380" y="243" text-anchor="middle" class="sm">Real-Time Paper Trading</text>
  <text x="380" y="258" text-anchor="middle" class="sm">&amp; Analytics Platform</text>

  <!-- External Entity: Administrator -->
  <rect x="305" y="402" width="150" height="46" class="cream"/>
  <text x="380" y="429" text-anchor="middle" class="sm" font-weight="700">Administrator</text>

  <!-- External Entity: Yahoo Finance -->
  <rect x="595" y="208" width="145" height="48" class="green"/>
  <text x="667" y="228" text-anchor="middle" class="sm" font-weight="700">Yahoo Finance</text>
  <text x="667" y="244" text-anchor="middle" class="xs">(NSE Market Feed)</text>

  <!-- Trader <-> Process -->
  <path d="M 305 46 C 180 65, 180 180, 308 212" class="line" marker-end="url(#arrow)"/>
  <text x="150" y="102" text-anchor="middle" class="xs">registration &amp; login credentials,</text>
  <text x="150" y="116" text-anchor="middle" class="xs">order tickets (Market/Limit/Stop),</text>
  <text x="150" y="130" text-anchor="middle" class="xs">cancellations, watchlist symbols,</text>
  <text x="150" y="144" text-anchor="middle" class="xs">price alerts, timeframe selections</text>

  <path d="M 412 162 C 425 110, 425 90, 412 64" class="line" marker-end="url(#arrow)"/>
  <text x="530" y="96" text-anchor="middle" class="xs">live SSE quotes &amp; TS-20 index,</text>
  <text x="530" y="110" text-anchor="middle" class="xs">candlestick charts &amp; TA signals,</text>
  <text x="530" y="124" text-anchor="middle" class="xs">fill notifications, portfolio P&amp;L,</text>
  <text x="530" y="138" text-anchor="middle" class="xs">Sharpe/drawdown &amp; CSV export</text>

  <!-- Admin <-> Process -->
  <path d="M 348 302 C 290 340, 290 385, 340 402" class="line" marker-end="url(#arrow)"/>
  <text x="195" y="344" text-anchor="middle" class="xs">platform metrics, user accounts,</text>
  <text x="195" y="358" text-anchor="middle" class="xs">trader leaderboard rankings,</text>
  <text x="195" y="372" text-anchor="middle" class="xs">immutable audit trail</text>

  <path d="M 420 402 C 460 375, 455 330, 412 302" class="line" marker-end="url(#arrow)"/>
  <text x="550" y="346" text-anchor="middle" class="xs">admin login, engine start/pause,</text>
  <text x="550" y="360" text-anchor="middle" class="xs">volatility mode (Calm/Normal/Wild),</text>
  <text x="550" y="374" text-anchor="middle" class="xs">news shock triggers</text>

  <!-- Yahoo <-> Process -->
  <path d="M 456 222 L 595 222" class="line" marker-end="url(#arrow)"/>
  <text x="526" y="214" text-anchor="middle" class="xs">NSE symbol requests</text>
  <path d="M 595 244 L 456 244" class="line" marker-end="url(#arrow)"/>
  <text x="526" y="260" text-anchor="middle" class="xs">live quotes &amp; OHLCV JSON</text>
""")

# ------------------------------------------------------------------
# Figure 6.4: DFD Level 1 (a) - Trader Processes
# ------------------------------------------------------------------
def dfd_proc(cx, cy, r, num, l1, l2=""):
    t2 = f'<text x="{cx}" y="{cy+16}" text-anchor="middle" class="xs">{l2}</text>' if l2 else ""
    return f"""
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="#eef4fa" stroke="#2c4a70" stroke-width="1.3"/>
    <text x="{cx}" y="{cy-10}" text-anchor="middle" class="xs" font-weight="700">{num}</text>
    <text x="{cx}" y="{cy+4}" text-anchor="middle" class="xs">{l1}</text>
    {t2}"""

def dfd_store(x, y, w, h, code, name):
    return f"""
    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="#333" stroke-width="1.2"/>
    <line x1="{x+32}" y1="{y}" x2="{x+32}" y2="{y+h}" stroke="#333" stroke-width="1.1"/>
    <text x="{x+16}" y="{y+h/2+4}" text-anchor="middle" class="xs" font-weight="700">{code}</text>
    <text x="{x+32+(w-32)/2}" y="{y+h/2+4}" text-anchor="middle" class="mono">{name}</text>"""

FIG_6_4 = wrap_svg(800, 560, f"""
  <rect x="24" y="245" width="90" height="44" class="cream"/>
  <text x="69" y="271" text-anchor="middle" class="sm" font-weight="700">Trader</text>

  {dfd_proc(340, 62, 42, "1.0", "Register &amp;", "Authenticate")}
  {dfd_proc(340, 162, 42, "2.0", "Stream Quotes", "&amp; Run TA")}
  {dfd_proc(340, 268, 42, "3.0", "Place &amp; Cancel", "Orders")}
  {dfd_proc(340, 376, 42, "4.0", "Match Orders", "&amp; Update Cash")}
  {dfd_proc(340, 484, 42, "5.0", "Portfolio,", "Watchlist &amp; Alerts")}

  {dfd_store(585, 44, 185, 32, "D1", "users")}
  {dfd_store(585, 112, 185, 32, "D2", "stocks")}
  {dfd_store(585, 164, 185, 32, "D3", "candles")}
  {dfd_store(585, 248, 185, 32, "D4", "orders")}
  {dfd_store(585, 316, 185, 32, "D5", "trades")}
  {dfd_store(585, 376, 185, 32, "D6", "positions")}
  {dfd_store(585, 442, 185, 32, "D7", "watchlist / alerts")}
  {dfd_store(585, 498, 185, 32, "D8", "equity / notifs")}

  <!-- Trader <-> Processes -->
  <path d="M 85 245 C 120 110, 210 60, 298 55" class="line" marker-end="url(#arrow)"/>
  <text x="180" y="96" text-anchor="middle" class="xs">credentials</text>
  <path d="M 300 78 C 210 92, 140 155, 95 245" class="line" marker-end="url(#arrow)"/>
  <text x="200" y="135" text-anchor="middle" class="xs">session + CSRF</text>

  <path d="M 114 252 L 299 170" class="line" marker-end="url(#arrow)"/>
  <text x="195" y="196" text-anchor="middle" class="xs">symbol / filter</text>
  <path d="M 302 184 L 114 260" class="line" marker-end="url(#arrow)"/>
  <text x="220" y="232" text-anchor="middle" class="xs">SSE quotes, charts, TA</text>

  <path d="M 114 268 L 298 268" class="line" marker-end="url(#arrow)"/>
  <text x="206" y="262" text-anchor="middle" class="xs">order ticket / cancel</text>

  <path d="M 300 370 L 106 289" class="line" marker-end="url(#arrow)"/>
  <text x="198" y="346" text-anchor="middle" class="xs">fills &amp; notifications</text>

  <path d="M 75 289 C 110 420, 190 480, 298 484" class="line" marker-end="url(#arrow)"/>
  <text x="155" y="422" text-anchor="middle" class="xs">watchlist / alert</text>
  <path d="M 304 464 C 215 440, 145 385, 92 289" class="line" marker-end="url(#arrow)"/>
  <text x="210" y="410" text-anchor="middle" class="xs">P&amp;L, curve, CSV</text>

  <!-- Processes <-> Data stores -->
  <path d="M 382 60 L 585 60" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="53" text-anchor="middle" class="xs">PBKDF2 hash / login</text>
  <path d="M 585 128 L 382 152" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="132" text-anchor="middle" class="xs">universe</text>
  <path d="M 585 178 L 382 170" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="170" text-anchor="middle" class="xs">OHLCV bars</text>

  <path d="M 382 264 L 585 264" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="257" text-anchor="middle" class="xs">OPEN / CANCELLED</text>
  <path d="M 382 280 L 585 72" class="dash" marker-end="url(#arrow)"/>
  <text x="495" y="218" text-anchor="middle" class="xs">cash check</text>

  <path d="M 585 274 L 380 360" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="305" text-anchor="middle" class="xs">open orders (ver)</text>
  <path d="M 382 368 L 585 332" class="line" marker-end="url(#arrow)"/>
  <text x="495" y="342" text-anchor="middle" class="xs">trade fill</text>
  <path d="M 382 384 L 585 392" class="line" marker-end="url(#arrow)"/>
  <text x="495" y="384" text-anchor="middle" class="xs">avg-cost upsert</text>
  <path d="M 374 402 L 585 508" class="line" marker-end="url(#arrow)"/>
  <text x="495" y="438" text-anchor="middle" class="xs">fill notif &amp; equity</text>

  <path d="M 382 478 L 585 458" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="464" text-anchor="middle" class="xs">symbols / alerts</text>
  <path d="M 585 516 L 382 496" class="line" marker-end="url(#arrow)"/>
  <text x="485" y="520" text-anchor="middle" class="xs">equity history</text>
""")

# ------------------------------------------------------------------
# Figure 6.5: DFD Level 1 (b) - Admin & Engine Processes
# ------------------------------------------------------------------
FIG_6_5 = wrap_svg(780, 390, f"""
  <rect x="24" y="155" width="110" height="44" class="cream"/>
  <text x="79" y="181" text-anchor="middle" class="sm" font-weight="700">Administrator</text>

  {dfd_proc(335, 70, 42, "6.0", "Control Engine", "&amp; News")}
  {dfd_proc(335, 195, 42, "7.0", "Monitor Users", "&amp; Leaderboard")}
  {dfd_proc(335, 318, 42, "8.0", "Scheduled Jobs", "&amp; Yahoo Sync")}

  {dfd_store(565, 46, 185, 32, "D9", "audit_log")}
  {dfd_store(565, 118, 185, 32, "D1", "users")}
  {dfd_store(565, 180, 185, 32, "D6", "positions / trades")}
  {dfd_store(565, 252, 185, 32, "D3", "candles / stocks")}
  {dfd_store(565, 322, 185, 32, "D4", "orders / equity")}

  <path d="M 110 155 L 295 78" class="line" marker-end="url(#arrow)"/>
  <text x="195" y="102" text-anchor="middle" class="xs">start/pause, vol, news</text>
  <path d="M 134 177 L 293 193" class="line" marker-end="url(#arrow)"/>
  <text x="215" y="176" text-anchor="middle" class="xs">console / leaderboard req</text>
  <path d="M 294 208 L 134 192" class="line" marker-end="url(#arrow)"/>
  <text x="210" y="216" text-anchor="middle" class="xs">KPIs, rankings, audit</text>

  <path d="M 377 62 L 565 62" class="line" marker-end="url(#arrow)"/>
  <text x="470" y="55" text-anchor="middle" class="xs">ENGINE_* / NEWS_FIRED</text>

  <path d="M 565 134 L 377 182" class="line" marker-end="url(#arrow)"/>
  <text x="475" y="150" text-anchor="middle" class="xs">user balances</text>
  <path d="M 565 196 L 377 196" class="line" marker-end="url(#arrow)"/>
  <text x="475" y="190" text-anchor="middle" class="xs">holdings &amp; turnover</text>
  <path d="M 565 74 L 374 176" class="dash" marker-end="url(#arrow)"/>

  <path d="M 377 308 L 565 268" class="line" marker-end="url(#arrow)"/>
  <text x="475" y="280" text-anchor="middle" class="xs">MERGE 1d candles</text>
  <path d="M 377 328 L 565 338" class="line" marker-end="url(#arrow)"/>
  <text x="475" y="348" text-anchor="middle" class="xs">30s equity / expire DAY</text>
""")

# ------------------------------------------------------------------
# Figure 6.6: Entity Relationship Diagram (11 tables)
# ------------------------------------------------------------------
def er_table(x, y, w, title, cols):
    lh = 14
    h = 22 + len(cols) * lh + 6
    rows = ""
    for i, c in enumerate(cols):
        bold = ' font-weight="700"' if "PK" in c else ""
        rows += f'<text x="{x+7}" y="{y+34+i*lh}" class="mono"{bold}>{c}</text>'
    return f"""
    <rect x="{x}" y="{y}" width="{w}" height="22" class="tbl-hdr"/>
    <text x="{x+w/2}" y="{y+15}" text-anchor="middle" class="sm" font-weight="700">{title}</text>
    <rect x="{x}" y="{y+22}" width="{w}" height="{h-22}" class="tbl-body"/>
    {rows}"""

FIG_6_6 = wrap_svg(840, 680, f"""
  <!-- Top row: users & stocks -->
  {er_table(20, 16, 235, "users", [
      "● id : BIGINT «PK»",
      "username : VARCHAR(40) «UQ»",
      "password_hash : VARCHAR(160)",
      "full_name : VARCHAR(100)",
      "email : VARCHAR(120) «UQ»",
      "role : VARCHAR(10)",
      "cash_balance : DECIMAL(16,2)",
      "created_at / last_login_at"
  ])}
  {er_table(575, 16, 245, "stocks", [
      "● symbol : VARCHAR(12) «PK»",
      "name : VARCHAR(100)",
      "sector : VARCHAR(60)",
      "reference_price : DECIMAL(12,2)",
      "volatility : DECIMAL(6,4)",
      "beta : DECIMAL(5,3)",
      "shares_outstanding : BIGINT",
      "prev_close / active"
  ])}

  <!-- Second row: orders, positions, candles -->
  {er_table(20, 212, 235, "orders", [
      "● id : BIGINT «PK»",
      "user_id : BIGINT «FK»",
      "symbol : VARCHAR(12) «FK»",
      "type : VARCHAR(14)",
      "side : VARCHAR(4)",
      "quantity / filled_qty : INT",
      "limit_price / stop_price",
      "trail_percent / trail_ref_price",
      "tif / status / version : INT",
      "placed_at / updated_at"
  ])}
  {er_table(305, 224, 225, "positions", [
      "● user_id : BIGINT «PK,FK»",
      "● symbol : VARCHAR(12) «PK,FK»",
      "quantity : INT",
      "avg_cost : DECIMAL(12,4)",
      "realized_pnl : DECIMAL(16,2)"
  ])}
  {er_table(580, 224, 240, "candles", [
      "● symbol : VARCHAR(12) «PK»",
      "● bar_interval : VARCHAR(4) «PK»",
      "● ts : TIMESTAMP «PK»",
      "open / high / low : DECIMAL",
      "close : DECIMAL(12,2)",
      "volume : BIGINT"
  ])}

  <!-- Third row: trades, watchlist, price_alerts -->
  {er_table(20, 422, 235, "trades", [
      "● id : BIGINT «PK»",
      "order_id : BIGINT «FK»",
      "user_id : BIGINT «FK»",
      "symbol : VARCHAR(12)",
      "side : VARCHAR(4)",
      "quantity : INT",
      "price : DECIMAL(12,2)",
      "commission : DECIMAL(10,2)",
      "executed_at : TIMESTAMP"
  ])}
  {er_table(305, 360, 225, "watchlist", [
      "● user_id : BIGINT «PK»",
      "● symbol : VARCHAR(12) «PK»",
      "added_at : TIMESTAMP"
  ])}
  {er_table(305, 456, 225, "price_alerts", [
      "● id : BIGINT «PK»",
      "user_id : BIGINT «FK»",
      "symbol : VARCHAR(12)",
      "direction : VARCHAR(5)",
      "threshold : DECIMAL(12,2)",
      "status : VARCHAR(10)",
      "created_at / triggered_at"
  ])}

  <!-- Right bottom: notifications, equity_curve, audit_log -->
  {er_table(580, 360, 240, "notifications", [
      "● id : BIGINT «PK»",
      "user_id : BIGINT",
      "message : VARCHAR(400)",
      "kind : VARCHAR(12)",
      "read : BOOLEAN",
      "created_at : TIMESTAMP"
  ])}
  {er_table(580, 492, 240, "equity_curve", [
      "● user_id : BIGINT «PK»",
      "● ts : TIMESTAMP «PK»",
      "equity : DECIMAL(16,2)"
  ])}
  {er_table(580, 578, 240, "audit_log", [
      "● id : BIGINT «PK»",
      "user_id : BIGINT",
      "action : VARCHAR(60)",
      "detail : VARCHAR(500)",
      "at : TIMESTAMP"
  ])}

  <!-- Relationship Lines -->
  <!-- users 1:N orders -->
  <path d="M 110 156 L 110 212" class="line" marker-end="url(#arrow)"/>
  <text x="122" y="188" class="xs">1:N places</text>

  <!-- orders 1:N trades -->
  <path d="M 110 380 L 110 422" class="line" marker-end="url(#arrow)"/>
  <text x="122" y="405" class="xs">1:N fills</text>

  <!-- users 1:N positions -->
  <path d="M 255 110 L 350 110 L 350 224" class="line" marker-end="url(#arrow)"/>
  <text x="305" y="104" class="xs">1:N holds</text>

  <!-- stocks 1:N positions -->
  <path d="M 575 110 L 470 110 L 470 224" class="line" marker-end="url(#arrow)"/>
  <text x="520" y="104" class="xs">1:N</text>

  <!-- stocks 1:N orders -->
  <path d="M 575 140 L 278 140 L 278 242 L 255 242" class="line" marker-end="url(#arrow)"/>
  <text x="415" y="135" class="xs">1:N traded in</text>

  <!-- stocks 1:N candles -->
  <path d="M 700 156 L 700 224" class="line" marker-end="url(#arrow)"/>
  <text x="712" y="194" class="xs">1:N OHLCV</text>

  <!-- users 1:N watchlist & alerts -->
  <path d="M 255 128 L 288 128 L 288 386 L 305 386" class="line" marker-end="url(#arrow)"/>
  <path d="M 288 386 L 288 505 L 305 505" class="line" marker-end="url(#arrow)"/>
  <text x="275" y="470" class="xs" transform="rotate(-90 275 470)">1:N watches / alerts</text>

  <!-- users -> notifications / equity / audit -->
  <path d="M 530 410 L 555 410 L 555 410 L 580 410" class="dash" marker-end="url(#arrow)"/>
  <path d="M 555 410 L 555 524 L 580 524" class="dash" marker-end="url(#arrow)"/>
  <path d="M 555 524 L 555 618 L 580 618" class="dash" marker-end="url(#arrow)"/>
  <text x="546" y="575" class="xs" transform="rotate(-90 546 575)">user_id logs</text>
""")

# ------------------------------------------------------------------
# Figure 6.7: Activity Diagram (Order Placement & Matching)
# ------------------------------------------------------------------
FIG_6_7 = wrap_svg(820, 620, """
  <!-- Left Diagram: Order Placement -->
  <text x="200" y="20" text-anchor="middle" class="title">(a) Order Placement Workflow</text>
  <line x1="20" y1="30" x2="395" y2="30" stroke="#333" stroke-width="1.2"/>
  <line x1="185" y1="30" x2="185" y2="590" stroke="#333" stroke-width="1"/>
  <line x1="20" y1="30" x2="20" y2="590" stroke="#333" stroke-width="1"/>
  <line x1="395" y1="30" x2="395" y2="590" stroke="#333" stroke-width="1"/>
  <text x="102" y="46" text-anchor="middle" class="sm" font-weight="700">Trader</text>
  <text x="290" y="46" text-anchor="middle" class="sm" font-weight="700">TradeController &amp; DB</text>
  <line x1="20" y1="53" x2="395" y2="53" stroke="#333" stroke-width="1"/>

  <circle cx="102" cy="70" r="7" fill="#222"/>
  <line x1="102" y1="77" x2="102" y2="95" class="line" marker-end="url(#arrow)"/>
  <rect x="34" y="96" width="136" height="40" class="box"/>
  <text x="102" y="113" text-anchor="middle" class="xs">Select symbol, side,</text>
  <text x="102" y="126" text-anchor="middle" class="xs">order type, qty &amp; TIF</text>

  <path d="M 102 136 L 102 162 L 222 162" class="line" marker-end="url(#arrow)"/>
  <rect x="223" y="142" width="150" height="40" class="cream"/>
  <text x="298" y="159" text-anchor="middle" class="xs">AuthFilter verifies</text>
  <text x="298" y="172" text-anchor="middle" class="xs">session &amp; CSRF token</text>

  <line x1="298" y1="182" x2="298" y2="208" class="line" marker-end="url(#arrow)"/>
  <polygon points="298,209 362,232 298,255 234,232" fill="#fff" stroke="#333" stroke-width="1.2"/>
  <text x="298" y="235" text-anchor="middle" class="xs">Inputs &amp; funds OK?</text>

  <!-- No branch -->
  <path d="M 234 232 L 102 232 L 102 260" class="line" marker-end="url(#arrow)"/>
  <text x="168" y="226" text-anchor="middle" class="xs">no</text>
  <rect x="34" y="261" width="136" height="36" fill="#fdecec" stroke="#c0392b" stroke-width="1.1" rx="5"/>
  <text x="102" y="283" text-anchor="middle" class="xs">Flash error &amp; redirect</text>
  <circle cx="102" cy="322" r="8" fill="none" stroke="#222" stroke-width="1.4"/>
  <circle cx="102" cy="322" r="4.5" fill="#222"/>
  <line x1="102" y1="297" x2="102" y2="313" class="line" marker-end="url(#arrow)"/>

  <!-- Yes branch -->
  <line x1="298" y1="255" x2="298" y2="288" class="line" marker-end="url(#arrow)"/>
  <text x="312" y="275" class="xs">yes</text>
  <rect x="210" y="289" width="170" height="44" class="box"/>
  <text x="295" y="307" text-anchor="middle" class="xs">OrderDao.insert()</text>
  <text x="295" y="321" text-anchor="middle" class="xs">status=OPEN, version=0</text>

  <line x1="295" y1="333" x2="295" y2="365" class="line" marker-end="url(#arrow)"/>
  <rect x="210" y="366" width="170" height="42" class="box"/>
  <text x="295" y="384" text-anchor="middle" class="xs">Log notification &amp;</text>
  <text x="295" y="398" text-anchor="middle" class="xs">audit_log ORDER_PLACE</text>

  <line x1="295" y1="408" x2="295" y2="442" class="line" marker-end="url(#arrow)"/>
  <rect x="210" y="443" width="170" height="42" class="green"/>
  <text x="295" y="461" text-anchor="middle" class="xs">302 Redirect (PRG)</text>
  <text x="295" y="475" text-anchor="middle" class="xs">with flash order #ID</text>

  <line x1="295" y1="485" x2="295" y2="520" class="line" marker-end="url(#arrow)"/>
  <circle cx="295" cy="530" r="8" fill="none" stroke="#222" stroke-width="1.4"/>
  <circle cx="295" cy="530" r="4.5" fill="#222"/>

  <!-- Right Diagram: Tick Matching & Execution -->
  <text x="615" y="20" text-anchor="middle" class="title">(b) Tick Matching &amp; Settlement</text>
  <line x1="425" y1="30" x2="800" y2="30" stroke="#333" stroke-width="1.2"/>
  <line x1="590" y1="30" x2="590" y2="590" stroke="#333" stroke-width="1"/>
  <line x1="425" y1="30" x2="425" y2="590" stroke="#333" stroke-width="1"/>
  <line x1="800" y1="30" x2="800" y2="590" stroke="#333" stroke-width="1"/>
  <text x="507" y="46" text-anchor="middle" class="sm" font-weight="700">MarketEngine</text>
  <text x="695" y="46" text-anchor="middle" class="sm" font-weight="700">MatchingService (@Tx)</text>
  <line x1="425" y1="53" x2="800" y2="53" stroke="#333" stroke-width="1"/>

  <circle cx="507" cy="70" r="7" fill="#222"/>
  <line x1="507" y1="77" x2="507" y2="95" class="line" marker-end="url(#arrow)"/>
  <rect x="440" y="96" width="134" height="44" class="green"/>
  <text x="507" y="114" text-anchor="middle" class="xs">Emit 1.5s tick</text>
  <text x="507" y="128" text-anchor="middle" class="xs">(Yahoo / GBM sim)</text>

  <path d="M 507 140 L 507 166 L 610 166" class="line" marker-end="url(#arrow)"/>
  <rect x="611" y="146" width="174" height="40" class="box"/>
  <text x="698" y="163" text-anchor="middle" class="xs">Load OPEN orders &amp;</text>
  <text x="698" y="176" text-anchor="middle" class="xs">check price / trail rule</text>

  <line x1="698" y1="186" x2="698" y2="210" class="line" marker-end="url(#arrow)"/>
  <polygon points="698,211 762,234 698,257 634,234" fill="#fff" stroke="#333" stroke-width="1.2"/>
  <text x="698" y="237" text-anchor="middle" class="xs">Trigger met?</text>

  <line x1="698" y1="257" x2="698" y2="282" class="line" marker-end="url(#arrow)"/>
  <text x="712" y="272" class="xs">yes</text>
  <rect x="608" y="283" width="180" height="44" class="cream"/>
  <text x="698" y="300" text-anchor="middle" class="xs">Compute slippage + comm</text>
  <text x="698" y="314" text-anchor="middle" class="xs">Re-check cash / holdings</text>

  <line x1="698" y1="327" x2="698" y2="352" class="line" marker-end="url(#arrow)"/>
  <rect x="608" y="353" width="180" height="46" class="box"/>
  <text x="698" y="370" text-anchor="middle" class="xs">UPDATE orders SET status=FILLED</text>
  <text x="698" y="384" text-anchor="middle" class="xs">WHERE id=? AND version=?</text>

  <line x1="698" y1="399" x2="698" y2="424" class="line" marker-end="url(#arrow)"/>
  <polygon points="698,425 758,447 698,469 638,447" fill="#fff" stroke="#333" stroke-width="1.2"/>
  <text x="698" y="450" text-anchor="middle" class="xs">rows == 1?</text>

  <line x1="698" y1="469" x2="698" y2="495" class="line" marker-end="url(#arrow)"/>
  <text x="712" y="485" class="xs">yes</text>
  <rect x="605" y="496" width="186" height="50" class="green"/>
  <text x="698" y="513" text-anchor="middle" class="xs">INSERT trade · UPSERT position</text>
  <text x="698" y="527" text-anchor="middle" class="xs">Update cash · Equity snapshot</text>
  <text x="698" y="540" text-anchor="middle" class="xs">Notify trader &amp; COMMIT</text>

  <line x1="698" y1="546" x2="698" y2="567" class="line" marker-end="url(#arrow)"/>
  <circle cx="698" cy="576" r="7" fill="none" stroke="#222" stroke-width="1.4"/>
  <circle cx="698" cy="576" r="4" fill="#222"/>

  <!-- Conflict / no-trigger abort -->
  <path d="M 638 447 L 507 447 L 507 520" class="dash" marker-end="url(#arrow)"/>
  <text x="565" y="441" text-anchor="middle" class="xs">no (lock conflict)</text>
  <rect x="445" y="521" width="124" height="32" fill="#f5f5f5" stroke="#666" stroke-width="1" rx="4"/>
  <text x="507" y="541" text-anchor="middle" class="xs">Skip duplicate fill</text>
""")

# ------------------------------------------------------------------
# Figure 6.8: Sequence Diagram for Placing and Matching an Order
# ------------------------------------------------------------------
FIG_6_8 = wrap_svg(840, 560, """
  <!-- Lifelines -->
  <rect x="18" y="16" width="84" height="30" class="cream"/><text x="60" y="35" text-anchor="middle" class="xs" font-weight="700">Browser</text>
  <rect x="122" y="16" width="96" height="30" class="cream"/><text x="170" y="35" text-anchor="middle" class="xs" font-weight="700">AuthFilter</text>
  <rect x="238" y="16" width="116" height="30" class="box"/><text x="296" y="35" text-anchor="middle" class="xs" font-weight="700">TradeController</text>
  <rect x="376" y="16" width="100" height="30" class="box"/><text x="426" y="35" text-anchor="middle" class="xs" font-weight="700">OrderDao</text>
  <rect x="498" y="16" width="118" height="30" class="green"/><text x="557" y="35" text-anchor="middle" class="xs" font-weight="700">MatchingService</text>
  <rect x="638" y="16" width="96" height="30" class="box"/><text x="686" y="35" text-anchor="middle" class="xs" font-weight="700">Position/User</text>
  <rect x="752" y="16" width="74" height="30" class="cream"/><text x="789" y="35" text-anchor="middle" class="xs" font-weight="700">H2 DB</text>

  <line x1="60" y1="46" x2="60" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="170" y1="46" x2="170" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="296" y1="46" x2="296" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="426" y1="46" x2="426" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="557" y1="46" x2="557" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="686" y1="46" x2="686" y2="538" stroke="#888" stroke-dasharray="4 3"/>
  <line x1="789" y1="46" x2="789" y2="538" stroke="#888" stroke-dasharray="4 3"/>

  <!-- Messages -->
  <line x1="60" y1="78" x2="170" y2="78" class="line" marker-end="url(#arrow)"/>
  <text x="115" y="72" text-anchor="middle" class="xs">1 POST /orders (csrf)</text>

  <line x1="170" y1="106" x2="296" y2="106" class="line" marker-end="url(#arrow)"/>
  <text x="233" y="100" text-anchor="middle" class="xs">2 session + CSRF valid</text>

  <line x1="296" y1="136" x2="686" y2="136" class="line" marker-end="url(#arrow)"/>
  <text x="490" y="130" text-anchor="middle" class="xs">3 userDao.findById(uid) / positionDao.findByUser(uid)</text>

  <line x1="296" y1="168" x2="426" y2="168" class="line" marker-end="url(#arrow)"/>
  <text x="361" y="162" text-anchor="middle" class="xs">4 insert(Order OPEN)</text>

  <line x1="426" y1="194" x2="789" y2="194" class="line" marker-end="url(#arrow)"/>
  <text x="607" y="188" text-anchor="middle" class="xs">5 INSERT INTO orders (..., status='OPEN', version=0)</text>

  <line x1="426" y1="220" x2="296" y2="220" class="dash" marker-end="url(#arrow)"/>
  <text x="361" y="214" text-anchor="middle" class="xs">6 generated orderId</text>

  <line x1="296" y1="248" x2="60" y2="248" class="dash" marker-end="url(#arrow)"/>
  <text x="178" y="242" text-anchor="middle" class="xs">7 HTTP 302 redirect /trade (flash success)</text>

  <!-- Transaction frame -->
  <rect x="396" y="274" width="424" height="236" fill="rgba(238,244,250,0.35)" stroke="#2c4a70" stroke-width="1.2" rx="4"/>
  <rect x="396" y="274" width="215" height="20" fill="#d9dee8" stroke="#2c4a70" stroke-width="1"/>
  <text x="404" y="288" class="xs" font-weight="700">onTick() — @Transactional Fill</text>

  <line x1="557" y1="316" x2="426" y2="316" class="line" marker-end="url(#arrow)"/>
  <text x="492" y="310" text-anchor="middle" class="xs">8 findOpenAll()</text>

  <line x1="557" y1="350" x2="426" y2="350" class="line" marker-end="url(#arrow)"/>
  <text x="492" y="344" text-anchor="middle" class="xs">9 updateStateOptimistic(id, ver)</text>

  <line x1="426" y1="378" x2="789" y2="378" class="line" marker-end="url(#arrow)"/>
  <text x="608" y="372" text-anchor="middle" class="xs">10 UPDATE orders SET status='FILLED', version=version+1 WHERE version=?</text>

  <line x1="557" y1="412" x2="789" y2="412" class="line" marker-end="url(#arrow)"/>
  <text x="673" y="406" text-anchor="middle" class="xs">11 INSERT INTO trades (fillPx, comm)</text>

  <line x1="557" y1="444" x2="686" y2="444" class="line" marker-end="url(#arrow)"/>
  <text x="622" y="438" text-anchor="middle" class="xs">12 upsert avg-cost &amp; cash</text>

  <line x1="686" y1="474" x2="789" y2="474" class="line" marker-end="url(#arrow)"/>
  <text x="738" y="468" text-anchor="middle" class="xs">13 MERGE / UPDATE</text>

  <line x1="557" y1="500" x2="789" y2="500" class="line" marker-end="url(#arrow)"/>
  <text x="673" y="494" text-anchor="middle" class="xs">14 INSERT notification + equity + COMMIT</text>
""")

# ------------------------------------------------------------------
# Figure 6.9: Hybrid MVC & SSE Request Flow
# ------------------------------------------------------------------
FIG_6_9 = wrap_svg(780, 320, """
  <!-- Browser -->
  <rect x="530" y="14" width="130" height="36" class="cream"/>
  <text x="595" y="36" text-anchor="middle" class="sm" font-weight="700">Web Browser</text>

  <!-- Controller -->
  <rect x="245" y="64" width="230" height="64" class="green"/>
  <text x="360" y="82" text-anchor="middle" class="sm" font-weight="700">CONTROLLER</text>
  <text x="360" y="97" text-anchor="middle" class="xs">MarketController (@GetMapping("/stock/{sym}"))</text>
  <text x="360" y="111" text-anchor="middle" class="xs">Validates symbol, loads quote + candles + TA</text>

  <!-- Model -->
  <rect x="45" y="176" width="285" height="62" class="box"/>
  <text x="187" y="194" text-anchor="middle" class="sm" font-weight="700">MODEL (Services + DAOs)</text>
  <text x="187" y="210" text-anchor="middle" class="xs">CandleDao.findDaily() · MarketEngine.quoteOf()</text>
  <text x="187" y="224" text-anchor="middle" class="xs">TechnicalAnalysisService.analyze() (9 indicators)</text>

  <!-- View -->
  <rect x="425" y="176" width="290" height="62" class="cream"/>
  <text x="570" y="194" text-anchor="middle" class="sm" font-weight="700">VIEW (JSP + JSTL + Lightweight Charts)</text>
  <text x="570" y="210" text-anchor="middle" class="xs">/WEB-INF/jsp/stock.jsp + navbar.tag</text>
  <text x="570" y="224" text-anchor="middle" class="xs">Renders candlestick JSON + TA table + SSE hook</text>

  <!-- Database -->
  <rect x="115" y="268" width="145" height="38" class="cream"/>
  <text x="187" y="291" text-anchor="middle" class="sm" font-weight="700">H2 Database (HikariCP)</text>

  <!-- Arrows -->
  <path d="M 530 34 L 475 74" class="line" marker-end="url(#arrow)"/>
  <text x="462" y="42" text-anchor="middle" class="xs">1 GET /stock/TCS</text>

  <path d="M 245 104 L 165 176" class="line" marker-end="url(#arrow)"/>
  <text x="135" y="142" text-anchor="middle" class="xs">2 findDaily() + analyze()</text>

  <path d="M 225 176 L 295 128" class="dash" marker-end="url(#arrow)"/>
  <text x="305" y="158" text-anchor="middle" class="xs">5 AnalysisResult + JSON</text>

  <path d="M 165 238 L 165 268" class="line" marker-end="url(#arrow)"/>
  <text x="118" y="257" text-anchor="middle" class="xs">3 SQL (JDBC)</text>
  <path d="M 210 268 L 210 238" class="dash" marker-end="url(#arrow)"/>
  <text x="255" y="257" text-anchor="middle" class="xs">4 ResultSet</text>

  <path d="M 430 128 L 530 176" class="line" marker-end="url(#arrow)"/>
  <text x="540" y="148" text-anchor="middle" class="xs">6 model.addAttribute(), forward</text>

  <path d="M 620 176 L 620 50" class="dash" marker-end="url(#arrow)"/>
  <text x="694" y="114" text-anchor="middle" class="xs">7 HTML + live SSE stream</text>
""")

DIAGRAMS = [
    ("fig6_1_architecture.png", 820, 620, FIG_6_1),
    ("fig6_2_usecase.png",      780, 620, FIG_6_2),
    ("fig6_3_dfd_level0.png",   760, 470, FIG_6_3),
    ("fig6_4_dfd_level1a.png",  800, 560, FIG_6_4),
    ("fig6_5_dfd_level1b.png",  780, 390, FIG_6_5),
    ("fig6_6_erd.png",          840, 680, FIG_6_6),
    ("fig6_7_activity.png",     820, 620, FIG_6_7),
    ("fig6_8_sequence.png",     840, 560, FIG_6_8),
    ("fig6_9_mvc.png",          780, 320, FIG_6_9),
]

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for fname, w, h, html in DIAGRAMS:
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2.5)
            page = ctx.new_page()
            page.set_content(html, wait_until="load")
            out_path = os.path.join(OUT, fname)
            page.screenshot(path=out_path, full_page=False)
            ctx.close()
            print(f"Rendered {out_path} ({w}x{h} @2.5x)")
        browser.close()
    print("ALL_DIAGRAMS_DONE")

if __name__ == "__main__":
    main()
