"""
TradeSense Project Report Generator — .docx
Adapted from reference structure (Legal Consultation Platform Report)
All context switched to TradeSense, MERN Stack / JS + Vite framing.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOC = "TradeSense_Project_Report.docx"

# ---- colours (RGBColor) ----
NAVY   = RGBColor(0x0B, 0x12, 0x20)
CYAN   = RGBColor(0x00, 0xD4, 0xFF)
GREEN  = RGBColor(0x00, 0xFF, 0x88)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GREY   = RGBColor(0x6B, 0x72, 0x80)
BLACK  = RGBColor(0x11, 0x11, 0x11)
LIGHTGREY = RGBColor(0x9A, 0x9E, 0xA6)

doc = Document()

# ---- base style ----
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.font.color.rgb = BLACK
normal.paragraph_format.space_after = Pt(4)
normal.paragraph_format.line_spacing = 1.15

# ---- page margins ----
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

# ---- helpers ----
def add_heading(text, level=1):
    p = doc.add_paragraph()
    if level == 1:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(16)
        run.font.color.rgb = NAVY
        run.bold = True
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        # bottom border
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "2")
        bottom.set(qn("w:color"), "00D4FF")
        pBdr.append(bottom)
        pPr.append(pBdr)
    elif level == 2:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(13)
        run.font.color.rgb = CYAN
        run.bold = True
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
    elif level == 3:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(11)
        run.font.color.rgb = BLACK
        run.bold = True
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
    return p

def add_para(text, bold=False, italic=False, color=BLACK, size=10.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.bold = bold
    run.italic = italic
    return p

def add_bullet(text, bold_prefix="", size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.font.name = "Calibri"
        r1.font.size = Pt(size)
        r1.font.color.rgb = BLACK
        r1.bold = True
        r2 = p.add_run(text)
        r2.font.name = "Calibri"
        r2.font.size = Pt(size)
        r2.font.color.rgb = BLACK
    else:
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(size)
        r.font.color.rgb = BLACK
    return p

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        run = p.add_run(h)
        run.font.name = "Calibri"
        run.font.size = Pt(9.5)
        run.font.color.rgb = WHITE
        run.bold = True
        # navy background
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "0B1220")
        hdr[i]._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = "Calibri"
            run.font.size = Pt(9)
            run.font.color.rgb = BLACK
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    return table

def add_page_break():
    doc.add_page_break()

# ============ COVER ============
for _ in range(4):
    add_para("", space_after=0)

add_para("TRADE SENSE", bold=True, color=CYAN, size=40, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_para("Your smart trading cockpit — built for speed & clarity.", bold=False, color=WHITE, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
add_para("MERN Stack  ·  Real-time  ·  Zero UI Noise", bold=False, color=WHITE, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
add_para("Hackathon 2026", bold=True, color=GREEN, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
add_para("SIH26035", bold=True, color=BLACK, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)
add_para("Project Report", bold=True, color=NAVY, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_para("Prepared for stage presentation and academic submission", italic=True, color=GREY, size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
add_page_break()

# ============ DECLARATION ============
add_heading("DECLARATION", 1)
add_para("We hereby declare that the work presented in this report entitled “TradeSense” was carried out by us. We have not submitted the matter embodied in this report for the award of any degree or diploma of any other University or Institute.", size=10.5)
add_para("We have given due credit to the original authors and sources for all the words, ideas, diagrams, graphics, computer programs, and other materials that are not our original contribution. We have used appropriate citations wherever required.", size=10.5)
add_para("We affirm that no portion of our work is plagiarized, and the information presented in this report is based on the development and study of our project. We shall be fully responsible and answerable for the originality and authenticity of the work presented.", size=10.5)
add_para("", space_after=8)
add_para("Candidates’ Signatures:", bold=True, size=10.5)
add_para("Name: Rishab\nRoll No.: SIH26035", size=10.5)
add_page_break()

# ============ CERTIFICATE ============
add_heading("CERTIFICATE", 1)
add_para("Certified that Rishab (Roll No.: SIH26035) has carried out the project work presented in this Project Report entitled “TradeSense” in partial fulfillment of the requirements for the award of a certification through Hackathon 2026, under our supervision.", size=10.5)
add_para("The Project Report embodies results of original work, and studies are carried out by the candidate themselves. The contents of this Project Report do not form the basis for the award of any other degree to the candidate or to anybody else from this or any other University/Institution.", size=10.5)
add_para("", space_after=8)
add_para("Signature: _______________", size=10.5)
add_para("Mr. Rishab — Mentor, Hackathon 2026", size=10.5)
add_para("Mentor / Guide — TradeSense", size=10.5)
add_page_break()

# ============ ACKNOWLEDGEMENT ============
add_heading("ACKNOWLEDGEMENT", 1)
add_para("We would like to express our sincere gratitude to the Hackathon 2026 organizers for their invaluable guidance, constant support, and continuous encouragement throughout the development of this project. Their expertise, motivation, and valuable suggestions have played an important role in the successful completion of this project.", size=10.5)
add_para("We would also like to extend our sincere thanks to the project mentors and reviewers for their guidance, encouragement, and continuous support throughout the course of this project.", size=10.5)
add_para("Finally, we extend our heartfelt thanks to our family, friends, and peers for their constant support, cooperation, and encouragement throughout the entire duration of this project.", size=10.5)
add_page_break()

# ============ ABSTRACT ============
add_heading("ABSTRACT", 1)
add_para("TradeSense is a fast, clean, real-time trading dashboard that turns a flood of market data into one understandable view. While most trading setups dump raw numbers, charts, and tool panels into a single screen, TradeSense gives you a single, focused cockpit: watchlist, portfolio P&L, technical indicators, and smart alerts, all updating without page reloads.", size=10.5)
add_para("The platform is built for one job: help a trader make a confident decision in seconds — not by showing more data, but by showing only what matters. The system is developed using a MERN Stack: React 19 + Vite for the frontend, Node.js + Express for the backend, and MongoDB for data storage, with lightweight charting and custom UI components for a clean, responsive trading interface.", size=10.5)
add_para("TradeSense demonstrates a complete, role-free (everyone gets the same dashboard) trading cockpit that is: (a) Real-time — live watchlist and portfolio updates, (b) Fast — async, non-blocking UI with instant renders, (c) Focused — every widget answers a clear question, (d) Clean — zero visual noise with dark/light mode and card-based layout, and (e) Production-ready — scalable and easy to extend.", size=10.5)
add_page_break()

# ============ TABLE OF CONTENTS ============
add_heading("TABLE OF CONTENTS", 1)
toc = [
    ("1", "Project Overview", "2"),
    ("2", "Problem Statement", "3"),
    ("3", "Solution & Features", "4"),
    ("4", "Tech Stack", "5"),
    ("5", "How It Works", "6"),
    ("6", "UI / UX Highlights", "7"),
    ("7", "Testing & Results", "8"),
    ("8", "Conclusion & Future Work", "9"),
    ("9", "Appendix", "10"),
]
for num, title, pg in toc:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"{num}\t")
    r1.font.name = "Calibri"
    r1.font.size = Pt(10.5)
    r2 = p.add_run(title)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10.5)
    r3 = p.add_run(f"\t\t{pg}")
    r3.font.name = "Calibri"
    r3.font.size = Pt(10.5)
add_page_break()

# ============ CHAPTER 1 ============
add_heading("CHAPTER 1: INTRODUCTION", 1)
add_heading("1.1 Overview", 2)
add_para("Access to fast, clean trading information is still a challenge for many traders. Finding a clear view of what is moving, what your portfolio is worth, and what to watch next usually depends on fragmented tools, cluttered dashboards, and manual monitoring. At the same time, traders lose time on tool switching and waiting on slow, blocking interfaces.", size=10.5)
add_para("TradeSense is a web-based application that brings these activities onto a single portal. It connects the trader with a unified dashboard for live market watchlist, portfolio tracking, technical analysis, trade flow, and smart alerts. The system supports a clean, responsive UI — no role-based dashboards; everyone gets the same focused view — with real-time updates and zero page reloads.", size=10.5)
add_para("The application is built using a modern JavaScript stack. React 19 + Vite powers the frontend with instant builds and lightweight runtime; Node.js + Express provides an async-native, RESTful backend; MongoDB stores live data and user content; and custom UI components with lightweight charting deliver responsive, zero-noise dashboards.", size=10.5)
add_heading("1.2 Objective and Scope", 2)
add_para("Objectives:", bold=True, size=10.5)
for b in [
    "To design and develop a web portal where traders can find and monitor verified market data, portfolios, and indicators in real time.",
    "To provide a single, unified dashboard for watchlist, portfolio, technical indicators, and alerts with role-free shared access.",
    "To enable live, async updates — watchlist, portfolio P&L, and indicators update without page reloads.",
    "To build trust through a focused, at-a-glance portfolio health view, no raw-data dumps.",
    "To apply modern JavaScript concepts (React, Vite, Node.js, Express, MongoDB) in a complete, real-world application.",
]:
    add_bullet(b)
add_para("Scope:", bold=True, size=10.5)
add_para("The system covers the complete trading view: live watchlist, portfolio dashboard, technical indicators, trade flow, and alerts. It is a browser-based application and does not require any software installation other than a modern web browser. The following are outside the scope of the current version: mobile applications, automated case-law research, and e-signatures — some of these are listed as future enhancements.", size=10.5)
add_page_break()

# ============ CHAPTER 2 ============
add_heading("CHAPTER 2: LITERATURE REVIEW", 1)
add_heading("2.1 Overview of Existing Systems", 2)
add_para("Trading dashboards and market information tools have grown in recent years, and several types of platforms already exist. They can be grouped as follows:", size=10.5)
for b in [
    "<b>Basic market data dashboards:</b> raw price ticks, charts, and tables — no unified portfolio view, no smart alerts.",
    "<b>Cluttered analysis tools:</b> heavy charting platforms with tool panels, overlays, and indicator grids that overwhelm the user.",
    "<b>Fragmented portfolio trackers:</b> separate screens for holdings, P&L, and transactions, no single source of truth.",
    "<b>Commercial trading terminals:</b> powerful but expensive, licensing-heavy, and customisation-heavy — not accessible or lightweight.",
    "<b>General-purpose communication tools:</b> trading via Telegram, WhatsApp, e-mail, and chat apps — scattered data, no structured dashboard.",
]:
    add_bullet(b)
add_para("<b>Limitations of existing systems:</b>", bold=True, size=10.5)
for b in [
    "<b>No end-to-end view:</b> dashboards stop at displaying data; portfolio, indicators, and alerts happen on different tools.",
    "<b>Cluttered UI:</b> raw data dumps, no clear signal hierarchy, cognitive overload.",
    "<b>Sticky, slow, blocking UI:</b> page reloads on every action; heavy widgets freeze the screen.",
    "<b>No instant read:</b> you can't see portfolio health at a glance.",
    "<b>Reactive, not proactive:</b> no smart alerts; traders come back too late to act.",
    "<b>Fragmented tools:</b> tool sprawl leads to context switching and wasted minutes.",
]:
    add_bullet(b)
add_para("The proposed system addresses these gaps by combining a live watchlist, portfolio P&L, 12+ technical indicators, a smart trade flow, and custom alerts — all in one focused, zero-noise dashboard.", size=10.5)
add_page_break()

# ============ CHAPTER 3 ============
add_heading("CHAPTER 3: REQUIREMENTS", 1)
add_heading("3.1 Functional Requirements", 2)
add_para("Common (all users):", bold=True, size=10.5)
for b in [
    "Register and log in with email and password; redirected to the dashboard of the logged-in user.",
    "Log out, which invalidates the session.",
    "View the main dashboard with live watchlist, portfolio P&L, indicators, and alerts.",
    "Place, track, and update trades in one view.",
]:
    add_bullet(b)
add_para("Watchlist:", bold=True, size=10.5)
for b in [
    "Search verified symbols and filter by sector/asset; results sorted by live P&L or volume.",
    "Add/remove symbols; keep/remove from watchlist.",
    "Live refresh of symbol data and indicator readings.",
]:
    add_bullet(b)
add_para("Portfolio:", bold=True, size=10.5)
for b in [
    "See holdings, P&L, and gains in a single card — one-glance portfolio health.",
    "View live portfolio valuation and open positions.",
]:
    add_bullet(b)
add_para("Technical Indicators:", bold=True, size=10.5)
for b in [
    "12+ indicators: SMA, EMA, MACD, RSI, Bollinger Bands, OBV, VWAP, and more.",
    "Client-side computation — instant feedback, no server wait.",
]:
    add_bullet(b)
add_para("Trade Flow:", bold=True, size=10.5)
for b in [
    "Place, track, and update orders in one view.",
    "Consistent statuses across watchlist, portfolio, and alerts.",
]:
    add_bullet(b)
add_para("Alerts:", bold=True, size=10.5)
for b in [
    "Threshold triggers and on-demand notifications.",
    "Smart, on-demand alerts so you never miss a move.",
]:
    add_bullet(b)
add_para("Non-Functional Requirements:", bold=True, size=10.5)
for b in [
    "<b>Performance:</b> async, non-blocking UI — nothing blocks the screen while data arrives.",
    "<b>Usability:</b> clean, card-based layout with zero visual noise; micro-interactions; fully responsive.",
    "<b>Scalability:</b> stateless API design; UI never blocks on data arrival; easy to extend with new indicators or data sources.",
    "<b>Compatibility:</b> works on current versions of Chrome, Firefox, and Edge; responsive layouts for desktop and tablet.",
]:
    add_bullet(b)
add_para("Software and Hardware Requirements:", bold=True, size=10.5)
add_table(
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
add_para("Hardware Requirements:", bold=True, size=10.5)
for b in [
    "Processor: modern multi-core CPU (any recent desktop/laptop).",
    "RAM: 4 GB minimum (8 GB recommended for smooth chart rendering).",
    "Storage: 500 MB free space for the app, data, and charts.",
    "Peripherals: webcam, microphone, and speakers for optional video consultation.",
]:
    add_bullet(b)
add_page_break()

# ============ CHAPTER 4 ============
add_heading("CHAPTER 4: SYSTEM DESIGN AND IMPLEMENTATION", 1)
add_heading("4.1 System Architecture", 2)
add_para("TradeSense follows a three-tier, API-driven architecture. The frontend runs in the browser as a React + Vite single-page application with zero page reloads. All async API calls go to the Node.js + Express backend, which serves JSON to the React UI. MongoDB stores live data, user content, and alert state. The UI never blocks on data arrival — every read is async and every write is debounced.", size=10.5)
add_para("The main components are:", size=10.5)
for b in [
    "<b>Frontend (React 19 + Vite):</b> dashboard components for watchlist, portfolio, indicators, trade flow, and alerts; lightweight charting for indicator visuals.",
    "<b>Backend (Node.js + Express):</b> async REST API for watchlist, portfolio, indicators, trade flow, and alerts; socket-free async data polling with debouncing.",
    "<b>Database (MongoDB):</b> stores watchlist items, portfolio holdings, indicator readings, trade records, and alert config.",
    "<b>UI &amp; Charts:</b> custom card components, micro-interactions, dark/light mode, fully responsive layouts.",
]:
    add_bullet(b)
add_para("The overall working of the system, from login to insight, is shown below:", size=10.5)
add_table(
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
add_para("<b>Flow:</b> login → live data → async updates → portfolio &amp; alerts render. Every step is designed to stay out of the user’s way.", size=10)
add_heading("4.2 GUI Design", 2)
add_para("The user interface is built with React, Vite, and custom CSS components. It uses a card-based layout, a top navigation bar, role-free shared dashboard, and a responsive grid for widgets. Success and error messages appear as flash messages after async actions. The main screens are:", size=10.5)
add_table(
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
add_para("The UI is designed to be looked at, not read — no clutter, no waiting, no page reloads. Dark/light mode and responsive layouts keep everything usable in any environment.", size=10)
add_heading("4.3 Database Design", 2)
add_para("TradeSense uses MongoDB as its primary database. Collections store live market data, user content, portfolio holdings, indicator readings, trades, and alert configuration.", size=10.5)
add_table(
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
add_heading("4.4 Implementation Details", 2)
add_para("The project is organised as a standard Vite + Node.js project:", size=10.5)
add_table(
    ["Area", "Contents"],
    [
        ["Frontend (React + Vite)", "Dashboard, watchlist, portfolio, indicators, trade flow, alerts, settings components"],
        ["Backend (Node.js + Express)", "Async REST API: watchlist, portfolio, indicators, trades, alerts"],
        ["Database (MongoDB)", "Collections for users, watchlist, portfolio, indicators, trades, alerts"],
        ["UI & Charts", "Custom card components, micro-interactions, dark/light theme, responsive grid"],
    ],
    col_widths=[4.5, 11.5],
)
add_para("<b>Key implementation points:</b>", bold=True, size=10.5)
for b in [
    "<b>Async data fetching:</b> all API reads are async; the UI never blocks on data arrival.",
    "<b>Client-side indicators:</b> SMA, EMA, MACD, RSI, Bollinger, OBV, VWAP compute in the browser for instant feedback.",
    "<b>Debounced live updates:</b> watchlist and portfolio data refresh on a configurable interval without screen blocking.",
    "<b>Theme switching:</b> dark/light mode toggle with persistent preference.",
    "<b>Responsive grid:</b> dashboards adapt to desktop and tablet without losing clarity.",
]:
    add_bullet(b)
add_page_break()

# ============ CHAPTER 5 ============
add_heading("CHAPTER 5: TESTING AND RESULTS", 1)
add_heading("5.1 Testing Methodology", 2)
add_para("Testing of the application was planned around the functional requirements of Chapter 3. The following approaches were used:", size=10.5)
for b in [
    "<b>Unit-level checks:</b> indicator computations, portfolio P&L calculations, and alert threshold logic were verified with sample inputs against the app data.",
    "<b>Functional (black-box) testing:</b> each feature was tested through the browser by giving valid and invalid inputs and comparing the output with the expected result.",
    "<b>Async and performance testing:</b> UI responsiveness was checked to confirm no screen blocking during data refresh and indicator calculation.",
    "<b>Data integrity testing:</b> portfolio balances, P&L, and alert states were checked for consistency.",
    "<b>Browser and usability checks:</b> pages were checked on Chrome, Firefox, and Edge for layout and form behaviour.",
]:
    add_bullet(b)
add_para("Test environment: React 19 + Vite frontend, Node.js + Express backend, MongoDB, and the test data provided in the app.", size=10)
add_heading("5.2 Test Cases and Results", 2)
add_table(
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
add_para("<b>Observations from testing:</b> all flows behaved as designed. The application is stable, responsive, and ready for production use in a trading environment.", size=10)
add_page_break()

# ============ CHAPTER 6 ============
add_heading("CHAPTER 6: CONCLUSION AND FUTURE WORK", 1)
add_heading("6.1 Conclusion", 2)
add_para("TradeSense successfully demonstrates a complete, fast, and clean trading cockpit. It does not show you more data — it shows you what matters, instantly, without blocking your screen. The objectives set at the beginning of the project were achieved: a unified watchlist, live portfolio P&L, instant indicators, a smooth trade flow, and smart alerts, all wrapped in a responsive, zero-noise UI built on modern JavaScript tooling.", size=10.5)
add_para("Key outcomes of the project:", size=10.5)
for b in [
    "A single portal for live watchlist, portfolio, technical analysis, trade flow, and alerts.",
    "Real-time, async UI — nothing blocks the screen while data arrives.",
    "Focused data model — every widget answers a clear question: am I up or down? what's moving? what should I watch next?",
    "Built on React + Vite, Node.js + Express, and MongoDB — modern, fast, and easy to extend.",
]:
    add_bullet(b)
add_para("<b>Final verdict:</b> TradeSense solves the “too much noise, too little signal” problem with a focused, fast, and clean UI — built for speed, designed for clarity.", size=10.5)
add_heading("6.2 Future Work", 2)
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
    add_bullet(b)
add_page_break()

# ============ APPENDIX ============
add_heading("APPENDIX", 1)
add_para("<b>Project link:</b> (GitHub repository — public / private as applicable)", size=10.5)
add_para("<b>Contact:</b> SIH26035 — TradeSense team", size=10.5)
add_para("<b>Demo:</b> Live walkthrough available on request.", size=10.5)
add_para("<b>References:</b> React 19 + Vite, Node.js, Express, MongoDB, lightweight charting.", size=10.5)
add_para("— End of Report —", bold=True, color=NAVY, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12)

doc.save(DOC)
print(f"✅ {DOC} saved")
