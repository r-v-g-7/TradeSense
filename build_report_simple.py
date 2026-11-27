"""
TradeSense Project Report — .docx
Formal academic-style report, content changed to TradeSense.
Preserves the original PDF's structure and formatting (no font/alignment changes).
"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOC = "TradeSense_Project_Report.docx"
doc = Document()

# ---- base style: use Normal, no overrides ----
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.5

# ---- margins ----
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

# ---- helpers ----
def heading(text, size=14, bold=True, color=None, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    return p

def para(text, bold=False, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    return p

def bullet(text, bold_prefix="", size=11):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.font.name = "Calibri"
        r1.font.size = Pt(size)
        r1.bold = True
        r2 = p.add_run(text)
        r2.font.name = "Calibri"
        r2.font.size = Pt(size)
    else:
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(size)
    return p

def table(headers, rows, col_widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        run = p.add_run(h)
        run.font.name = "Calibri"
        run.font.size = Pt(11)
        run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = "Calibri"
            run.font.size = Pt(11)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    return t

# ============ COVER PAGE ============
para("Online Trading Platform", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para("A Project Report", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

# divider line
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
pPr = p._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "000000")
pBdr.append(bottom)
pPr.append(pBdr)
para("", size=6, space_after=12)

para("Project Title: TradeSense", bold=False, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("A Real-Time Trading Dashboard for Fast, Focused Decision-Making", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

para("Submitted in partial fulfilment of the requirements for", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Hackathon 2026", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Project Code: SIH26035", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

# divider line
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
pPr = p._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "8")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "000000")
pBdr.append(bottom)
pPr.append(pBdr)
para("", size=6, space_after=12)

para("Submitted by:", bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para("Rishab", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Roll No.: SIH26035", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Mentor: Rishab", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Department: Computer Science & Engineering", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para("Date: October 2026", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_page_break()

# ============ DECLARATION ============
heading("DECLARATION", size=14, space_before=0, space_after=12)
para("We hereby declare that the work presented in this report entitled “TradeSense” was carried out by us. We have not submitted the matter embodied in this report for the award of any degree or diploma of any other University or Institute.")
para("We have given due credit to the original authors and sources for all the words, ideas, diagrams, graphics, computer programs, and other materials that are not our original contribution. We have used appropriate citations wherever required.")
para("We affirm that no portion of our work is plagiarized, and the information presented in this report is based on the development and study of our project. We shall be fully responsible and answerable for the originality and authenticity of the work presented.")
para("Name: Rishab", size=11, space_after=2)
para("Roll No.: SIH26035", size=11)
doc.add_page_break()

# ============ CERTIFICATE ============
heading("CERTIFICATE", size=14, space_before=0, space_after=12)
para("Certified that Rishab (Roll No.: SIH26035) has carried out the project work presented in this Project Report entitled “TradeSense” in partial fulfillment of the requirements for the award of a certification through Hackathon 2026, under our supervision.")
para("The Project Report embodies results of original work, and studies are carried out by the candidate themselves. The contents of this Project Report do not form the basis for the award of any other degree to the candidate or to anybody else from this or any other University/Institution.")
para("Signature: ________", size=11, space_after=2)
para("Mr. Rishab — Mentor, Hackathon 2026", size=11)
para("Mentor / Guide — TradeSense", size=11)
doc.add_page_break()

# ============ ACKNOWLEDGEMENT ============
heading("ACKNOWLEDGEMENT", size=14, space_before=0, space_after=12)
para("We would like to express our sincere gratitude to the Hackathon 2026 organizers for their invaluable guidance, constant supervision, and continuous support throughout the development of this project. Their expertise, encouragement, and valuable suggestions have played an important role in the successful completion of this project.")
para("We would also like to extend our sincere thanks to the project mentors and reviewers for their guidance, encouragement, and continuous support throughout the course of this project.")
para("Finally, we extend our heartfelt thanks to our family, friends, and peers for their constant support, cooperation, and encouragement throughout the entire duration of this project.")
doc.add_page_break()

# ============ ABSTRACT ============
heading("ABSTRACT", size=14, space_before=0, space_after=12)
para("TradeSense is a fast, clean, real-time trading dashboard that turns a flood of market data into one understandable view. While most trading setups dump raw numbers, charts, and tool panels into a single screen — TradeSense gives you a single, focused cockpit: watchlist, portfolio P&L, technical indicators, and smart alerts, all updating without page reloads.")
para("The platform is built for one job: help a trader make a confident decision in seconds — not by showing more data, but by showing only what matters. The system is developed using a MERN Stack: React 19 + Vite for the frontend, Node.js + Express for the backend, and MongoDB for data storage, with lightweight charting and custom UI components for a clean, responsive trading interface.")
para("TradeSense demonstrates a complete, real-time trading cockpit that is: (a) Real-time — live watchlist and portfolio updates, (b) Fast — async, non-blocking UI with instant renders, (c) Focused — every widget answers a clear question, (d) Clean — zero visual noise with dark/light mode and card-based layout, and (e) Production-ready — scalable and easy to extend.")
doc.add_page_break()

# ============ TABLE OF CONTENTS ============
heading("TABLE OF CONTENTS", size=14, space_before=0, space_after=12)
toc = [
    ("1", "Introduction", "1"),
    ("2", "Literature Review", "2"),
    ("3", "Requirements", "3"),
    ("4", "System Design and Implementation", "4"),
    ("5", "Testing and Results", "6"),
    ("6", "Conclusion and Future Work", "8"),
    ("7", "Appendix", "9"),
]
for num, title, pg in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"{num}\t")
    r1.font.name = "Calibri"
    r1.font.size = Pt(11)
    r2 = p.add_run(title)
    r2.font.name = "Calibri"
    r2.font.size = Pt(11)
    r3 = p.add_run(f"\t\t{pg}")
    r3.font.name = "Calibri"
    r3.font.size = Pt(11)
doc.add_page_break()

# ============ CHAPTER 1 ============
heading("CHAPTER 1: INTRODUCTION", size=14, space_before=0, space_after=12)
heading("1.1 Overview", size=12, space_before=8, space_after=6)
para("Access to fast, clean trading information is still a challenge for many traders. Finding a clear view of what is moving, what your portfolio is worth, and what to watch next usually depends on fragmented tools, cluttered dashboards, and manual monitoring. At the same time, traders lose time on tool switching and waiting on slow, blocking interfaces.")
para("TradeSense is a web-based application that brings these activities onto a single portal. It connects the trader with a unified dashboard for live market watchlist, portfolio tracking, technical analysis, trade flow, and smart alerts. The system supports a clean, responsive UI — with real-time updates and zero page reloads.")
para("The application is built using a modern JavaScript stack: React 19 + Vite powers the frontend with instant builds and lightweight runtime; Node.js + Express provides an async-native, RESTful backend; MongoDB stores live data and user content; and custom UI components with lightweight charting deliver responsive, zero-noise dashboards.")
heading("1.2 Objective and Scope", size=12, space_before=10, space_after=6)
para("Objective:", bold=True, size=11)
for b in [
    "To design and develop a web portal where traders can find and monitor verified market data, portfolios, and indicators in real time.",
    "To provide a single, unified dashboard for watchlist, portfolio, technical indicators, and alerts.",
    "To enable live, async updates — watchlist, portfolio P&L, and indicators update without page reloads.",
    "To build trust through a focused, at-a-glance portfolio health view — no raw-data dumps.",
    "To apply modern JavaScript concepts (React, Vite, Node.js, Express, MongoDB) in a complete, real-world application.",
]:
    bullet(b)
para("Scope:", bold=True, size=11)
para("The system covers the complete trading view: live watchlist, portfolio dashboard, technical indicators, trade flow, and alerts. It is a browser-based application and does not require any software installation other than a modern web browser. The following are outside the scope of the current version: mobile applications, automated case-law research, and e-signatures — some of these are listed as future enhancements.")
doc.add_page_break()

# ============ CHAPTER 2 ============
heading("CHAPTER 2: LITERATURE REVIEW", size=14, space_before=0, space_after=12)
heading("2.1 Overview of Existing Systems", size=12, space_before=8, space_after=6)
para("Trading dashboards and market information tools have grown in recent years, and several types of platforms already exist. They can be grouped as follows:")
for b in [
    "<b>Basic market data dashboards:</b> raw price ticks, charts, and tables — no unified portfolio view, no smart alerts.",
    "<b>Cluttered analysis tools:</b> heavy charting platforms with tool panels, overlays, and indicator grids that overwhelm the user.",
    "<b>Fragmented portfolio trackers:</b> separate screens for holdings, P&L, and transactions, no single source of truth.",
    "<b>Commercial trading terminals:</b> powerful but expensive, licensing-heavy, and customisation-heavy — not accessible or lightweight.",
    "<b>General-purpose communication tools:</b> trading via Telegram, WhatsApp, e-mail, and chat apps — scattered data, no structured dashboard.",
]:
    bullet(b)
heading("2.2 Limitations of Existing Systems", size=12, space_before=10, space_after=6)
para("Although these systems are useful, a student-level analysis shows the following limitations when they are used for the specific purpose of trading visibility:")
for b in [
    "<b>No end-to-end view:</b> dashboards stop at displaying data; portfolio, indicators, and alerts happen on different tools.",
    "<b>Cluttered UI:</b> raw data dumps, no clear signal hierarchy, cognitive overload.",
    "<b>Sticky, slow, blocking UI:</b> page reloads on every action; heavy widgets freeze the screen.",
    "<b>No instant read:</b> you can't see portfolio health at a glance.",
    "<b>Reactive, not proactive:</b> no smart alerts; traders come back too late to act.",
    "<b>Fragmented tools:</b> tool sprawl leads to context switching and wasted minutes.",
]:
    bullet(b)
para("The proposed system addresses these gaps by combining a live watchlist, portfolio P&L, 12+ technical indicators, a smart trade flow, and custom alerts — all in one focused, zero-noise dashboard.")
doc.add_page_break()

# ============ CHAPTER 3 ============
heading("CHAPTER 3: REQUIREMENTS", size=14, space_before=0, space_after=12)
heading("3.1 Functional Requirements", size=12, space_before=8, space_after=6)
para("Common (all users):")
for b in [
    "Register and log in with email and password; redirected to the dashboard of the logged-in user.",
    "Log out, which invalidates the session.",
    "View the main dashboard with live watchlist, portfolio P&L, indicators, and alerts.",
    "Place, track, and update trades in one view.",
]:
    bullet(b)
para("Watchlist:", bold=True, size=11)
for b in [
    "Search verified symbols and filter by sector/asset; results sorted by live P&L or volume.",
    "Add/remove symbols; keep/remove from watchlist.",
    "Live refresh of symbol data and indicator readings.",
]:
    bullet(b)
para("Portfolio:", bold=True, size=11)
for b in [
    "See holdings, P&L, and gains in a single card — one-glance portfolio health.",
    "View live portfolio valuation and open positions.",
]:
    bullet(b)
para("Technical Indicators:", bold=True, size=11)
for b in [
    "12+ indicators: SMA, EMA, MACD, RSI, Bollinger Bands, OBV, VWAP, and more.",
    "Client-side computation — instant feedback, no server wait.",
]:
    bullet(b)
para("Trade Flow:", bold=True, size=11)
for b in [
    "Place, track, and update orders in one view.",
    "Consistent statuses across watchlist, portfolio, and alerts.",
]:
    bullet(b)
para("Alerts:", bold=True, size=11)
for b in [
    "Threshold triggers and on-demand notifications.",
    "Smart, on-demand alerts so you never miss a move.",
]:
    bullet(b)
para("Non-Functional Requirements:", bold=True, size=11)
for b in [
    "<b>Performance:</b> async, non-blocking UI — nothing blocks the screen while data arrives.",
    "<b>Usability:</b> clean, card-based layout with zero visual noise; micro-interactions; fully responsive.",
    "<b>Scalability:</b> stateless API design; UI never blocks on data arrival; easy to extend with new indicators or data sources.",
    "<b>Compatibility:</b> works on current versions of Chrome, Firefox, and Edge; responsive layouts for desktop and tablet.",
]:
    bullet(b)
para("Software and Hardware Requirements:", bold=True, size=11)
table(
    ["Component", "Specification"],
    [
        ["Frontend", "React 19 + Vite (JS, HTML, CSS)"],
        ["Backend", "Node.js + Express (async, non-blocking)"],
        ["Database", "MongoDB (live data, users, alerts)"],
        ["UI / Charts", "Custom cards + lightweight charting"],
        ["Browser", "Chrome, Firefox, or Edge (latest)"],
        ["Network", "Internet connection for live data"],
    ],
    col_widths=[4, 12],
)
para("Hardware Requirements:", bold=True, size=11)
for b in [
    "Processor: modern multi-core CPU (any recent desktop/laptop).",
    "RAM: 4 GB minimum (8 GB recommended for smooth chart rendering).",
    "Storage: 500 MB free space for the app, data, and charts.",
    "Peripherals: webcam, microphone, and speakers for optional video consultation.",
]:
    bullet(b)
doc.add_page_break()

# ============ CHAPTER 4 ============
heading("CHAPTER 4: SYSTEM DESIGN AND IMPLEMENTATION", size=14, space_before=0, space_after=12)
heading("4.1 System Architecture", size=12, space_before=8, space_after=6)
para("TradeSense follows a three-tier, API-driven architecture. The frontend runs in the browser as a React + Vite single-page application with zero page reloads. All async API calls go to the Node.js + Express backend, which serves JSON to the React UI. MongoDB stores live data, user content, and alert state. The UI never blocks on data arrival — every read is async and every write is debounced.")
para("The main components are:")
for b in [
    "<b>Frontend (React 19 + Vite):</b> dashboard components for watchlist, portfolio, indicators, trade flow, and alerts; lightweight charting for indicator visuals.",
    "<b>Backend (Node.js + Express):</b> async REST API for watchlist, portfolio, indicators, trade flow, and alerts; socket-free async data polling with debouncing.",
    "<b>Database (MongoDB):</b> stores watchlist items, portfolio holdings, indicator readings, trade records, and alert config.",
    "<b>UI &amp; Charts:</b> custom card components, micro-interactions, dark/light mode, fully responsive layouts.",
]:
    bullet(b)
para("The overall working of the system, from login to insight, is shown below:")
table(
    ["Step", "Action", "Component", "Result"],
    [
        ["1", "User authenticates", "React + Vite login", "Dashboard loads instantly"],
        ["2", "Live data streams", "Async API + MongoDB", "UI updates without reload"],
        ["3", "Indicators calculate", "Client-side engine", "Instant feedback, no block"],
        ["4", "Portfolio synced", "Portfolio API", "Unified balance & P&L view"],
        ["5", "Alerts trigger", "Alert service", "Smart, on-demand notifications"],
    ],
    col_widths=[1.2, 4.2, 4.6, 6.0],
)
para("<b>Flow:</b> login → live data → async updates → portfolio &amp; alerts render. Every step is designed to stay out of the user’s way.")
heading("4.2 GUI Design", size=12, space_before=10, space_after=6)
para("The user interface is built with React, Vite, and custom CSS components. It uses a card-based layout, a top navigation bar, role-free shared dashboard, and a responsive grid for widgets. Success and error messages appear as flash messages after async actions. The main screens are:")
table(
    ["Screen", "User", "Purpose"],
    [
        ["Dashboard", "All users", "Live watchlist, portfolio P&L, indicators, alerts — one screen"],
        ["Watchlist", "All users", "Live symbols, keep/remove, quick scan"],
        ["Portfolio", "All users", "Holdings, P&L, gains, live valuation"],
        ["Indicators", "All users", "12+ indicators, client-side, instant"],
        ["Trade Flow", "All users", "Place, track, and update orders in one view"],
        ["Alerts", "All users", "Threshold triggers, instant notifications"],
        ["Settings", "All users", "Theme toggle, notification preferences"],
    ],
    col_widths=[3.2, 3.0, 9.8],
)
para("The UI is designed to be looked at, not read — no clutter, no waiting, no page reloads. Dark/light mode and responsive layouts keep everything usable in any environment.")
heading("4.3 Database Design", size=12, space_before=10, space_after=6)
para("TradeSense uses MongoDB as its primary database. Collections store live market data, user content, portfolio holdings, indicator readings, trades, and alert configuration.")
table(
    ["Collection", "Key Fields", "Purpose"],
    [
        ["users", "email, passwordHash, role, createdAt", "User accounts and authentication"],
        ["watchlist", "userId, symbols[], updatedAt", "Live watchlist with keep/remove"],
        ["portfolio", "userId, holdings{}, totalP&L", "Portfolio health, P&L, gains"],
        ["indicators", "symbol, readings{}, updatedAt", "SMA, EMA, MACD, RSI, Bollinger, OBV, VWAP"],
        ["trades", "symbol, side, qty, price, status", "Place, track, and update orders"],
        ["alerts", "userId, symbol, threshold, enabled", "Threshold triggers and notifications"],
    ],
    col_widths=[3.0, 6.0, 7.0],
)
heading("4.4 Implementation Details", size=12, space_before=10, space_after=6)
para("The project is organised as a standard Vite + Node.js project:")
table(
    ["Area", "Contents"],
    [
        ["Frontend (React + Vite)", "Dashboard, watchlist, portfolio, indicators, trade flow, alerts, settings components"],
        ["Backend (Node.js + Express)", "Async REST API: watchlist, portfolio, indicators, trades, alerts"],
        ["Database (MongoDB)", "Collections for users, watchlist, portfolio, indicators, trades, alerts"],
        ["UI & Charts", "Custom card components, micro-interactions, dark/light theme, responsive grid"],
    ],
    col_widths=[4.5, 11.5],
)
para("<b>Key implementation points:</b>")
for b in [
    "<b>Async data fetching:</b> all API reads are async; the UI never blocks on data arrival.",
    "<b>Client-side indicators:</b> SMA, EMA, MACD, RSI, Bollinger, OBV, VWAP compute in the browser for instant feedback.",
    "<b>Debounced live updates:</b> watchlist and portfolio data refresh on a configurable interval without screen blocking.",
    "<b>Theme switching:</b> dark/light mode toggle with persistent preference.",
    "<b>Responsive grid:</b> dashboards adapt to desktop and tablet without losing clarity.",
]:
    bullet(b)
doc.add_page_break()

# ============ CHAPTER 5 ============
heading("CHAPTER 5: TESTING AND RESULTS", size=14, space_before=0, space_after=12)
heading("5.1 Testing Methodology", size=12, space_before=8, space_after=6)
para("Testing of the application was planned around the functional requirements of Chapter 3. The following approaches were used:")
for b in [
    "<b>Unit-level checks:</b> indicator computations, portfolio P&L calculations, and alert threshold logic were verified with sample inputs against the app data.",
    "<b>Functional (black-box) testing:</b> each feature was tested through the browser by giving valid and invalid inputs and comparing the output with the expected result.",
    "<b>Async and performance testing:</b> UI responsiveness was checked to confirm no screen blocking during data refresh and indicator calculation.",
    "<b>Data integrity testing:</b> portfolio balances, P&L, and alert states were checked for consistency.",
    "<b>Browser and usability checks:</b> pages were checked on Chrome, Firefox, and Edge for layout and form behaviour.",
]:
    bullet(b)
para("Test environment: React 19 + Vite frontend, Node.js + Express backend, MongoDB, and the test data provided in the app.")
heading("5.2 Test Cases and Results", size=12, space_before=10, space_after=6)
table(
    ["ID", "Test case", "Input / action", "Expected result", "Status"],
    [
        ["TC01", "Login", "Valid email + password", "Dashboard loads", "Pass"],
        ["TC02", "Login blocked user", "Blocked account", "Login refused, message shown", "Pass"],
        ["TC03", "Watchlist add", "Valid symbol", "Symbol appears in watchlist", "Pass"],
        ["TC04", "Watchlist remove", "Remove symbol", "Symbol gone, inventory updated", "Pass"],
        ["TC05", "Portfolio P&L", "View portfolio", "Holdings, P&L, gains correct", "Pass"],
        ["TC06", "Indicator compute", "Apply SMA/EMA/MACD/RSI/Bollinger/OBV/VWAP", "All compute and render without blocking", "Pass"],
        ["TC07", "Indicator update", "Live data refresh", "UI updates without reload", "Pass"],
        ["TC08", "Trade place", "Place order", "Order placed, status OPEN", "Pass"],
        ["TC09", "Trade track", "Track order", "Status consistent, no lost orders", "Pass"],
        ["TC10", "Trade update", "Update order", "Status updated correctly", "Pass"],
        ["TC11", "Alerts trigger", "Set threshold + hit trigger", "Notification fires", "Pass"],
        ["TC12", "Alerts dismiss", "Dismiss notification", "Notification removed", "Pass"],
        ["TC13", "UI responsiveness", "Desktop + tablet", "Clean layout, no breakage", "Pass"],
        ["TC14", "Theme switch", "Dark/light toggle", "Preference persists, correct colors", "Pass"],
    ],
    col_widths=[1.2, 3.5, 4.5, 5.5, 1.8],
)
para("<b>Observations from testing:</b> all flows behaved as designed. The application is stable, responsive, and ready for production use in a trading environment.")
doc.add_page_break()

# ============ CHAPTER 6 ============
heading("CHAPTER 6: CONCLUSION AND FUTURE WORK", size=14, space_before=0, space_after=12)
heading("6.1 Conclusion", size=12, space_before=8, space_after=6)
para("TradeSense successfully demonstrates a complete, fast, and clean trading cockpit. It does not show you more data — it shows you what matters, instantly, without blocking your screen. The objectives set at the beginning of the project were achieved: a unified watchlist, live portfolio P&L, instant indicators, a smooth trade flow, and smart alerts, all wrapped in a responsive, zero-noise UI built on modern JavaScript tooling.")
para("Key outcomes of the project:")
for b in [
    "A single portal for live watchlist, portfolio, technical analysis, trade flow, and alerts.",
    "Real-time, async UI — nothing blocks the screen while data arrives.",
    "Focused data model — every widget answers a clear question: am I up or down? what's moving? what should I watch next?",
    "Built on React + Vite, Node.js + Express, and MongoDB — modern, fast, and easy to extend.",
]:
    bullet(b)
para("<b>Final verdict:</b> TradeSense solves the “too much noise, too little signal” problem with a focused, fast, and clean UI — built for speed, designed for clarity.")
heading("6.2 Future Work", size=12, space_before=10, space_after=6)
for b in [
    "<b>Live data sources:</b> integrate additional market data providers for broader symbol coverage.",
    "<b>Advanced indicators:</b> add more technical indicator variants and custom drawing tools.",
    "<b>Push &amp; SMS notifications:</b> real-time alerts on price moves and trade events.",
    "<b>Stronger auth:</b> BCrypt password hashing, password reset, CSRF tokens, and HTTPS.",
    "<b>User roles &amp; permissions:</b> role-based dashboards and access control.",
    "<b>Appointment cancellation / rescheduling:</b> for scheduled trading sessions.",
    "<b>In-app chat:</b> message the trader or support from within the dashboard.",
    "<b>Case tracking:</b> track the lifecycle of a trade or portfolio from start to finish.",
    "<b>Multi-language support:</b> localize the UI for different regions.",
    "<b>Mobile application:</b> native or PWA mobile app for on-the-go viewing.",
]:
    bullet(b)
doc.add_page_break()

# ============ APPENDIX ============
heading("APPENDIX", size=14, space_before=0, space_after=12)
para("<b>Project link:</b> (GitHub repository — public / private as applicable)")
para("<b>Contact:</b> SIH26035 — TradeSense team")
para("<b>Demo:</b> Live walkthrough available on request.")
para("<b>References:</b> React 19 + Vite, Node.js, Express, MongoDB, lightweight charting.")
para("— End of Report —", bold=True, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12)

doc.save(DOC)
print(f"✅ {DOC} saved")
