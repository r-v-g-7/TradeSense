#!/usr/bin/env python3
"""Build tradesense_deck.pptx with the custom dark-theme UI design."""
import sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ── Colour palette ──────────────────────────────────────────────────────────
BG        = RGBColor(0x0A, 0x0F, 0x1A)   # dark background
CARD_BG   = RGBColor(0x11, 0x18, 0x27)   # card fill
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT     = RGBColor(0xB0, 0xB8, 0xC4)
MUTED     = RGBColor(0x6B, 0x72, 0x80)
ACCENT    = RGBColor(0x00, 0xB4, 0xD8)   # cyan
ACCENT2   = RGBColor(0x48, 0xCA, 0xE4)   # lighter cyan
GREEN     = RGBColor(0x00, 0xE6, 0x76)
RED       = RGBColor(0xFF, 0x52, 0x52)
TITLE_CY = RGBColor(0x00, 0xB4, 0xD8)

# ── Helpers ───────────────────────────────────────────────────────────────────
def _set_fill(shape, rgb):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb

def rect(slide, l, t, w, h, fill=None, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t),
                                 Inches(w), Inches(h))
    shp.line.fill.background()
    if fill is not None:
        _set_fill(shp, fill)
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    return shp

def rrect(slide, l, t, w, h, fill=None, radius=0.08):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(l), Inches(t), Inches(w), Inches(h))
    shp.line.fill.background()
    if fill is not None:
        _set_fill(shp, fill)
    else:
        shp.fill.background()
    # adjust corner radius
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    return shp

def oval(slide, l, t, w, h, fill, alpha=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(l), Inches(t),
                                 Inches(w), Inches(h))
    shp.line.fill.background()
    _set_fill(shp, fill)
    return shp

def txt(slide, text, l, t, w, h, size=14, bold=False, color=WHITE,
        font="Calibri", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        italic=False, line_spacing=None, space_after=None, word_wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.vertical_anchor = anchor
    # clear default paragraph
    tf.clear()
    lines = text.split("\n") if isinstance(text, str) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        if space_after is not None:
            p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.name = font
        run.font.color.rgb = color
    return tb

def multi_text(slide, paragraphs, l, t, w, h, anchor=MSO_ANCHOR.TOP, word_wrap=True,
              line_spacing=None):
    """paragraphs = list of dicts: {text, size, bold, color, font, align, italic, space_after, line_spacing}"""
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = word_wrap
    tf.vertical_anchor = anchor
    tf.clear()
    for i, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = pspec.get("align", PP_ALIGN.LEFT)
        ls = pspec.get("line_spacing", line_spacing)
        if ls:
            p.line_spacing = ls
        if pspec.get("space_after") is not None:
            p.space_after = Pt(pspec["space_after"])
        run = p.add_run()
        run.text = pspec.get("text", "")
        run.font.size = Pt(pspec.get("size", 14))
        run.font.bold = pspec.get("bold", False)
        run.font.italic = pspec.get("italic", False)
        run.font.name = pspec.get("font", "Calibri")
        run.font.color.rgb = pspec.get("color", WHITE)
    return tb

def add_table(slide, rows, l, t, w, h, header_fill=None, cell_fill=None,
              header_color=WHITE, cell_color=LIGHT, font_size=11,
              first_col_bold=False, col_widths=None):
    """rows = list of list of strings. First row is header if header_fill set."""
    nrows = len(rows)
    ncols = len(rows[0]) if rows else 0
    gtbl = slide.shapes.add_table(nrows, ncols, Inches(l), Inches(t),
                                  Inches(w), Inches(h))
    table = gtbl.table
    # disable default styling banding
    tblPr = table._tbl.tblPr
    tblPr.set('firstRow', '0')
    tblPr.set('bandRow', '0')
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(val)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0 and header_fill:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
                txt_color = header_color
                b = True
                sz = font_size + 1
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = cell_fill if cell_fill else CARD_BG
                txt_color = cell_color
                b = (first_col_bold and c == 0)
                sz = font_size
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.size = Pt(sz)
                    run.font.bold = b
                    run.font.name = "Calibri"
                    run.font.color.rgb = txt_color
    return gtbl

def slide_bg(slide, color=BG):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color

def top_bar(slide, color=ACCENT, h=0.06):
    rect(slide, 0, 0, 13.333, h, fill=color)

def bot_bar(slide, color=ACCENT, h=0.06):
    rect(slide, 0, 7.5 - h, 13.333, h, fill=color)

def side_accent(slide, color=ACCENT, w=0.12):
    rect(slide, 0, 0, w, 7.5, fill=color)

def bg_glow(slide, cx, cy, r, color, alpha=85):
    """Add a translucent circle in the corner for visual depth."""
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy),
                                 Inches(r), Inches(r))
    shp.line.fill.background()
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    # set transparency via XML on the solidFill element
    spPr = shp._element.spPr
    solidFill = spPr.find(qn('a:solidFill'))
    if solidFill is None:
        solidFill = spPr.makeelement(qn('a:solidFill'), {})
        spPr.append(solidFill)
    srgb = solidFill.find(qn('a:srgbClr'))
    if srgb is None:
        srgb = solidFill.makeelement(qn('a:srgbClr'), {})
        solidFill.append(srgb)
    srgb.set('val', '%02X%02X%02X' % (color[0], color[1], color[2]))
    # remove existing alpha if present
    for existing_a in srgb.findall(qn('a:alpha')):
        srgb.remove(existing_a)
    a = srgb.makeelement(qn('a:alpha'), {})
    a.set('val', str(int(alpha * 1000)))  # alpha in thousandths of percent
    srgb.append(a)
    return shp

# ── Slide builders ────────────────────────────────────────────────────────────
def s01_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    slide_bg(slide)
    side_accent(slide, ACCENT, 0.12)
    side_accent(slide, ACCENT2, 0.05)  # offset slightly
    bg_glow(slide, 10.5, -0.5, 3.5, ACCENT, 88)
    bg_glow(slide, 11.5, 1.0, 2.5, ACCENT2, 90)
    bg_glow(slide, 9.8, 1.5, 1.8, GREEN, 90)

    multi_text(slide, [
        {"text": "TRADESENSE", "size": 52, "bold": True, "color": WHITE,
         "font": "Calibri", "space_after": 6},
        {"text": "Real-Time Paper Trading & Market Analytics Platform",
         "size": 22, "color": ACCENT2, "font": "Calibri", "space_after": 16},
        {"text": "Built with React \u00b7 Vite \u00b7 Node.js \u00b7 Express \u00b7 WebSocket \u00b7 REST API",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 30},
        {"text": "SIH 2026  |  Problem Statement: SIH26035",
         "size": 11, "color": MUTED, "font": "Calibri", "space_after": 4},
        {"text": "Presenter: Rishab Singh",
         "size": 11, "color": MUTED, "font": "Calibri"},
    ], 0.6, 1.8, 9, 3.5)

def s02_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, RED, 0.06)
    bot_bar(slide, RED, 0.06)

    multi_text(slide, [
        {"text": "THE PROBLEM", "size": 30, "bold": True, "color": RED,
         "font": "Calibri", "space_after": 14},
        {"text": "Retail traders & students face 4 major barriers:",
         "size": 16, "color": WHITE, "font": "Calibri", "space_after": 22},
        {"text": "No access to real-time Indian market data (NSE/BSE) without expensive terminals",
         "size": 14, "color": WHITE, "font": "Calibri", "space_after": 10},
        {"text": "Paper trading platforms are either too basic or locked behind paywalls",
         "size": 14, "color": WHITE, "font": "Calibri", "space_after": 10},
        {"text": "Technical analysis tools are scattered \u2014 no single place to get signals + execute",
         "size": 14, "color": WHITE, "font": "Calibri", "space_after": 10},
        {"text": "No risk-free environment to practice strategies before risking real money",
         "size": 14, "color": WHITE, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.4, 8.5, 3.2)

    rrect(slide, 0.5, 3.9, 9.0, 2.6, fill=CARD_BG, radius=0.06)
    multi_text(slide, [
        {"text": "THE RESULT?", "size": 18, "bold": True, "color": RED,
         "font": "Calibri", "space_after": 8},
        {"text": "Students and retail traders learn trading theory but never get hands-on experience with live market data, real-time execution, and performance analytics \u2014 the gap between knowledge and practice stays wide.",
         "size": 14, "color": LIGHT, "font": "Calibri", "line_spacing": 1.4},
    ], 0.8, 4.1, 8.2, 2.2, line_spacing=1.4)

def s03_solution(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, GREEN, 0.06)
    bot_bar(slide, GREEN, 0.06)

    multi_text(slide, [
        {"text": "OUR SOLUTION", "size": 30, "bold": True, "color": GREEN,
         "font": "Calibri", "space_after": 12},
        {"text": "TradeSense is a full-stack real-time paper trading platform that brings live NSE market data, technical analysis, order execution, and portfolio analytics together in one web application \u2014 completely free to use.",
         "size": 16, "color": WHITE, "font": "Calibri", "line_spacing": 1.3, "space_after": 24},
    ], 0.5, 0.35, 9, 2.2, line_spacing=1.3)

    rrect(slide, 0.5, 2.1, 4.3, 4.6, fill=CARD_BG, radius=0.05)
    rrect(slide, 5.2, 2.1, 4.3, 4.6, fill=CARD_BG, radius=0.05)

    # Left card
    multi_text(slide, [
        {"text": "\u26a1  Live NSE Market Data", "size": 17, "bold": True, "color": WHITE,
         "font": "Calibri", "space_after": 10},
        {"text": "Real-time quotes from Yahoo Finance\u2019s free API. 20-stock Indian market universe. Prices update every few seconds via WebSocket. LIVE/CLOSED badge states truthfully.",
         "size": 13, "color": LIGHT, "font": "Calibri", "line_spacing": 1.35},
    ], 0.7, 2.25, 3.85, 4.2, line_spacing=1.35)

    # Right card
    multi_text(slide, [
        {"text": "\u25ce  Technical Analysis Engine", "size": 17, "bold": True, "color": WHITE,
         "font": "Calibri", "space_after": 10},
        {"text": "9 indicators: SMA, EMA, RSI, MACD, Bollinger Bands, ATR, Stochastic, OBV, VWAP. Combined into a weighted BUY/SELL signal with per-indicator vote breakdown. Candlestick charts with 180-day history.",
         "size": 13, "color": LIGHT, "font": "Calibri", "line_spacing": 1.35},
    ], 5.4, 2.25, 3.85, 4.2, line_spacing=1.35)

    # Bottom banner
    rect(slide, 0.5, 6.9, 9, 0.45, fill=ACCENT)
    txt(slide, "One platform. Live data. Real execution. Real analytics. Zero risk.",
        0.7, 6.92, 8.6, 0.4, size=14, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER)

def s04_tech_stack(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, ACCENT2, 0.06)
    bot_bar(slide, ACCENT2, 0.06)

    multi_text(slide, [
        {"text": "TECH STACK", "size": 28, "bold": True, "color": ACCENT2,
         "font": "Calibri", "space_after": 8},
        {"text": "Built entirely in JavaScript/TypeScript with a modern component-based architecture.",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 22},
    ], 0.5, 0.35, 9, 1.2)

    # Predictable positions — known-good coordinates
    columns = [
        {"left": 0.5, "top": 1.7, "width": 3.9, "accent": ACCENT,
         "title": "Frontend",
         "items": [
             ("React 19", "Component-based UI with hooks and context"),
             ("Vite", "Lightning-fast dev server & bundler"),
             ("TypeScript", "Type-safe codebase end to end"),
             ("Responsive UI", "Works on desktop & tablet"),
             ("Dark Theme", "Trading-terminal aesthetic"),
         ]},
        {"left": 4.7, "top": 1.7, "width": 3.9, "accent": GREEN,
         "title": "Backend",
         "items": [
             ("Node.js", "Non-blocking I/O runtime"),
             ("Express.js", "REST API + middleware chain"),
             ("WebSocket", "Real-time bidirectional stream"),
             ("SQLite", "Lightweight persistent storage"),
             ("Auth Middleware", "JWT + session-based security"),
         ]},
        {"left": 8.9, "top": 1.7, "width": 3.9, "accent": RED,
         "title": "Infra & Tools",
         "items": [
             ("lightweight-charts", "Candlestick & line charts"),
             ("In-Memory Cache", "Fast market state lookup"),
             ("Jest + Supertest", "Unit & integration tests"),
             ("Docker-ready", "Containerized deployment"),
             ("Structured Logs", "JSON logs for observability"),
         ]},
    ]

    for col in columns:
        l, t, w = col["left"], col["top"], col["width"]
        accent = col["accent"]
        rrect(slide, l, t, w, 4.6, fill=CARD_BG, radius=0.05)

        # accent top bar inside card
        rect(slide, l, t, w, 0.06, fill=accent)
        txt(slide, " " + col["title"], l + 0.2, t + 0.16, w - 0.3, 0.4,
            size=16, bold=True, color=accent)

        y = t + 0.7
        for name, desc in col["items"]:
            txt(slide, "\u25b8 " + name, l + 0.2, y, w - 0.4, 0.32,
                size=13, bold=True, color=WHITE)
            txt(slide, desc, l + 0.2, y + 0.3, w - 0.4, 0.28,
                size=11, color=LIGHT)
            y += 0.72

def s05_live_market(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, RED, 0.06)
    bot_bar(slide, RED, 0.06)

    multi_text(slide, [
        {"text": "LIVE MARKET  \u2022  REAL-TIME QUOTES", "size": 24, "bold": True,
         "color": RED, "font": "Calibri", "space_after": 6},
        {"text": "Every stock refreshes from the exchange feed via WebSocket. Prices flash green on up-ticks, red on down-ticks.",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    # Left: market board table
    rrect(slide, 0.5, 1.4, 6.0, 2.7, fill=CARD_BG, radius=0.05)
    txt(slide, "\u25cf LIVE \u00b7 NSE", 0.7, 1.5, 2.0, 0.3, size=11, bold=True, color=GREEN)
    txt(slide, "LIVE MARKET BOARD", 0.7, 1.5, 4.0, 0.3, size=14, bold=True, color=WHITE)
    rows = [
        ["Symbol", "Price", "Change", ""],
        ["TCS", "5,420.00", "+1.23%", "\u25b2"],
        ["INFY", "1,785.50", "-0.45%", "\u25bc"],
        ["RELIANCE", "2,950.25", "+2.10%", "\u25b2"],
        ["HDFCBANK", "1,645.80", "+0.87%", "\u25b2"],
        ["ICICIBANK", "1,190.00", "-1.12%", "\u25bc"],
    ]
    add_table(slide, rows, 0.7, 1.9, 5.6, 2.1, header_fill=ACCENT,
              cell_fill=CARD_BG, header_color=WHITE, cell_color=LIGHT,
              font_size=12, first_col_bold=True, col_widths=[1.3, 1.6, 1.5, 0.5])

    # Right: market snapshot cards (two stacked)
    rrect(slide, 6.7, 1.4, 6.0, 1.25, fill=CARD_BG, radius=0.05)
    txt(slide, "\u25cf NSE SESSION", 6.9, 1.5, 2.5, 0.3, size=11, bold=True, color=ACCENT)
    txt(slide, "MARKET SNAPSHOT", 6.9, 1.5, 4.0, 0.3, size=14, bold=True, color=WHITE)
    snap_rows = [
        ["Market Regime", "BULLISH"],
        ["Index TS", "78.42"],
        ["Volatility", "NORMAL"],
        ["Active Stocks", "20"],
    ]
    add_table(slide, snap_rows, 6.9, 1.9, 5.5, 0.65,
              header_fill=None, cell_fill=CARD_BG, header_color=WHITE,
              cell_color=LIGHT, font_size=11, first_col_bold=False,
              col_widths=[2.5, 1.2])

    rrect(slide, 6.7, 2.8, 6.0, 1.25, fill=CARD_BG, radius=0.05)
    txt(slide, "TOP MOVERS", 6.9, 2.9, 4.0, 0.3, size=13, bold=True, color=WHITE)
    moves_rows = [
        ["Top Gainer", "RELIANCE  +2.10%"],
        ["Top Loser", "ICICIBANK  -1.12%"],
    ]
    add_table(slide, moves_rows, 6.9, 3.25, 5.5, 0.65,
              header_fill=None, cell_fill=CARD_BG, header_color=WHITE,
              cell_color=LIGHT, font_size=11, first_col_bold=False,
              col_widths=[2.0, 2.2])

    # Bottom: technical analysis
    rrect(slide, 0.5, 4.3, 12.2, 2.7, fill=CARD_BG, radius=0.05)
    txt(slide, "\u25cf SIGNAL: STRONG BUY", 0.7, 4.4, 3.5, 0.3,
        size=11, bold=True, color=GREEN)
    txt(slide, "TECHNICAL ANALYSIS  \u2022  TCS", 0.7, 4.4, 5.0, 0.3,
        size=14, bold=True, color=WHITE)
    txt(slide, "180-day candlestick chart + 9 indicators combined into weighted composite signal",
        0.7, 4.75, 8.0, 0.3, size=11, color=LIGHT)

    ind_rows = [
        ["Indicator", "Vote", ""],
        ["SMA (20)", "\u25b2 BUY", "\u25b2"],
        ["EMA (12)", "\u25b2 BUY", "\u25b2"],
        ["RSI (14)", "\u25cf NEUTRAL", "\u25cf"],
        ["MACD", "\u25b2 BUY", "\u25b2"],
        ["Bollinger Bands", "\u25bc SELL", "\u25bc"],
        ["ATR", "\u25cf NEUTRAL", "\u25cf"],
        ["Stochastic %K/%D", "\u25b2 BUY", "\u25b2"],
        ["OBV", "\u25b2 BUY", "\u25b2"],
        ["VWAP", "\u25b2 BUY", "\u25b2"],
    ]
    add_table(slide, ind_rows, 0.7, 5.1, 11.5, 1.75,
              header_fill=ACCENT, cell_fill=CARD_BG,
              header_color=WHITE, cell_color=LIGHT, font_size=11,
              first_col_bold=True, col_widths=[3.8, 1.8, 0.5])

def s06_order_engine(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, GREEN, 0.06)
    bot_bar(slide, GREEN, 0.06)

    multi_text(slide, [
        {"text": "ORDER EXECUTION ENGINE", "size": 26, "bold": True, "color": GREEN,
         "font": "Calibri", "space_after": 6},
        {"text": "A rule-based matching engine that executes orders against live prices with realistic slippage, commission, and position tracking.",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    rrect(slide, 0.5, 1.4, 5.9, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "ORDER TYPES SUPPORTED", 0.7, 1.5, 5.0, 0.35,
        size=14, bold=True, color=WHITE)
    types = [
        ("MARKET", "Execute immediately at current price"),
        ("LIMIT", "Execute only at specified price or better"),
        ("STOP", "Trigger when price crosses threshold"),
        ("STOP LIMIT", "Stop + limit combined"),
        ("TRAILING STOP", "Dynamic stop that follows price"),
        ("DAY / GTC", "Validity: today or good-till-cancelled"),
    ]
    y = 1.95
    for name, desc in types:
        txt(slide, "\u25b8 " + name, 0.7, y, 2.0, 0.28, size=12, bold=True, color=ACCENT)
        txt(slide, desc, 0.7, y + 0.26, 5.5, 0.24, size=11, color=LIGHT)
        y += 0.55

    rrect(slide, 6.7, 1.4, 6.0, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "MATCHING ENGINE FEATURES", 6.9, 1.5, 5.0, 0.35,
        size=14, bold=True, color=WHITE)
    feats = [
        ("Optimistic Locking", "version column prevents double-fill"),
        ("Slippage Model", "Realistic fill-price deviation"),
        ("Commission", "Brokerage charged per order"),
        ("Funds Check", "Buying power validated before fill"),
        ("Holding Check", "Sell requires existing position"),
        ("State Machine", "OPEN \u2192 FILLED \u2192 CANCELLED"),
    ]
    y = 1.95
    for name, desc in feats:
        txt(slide, "\u25b8 " + name, 6.9, y, 2.2, 0.28, size=12, bold=True, color=GREEN)
        txt(slide, desc, 6.9, y + 0.26, 5.5, 0.24, size=11, color=LIGHT)
        y += 0.5

    # Order lifecycle steps
    rrect(slide, 0.5, 4.2, 12.2, 2.8, fill=CARD_BG, radius=0.05)
    txt(slide, "ORDER LIFECYCLE", 0.7, 4.3, 6.0, 0.35,
        size=14, bold=True, color=WHITE)

    steps = [
        ("1", "PLACE ORDER", "Trader submits MARKET/LIMIT/STOP order via UI", ACCENT),
        ("2", "VALIDATE", "Engine checks funds, holdings, price validity", ACCENT2),
        ("3", "MATCH", "Rule-based engine matches against live tick", GREEN),
        ("4", "FILL", "Position updated, P&L recalculated, notification sent", GREEN),
    ]
    step_w = 2.85
    step_gap = 0.15
    start_x = 0.7
    y_top = 4.75
    for i, (n, label, desc, color) in enumerate(steps):
        x = start_x + i * (step_w + step_gap)
        # step circle
        shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.9), Inches(y_top),
                                     Inches(0.55), Inches(0.55))
        shp.line.fill.background()
        _set_fill(shp, color)
        tf = shp.text_frame
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = n
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.name = "Calibri"
        # label
        txt(slide, label, x + 0.1, y_top + 0.65, step_w - 0.2, 0.3,
            size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        # desc
        txt(slide, desc, x + 0.1, y_top + 0.95, step_w - 0.2, 0.5,
            size=10, color=LIGHT, align=PP_ALIGN.CENTER, line_spacing=1.15)
        # arrow between steps
        if i < len(steps) - 1:
            arrow_x = x + step_w
            shp_a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                           Inches(arrow_x + 0.02), Inches(y_top + 0.15),
                                           Inches(0.12), Inches(0.25))
            shp_a.line.fill.background()
            _set_fill(shp_a, LIGHT)

def s07_portfolio(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, ACCENT, 0.06)
    bot_bar(slide, ACCENT, 0.06)

    multi_text(slide, [
        {"text": "PORTFOLIO & RISK ANALYTICS", "size": 26, "bold": True, "color": ACCENT,
         "font": "Calibri", "space_after": 6},
        {"text": "Track every position with average-cost accounting and measure performance with institutional-grade metrics.",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    rrect(slide, 0.5, 1.4, 5.9, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "POSITION TRACKING", 0.7, 1.5, 5.0, 0.35, size=14, bold=True, color=WHITE)
    pos_items = [
        ("Average Cost", "Industry-standard cost basis per holding"),
        ("Realized P&L", "Locked profit/loss from closed trades"),
        ("Unrealized P&L", "Mark-to-market on open positions"),
        ("Holdings", "Quantity, avg price, current value"),
        ("Buying Power", "Available cash for new orders"),
        ("Sector Allocation", "Pie chart of sector exposure"),
    ]
    y = 1.95
    for name, desc in pos_items:
        txt(slide, "\u25b8 " + name, 0.7, y, 2.2, 0.28, size=12, bold=True, color=ACCENT)
        txt(slide, desc, 0.7, y + 0.26, 5.5, 0.24, size=11, color=LIGHT)
        y += 0.48

    rrect(slide, 6.7, 1.4, 6.0, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "PERFORMANCE METRICS", 6.9, 1.5, 5.0, 0.35, size=14, bold=True, color=WHITE)
    perf_items = [
        ("Equity Curve", "Portfolio value over time (30s snapshots)"),
        ("Sharpe Ratio", "Risk-adjusted return metric"),
        ("Max Drawdown", "Worst peak-to-trough decline"),
        ("Win Rate", "% of profitable closed trades"),
        ("Total Return", "Overall P&L since inception"),
        ("Trade History", "Full audit of every fill"),
    ]
    y = 1.95
    for name, desc in perf_items:
        txt(slide, "\u25b8 " + name, 6.9, y, 2.2, 0.28, size=12, bold=True, color=GREEN)
        txt(slide, desc, 6.9, y + 0.26, 5.5, 0.24, size=11, color=LIGHT)
        y += 0.48

    # Dashboard widgets
    rrect(slide, 0.5, 4.2, 12.2, 2.8, fill=CARD_BG, radius=0.05)
    txt(slide, "DASHBOARD WIDGETS", 0.7, 4.3, 6.0, 0.35, size=14, bold=True, color=WHITE)
    widgets = [
        ("Total Portfolio Value", "Rs 12,84,500", "+Rs 45,300 (3.65%)", True),
        ("Day P&L", "+Rs 12,450", "3 winning trades today", True),
        ("Open Positions", "4", "2 profitable \u00b7 2 unrealized loss", False),
        ("Total Trades", "27", "Win rate: 63%", True),
    ]
    w_w = 2.85
    w_gap = 0.15
    w_start = 0.7
    for i, (label, value, sub, up) in enumerate(widgets):
        x = w_start + i * (w_w + w_gap)
        rrect(slide, x, 4.75, w_w, 1.7, fill=RGBColor(0x16, 0x20, 0x30), radius=0.08)
        txt(slide, label, x + 0.15, 4.85, w_w - 0.3, 0.28, size=10, color=LIGHT)
        txt(slide, value, x + 0.15, 5.15, w_w - 0.3, 0.35, size=18, bold=True,
            color=GREEN if up else RED)
        txt(slide, sub, x + 0.15, 5.55, w_w - 0.3, 0.25, size=11, color=LIGHT)

def s08_sales_tax(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, ACCENT2, 0.06)
    bot_bar(slide, ACCENT2, 0.06)

    multi_text(slide, [
        {"text": "REAL-TIME SALES TAXES ON EVERY ORDER \u2014 AND WHY",
         "size": 22, "bold": True, "color": ACCENT2, "font": "Calibri", "space_after": 6},
        {"text": "A short explainer for the audience: sales tax applied at order time, computed from live prices, embedded in every fill.",
         "size": 12, "color": LIGHT, "font": "Calibri", "space_after": 14, "line_spacing": 1.2},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    rrect(slide, 0.5, 1.3, 12.2, 1.5, fill=CARD_BG, radius=0.05)
    txt(slide, "THE CORE IDEA", 0.7, 1.4, 5.0, 0.3, size=13, bold=True, color=ACCENT2)
    txt(slide, "Every time an order fills, the matching engine computes the applicable sales tax from the execution price and embeds it in the fill record. This means tax liability is captured at the moment of trade \u2014 not estimated at year-end \u2014 giving traders and admins a real-time view of tax exposure.",
        0.7, 1.72, 11.5, 0.9, size=12, color=LIGHT, line_spacing=1.3)

    rrect(slide, 0.5, 3.0, 5.9, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "WHAT GETS TAXED", 0.7, 3.1, 5.0, 0.3, size=13, bold=True, color=WHITE)
    taxed = [
        ("Equity Trades", "Delivery & intraday \u2014 slab per holding period"),
        ("Order Value", "Tax base = execution price \u00d7 quantity"),
        ("Slippage Component", "Tax also applies to slippage-adjusted fill"),
        ("Commission", "Tax on brokerage component"),
        ("Per-Order Record", "Every fill stores tax computed + rate used"),
    ]
    y = 3.5
    for name, desc in taxed:
        txt(slide, "\u25b8 " + name, 0.7, y, 2.2, 0.26, size=11, bold=True, color=ACCENT2)
        txt(slide, desc, 0.7, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.45

    rrect(slide, 6.7, 3.0, 6.0, 2.6, fill=CARD_BG, radius=0.05)
    txt(slide, "WHY AT ORDER TIME", 6.9, 3.1, 5.0, 0.3, size=13, bold=True, color=WHITE)
    why = [
        ("Real-Time Visibility", "Trader sees tax impact before confirming"),
        ("No Year-End Guesswork", "Liability accumulated incrementally"),
        ("Audit Trail", "Every fill has tax computed + rate + timestamp"),
        ("Admin Dashboard", "Aggregate tax collected across all users"),
        ("Accurate P&L", "Net return after tax shown per position"),
    ]
    y = 3.5
    for name, desc in why:
        txt(slide, "\u25b8 " + name, 6.9, y, 2.2, 0.26, size=11, bold=True, color=GREEN)
        txt(slide, desc, 6.9, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.45

    rrect(slide, 0.5, 5.8, 12.2, 1.2, fill=CARD_BG, radius=0.05)
    txt(slide, "EXAMPLE", 0.7, 5.9, 3.0, 0.25, size=12, bold=True, color=ACCENT2)
    txt(slide, "Trader buys 100 TCS @ Rs 5,420 \u2192 Execution value = Rs 5,42,000 \u2192 Sales tax @ 0.1% = Rs 542 \u2192 Fill record stores: price, qty, tax_amount, tax_rate, timestamp. Portfolio P&L reflects post-tax value.",
        0.7, 6.2, 11.5, 0.7, size=11, color=LIGHT, line_spacing=1.3)

def s09_alerts(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, GREEN, 0.06)
    bot_bar(slide, GREEN, 0.06)

    multi_text(slide, [
        {"text": "ALERTS, WATCHLISTS & NOTIFICATIONS", "size": 24, "bold": True,
         "color": GREEN, "font": "Calibri", "space_after": 6},
        {"text": "Stay informed without staring at the screen. Server-side alerts fire on every engine tick.",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    rrect(slide, 0.5, 1.4, 5.9, 2.5, fill=CARD_BG, radius=0.05)
    txt(slide, "PRICE ALERTS", 0.7, 1.5, 5.0, 0.3, size=13, bold=True, color=WHITE)
    alert_items = [
        ("Crosses Above", "Alert when price crosses above target"),
        ("Falls Below", "Alert when price drops below target"),
        ("Server-Side", "Evaluated on every engine tick"),
        ("In-App Notification", "Bell icon + notification center"),
        ("Multiple Alerts", "Set alerts on any stock"),
    ]
    y = 1.9
    for name, desc in alert_items:
        txt(slide, "\u25b8 " + name, 0.7, y, 2.0, 0.26, size=11, bold=True, color=GREEN)
        txt(slide, desc, 0.7, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.42

    rrect(slide, 6.7, 1.4, 6.0, 2.5, fill=CARD_BG, radius=0.05)
    txt(slide, "WATCHLISTS", 6.9, 1.5, 5.0, 0.3, size=13, bold=True, color=WHITE)
    watch_items = [
        ("Custom Lists", "Create named watchlists"),
        ("Track Stocks", "Add any of 20 NSE stocks"),
        ("Real-Time Updates", "Prices refresh via WebSocket"),
        ("Quick Trade", "One-click from watchlist to order form"),
        ("Persisted", "Saved per user in database"),
    ]
    y = 1.9
    for name, desc in watch_items:
        txt(slide, "\u25b8 " + name, 6.9, y, 2.0, 0.26, size=11, bold=True, color=ACCENT)
        txt(slide, desc, 6.9, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.42

    rrect(slide, 0.5, 4.1, 12.2, 2.9, fill=CARD_BG, radius=0.05)
    txt(slide, "NOTIFICATION CENTER", 0.7, 4.2, 6.0, 0.3, size=13, bold=True, color=WHITE)
    notifs = [
        ("2s ago", "\u25b8 ORDER FILLED \u2014 MARKET BUY 10 INFY @ Rs 1,785.50", "fill", GREEN),
        ("15s ago", "\u25b8 PRICE ALERT \u2014 TCS crossed above Rs 5,400", "alert", ACCENT),
        ("32s ago", "\u25b8 SIGNAL UPDATE \u2014 TCS: STRONG BUY (6/9 indicators)", "signal", GREEN),
        ("1m ago",  "\u25b8 NEWS EVENT \u2014 RELIANCE: earnings beat, +2.10%", "news", ACCENT2),
        ("2m ago",  "\u25b8 ORDER FILLED \u2014 LIMIT SELL 5 HDFCBANK @ Rs 1,648", "fill", GREEN),
    ]
    y = 4.6
    for time, msg, kind, color in notifs:
        txt(slide, time, 0.7, y, 1.0, 0.22, size=10, color=MUTED)
        txt(slide, msg, 1.7, y, 10.5, 0.24, size=11, color=LIGHT)
        # tiny dot
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(12.3), Inches(y + 0.02),
                                     Inches(0.08), Inches(0.08))
        dot.line.fill.background()
        _set_fill(dot, color)
        y += 0.45

def s10_admin(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, RED, 0.06)
    bot_bar(slide, RED, 0.06)

    multi_text(slide, [
        {"text": "ADMIN DASHBOARD  \u2022  CONTROL THE MARKET", "size": 22, "bold": True,
         "color": RED, "font": "Calibri", "space_after": 6},
        {"text": "Full control panel for admins: start/pause the engine, switch volatility modes, fire news events, monitor users.",
         "size": 12, "color": LIGHT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.3, 9, 1.1, line_spacing=1.2)

    rrect(slide, 0.5, 1.4, 5.9, 2.5, fill=CARD_BG, radius=0.05)
    txt(slide, "ENGINE CONTROLS", 0.7, 1.5, 5.0, 0.3, size=13, bold=True, color=WHITE)
    ctrl = [
        ("Start / Pause", "Toggle market engine on/off"),
        ("Volatility Modes", "Calm \u00b7 Normal \u00b7 Wild"),
        ("Regime Switch", "Force Bull / Bear / Neutral"),
        ("News Events", "Fire earnings, downgrades, scandals"),
        ("Speed Control", "Adjust tick frequency"),
    ]
    y = 1.9
    for name, desc in ctrl:
        txt(slide, "\u25b8 " + name, 0.7, y, 2.0, 0.26, size=11, bold=True, color=RED)
        txt(slide, desc, 0.7, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.42

    rrect(slide, 6.7, 1.4, 6.0, 2.5, fill=CARD_BG, radius=0.05)
    txt(slide, "ADMIN TOOLS", 6.9, 1.5, 5.0, 0.3, size=13, bold=True, color=WHITE)
    tools = [
        ("User Management", "View all registered users"),
        ("Role-based Access", "Trader vs Admin roles"),
        ("Audit Log", "Every action logged with timestamp"),
        ("Database Seeder", "Reset to clean state"),
        ("Session Monitor", "Active sessions overview"),
    ]
    y = 1.9
    for name, desc in tools:
        txt(slide, "\u25b8 " + name, 6.9, y, 2.0, 0.26, size=11, bold=True, color=ACCENT)
        txt(slide, desc, 6.9, y + 0.24, 5.5, 0.22, size=10, color=LIGHT)
        y += 0.42

    rrect(slide, 0.5, 4.1, 12.2, 2.9, fill=CARD_BG, radius=0.05)
    txt(slide, "VOLATILITY MODE DEMO", 0.7, 4.2, 6.0, 0.3, size=13, bold=True, color=WHITE)
    modes = [
        ("CALM", "Low volatility, small price swings, stable market", GREEN),
        ("NORMAL", "Standard volatility, realistic daily ranges", ACCENT2),
        ("WILD", "High volatility, large swings, chaotic market \u2014 great for demo", RED),
    ]
    m_w = 3.8
    m_gap = 0.2
    m_start = 0.7
    for i, (mode, desc, color) in enumerate(modes):
        x = m_start + i * (m_w + m_gap)
        # colored top tab
        rect(slide, x, 4.6, m_w, 0.08, fill=color)
        # mode name in colored circle
        shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + 0.15),
                                     Inches(4.75), Inches(1.1), Inches(0.4))
        shp.line.fill.background()
        _set_fill(shp, color)
        tf = shp.text_frame
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = mode
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.name = "Calibri"
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        # desc
        txt(slide, desc, x + 0.15, 5.25, m_w - 0.3, 0.6, size=11, color=LIGHT,
            line_spacing=1.3, align=PP_ALIGN.CENTER)

def s11_demo(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, ACCENT, 0.06)
    bot_bar(slide, ACCENT, 0.06)

    multi_text(slide, [
        {"text": "DEMO FLOW  \u2022  2-MINUTE WALKTHROUGH", "size": 24, "bold": True,
         "color": ACCENT, "font": "Calibri", "space_after": 18},
    ], 0.5, 0.35, 9, 0.8)

    steps = [
        ("1", "LOGIN", "Login as demo user \u2192 Dashboard shows live prices, gainers/losers, market regime badge", ACCENT),
        ("2", "VIEW STOCK", "Click any stock (e.g. TCS) \u2192 180-day candlestick chart + technical analysis panel with all 9 indicators and composite signal", ACCENT2),
        ("3", "PLACE ORDER", "Trade tab \u2192 MARKET BUY 10 INFY \u2192 order fills in ~2s \u2192 notification bell shows the fill", GREEN),
        ("4", "LIMIT ORDER", "Place LIMIT BUY below market \u2192 watch it rest OPEN \u2192 cancel it \u2192 see state change", GREEN),
        ("5", "PORTFOLIO", "Portfolio tab \u2192 position with avg cost, unrealized P&L, sector allocation, equity curve filling up", ACCENT),
        ("6", "ADMIN DEMO", "Login as admin \u2192 switch volatility to WILD \u2192 prices go crazy \u2192 fire news event \u2192 price reacts \u2192 audit log records it", RED),
    ]
    step_w = 3.85
    step_h = 3.5
    step_gap_x = 0.2
    step_gap_y = 0.2
    start_x = 0.5
    start_y = 1.2

    for idx, (n, title, desc, color) in enumerate(steps):
        col = idx % 3
        row = idx // 3
        x = start_x + col * (step_w + step_gap_x)
        y = start_y + row * (step_h + step_gap_y)
        rrect(slide, x, y, step_w, step_h, fill=CARD_BG, radius=0.06)

        # top accent bar
        rect(slide, x, y, step_w, 0.06, fill=color)

        # big number circle
        shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + step_w/2 - 0.4),
                                     Inches(y + 0.2), Inches(0.8), Inches(0.8))
        shp.line.fill.background()
        _set_fill(shp, color)
        tf = shp.text_frame
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = n
        run.font.size = Pt(24)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.name = "Calibri"

        txt(slide, title, x + 0.2, y + 1.15, step_w - 0.4, 0.32,
            size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        txt(slide, desc, x + 0.2, y + 1.55, step_w - 0.4, 1.6,
            size=11, color=LIGHT, align=PP_ALIGN.CENTER, line_spacing=1.35)

def s12_impact(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, GREEN, 0.06)
    bot_bar(slide, GREEN, 0.06)

    multi_text(slide, [
        {"text": "WHAT WE SOLVED \u2014 IMPACT", "size": 28, "bold": True, "color": GREEN,
         "font": "Calibri", "space_after": 20},
    ], 0.5, 0.35, 9, 0.8)

    cards = [
        {"left": 0.5, "top": 1.2, "w": 3.9, "h": 2.8, "accent": ACCENT,
         "icon": "\u25ce", "title": "Real-Time Data Access",
         "body": "Free, real-time NSE market data for 20 stocks \u2014 no expensive terminal needed. Live quotes every few seconds via WebSocket."},
        {"left": 4.7, "top": 1.2, "w": 3.9, "h": 2.8, "accent": GREEN,
         "icon": "\u25ce", "title": "Hands-On Learning",
         "body": "Students and retail traders get a risk-free environment to practice strategies with real market data and realistic execution."},
        {"left": 8.9, "top": 1.2, "w": 3.9, "h": 2.8, "accent": ACCENT2,
         "icon": "\u25ce", "title": "Technical Analysis",
         "body": "9 indicators combined into weighted signals \u2014 educational and actionable. Understand why a stock is a buy or sell."},
        {"left": 0.5, "top": 4.2, "w": 3.9, "h": 2.7, "accent": RED,
         "icon": "\u25ce", "title": "Real Execution Engine",
         "body": "Market, Limit, Stop, Stop-Limit, Trailing Stop \u2014 full order types with realistic slippage + commission."},
        {"left": 4.7, "top": 4.2, "w": 3.9, "h": 2.7, "accent": GREEN,
         "icon": "\u25ce", "title": "Secure & Authenticated",
         "body": "PBKDF2 password hashing, session auth, role-based access. Traders and admins have appropriate permissions."},
        {"left": 8.9, "top": 4.2, "w": 3.9, "h": 2.7, "accent": ACCENT2,
         "icon": "\u25ce", "title": "Modern Web Stack",
         "body": "React + Vite frontend, Node.js + Express backend, WebSocket real-time, responsive dark UI. Built for speed and usability."},
    ]
    for c in cards:
        l, t, w, h = c["left"], c["top"], c["w"], c["h"]
        accent = c["accent"]
        rrect(slide, l, t, w, h, fill=CARD_BG, radius=0.06)
        rect(slide, l, t, 0.07, h, fill=accent)
        txt(slide, c["icon"] + "  " + c["title"], l + 0.2, t + 0.15, w - 0.4, 0.35,
            size=13, bold=True, color=accent)
        txt(slide, c["body"], l + 0.2, t + 0.6, w - 0.4, h - 0.7,
            size=11, color=LIGHT, line_spacing=1.4)

def s13_thanks(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(slide)
    top_bar(slide, ACCENT, 0.06)
    bot_bar(slide, ACCENT, 0.06)
    bg_glow(slide, 10.5, -0.5, 3.5, ACCENT, 88)
    bg_glow(slide, 11.5, 1.0, 2.5, ACCENT2, 90)
    bg_glow(slide, 9.8, 1.5, 1.8, GREEN, 90)

    multi_text(slide, [
        {"text": "THANK YOU", "size": 46, "bold": True, "color": WHITE,
         "font": "Calibri", "space_after": 6},
        {"text": "Questions?", "size": 22, "color": ACCENT2, "font": "Calibri",
         "space_after": 28},
        {"text": "TradeSense  \u2022  Real-Time Paper Trading & Market Analytics",
         "size": 13, "color": LIGHT, "font": "Calibri", "space_after": 4},
        {"text": "Built with React \u00b7 Vite \u00b7 Node.js \u00b7 Express \u00b7 WebSocket \u00b7 REST API",
         "size": 12, "color": MUTED, "font": "Calibri", "space_after": 4},
        {"text": "SIH 2026  |  Problem: SIH26035  |  Presenter: Rishab Singh",
         "size": 11, "color": MUTED, "font": "Calibri"},
    ], 0.5, 1.8, 7.5, 4.0)

# ── Main ──────────────────────────────────────────────────────────────────────
def build(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    s01_title(prs)
    s02_problem(prs)
    s03_solution(prs)
    s04_tech_stack(prs)
    s05_live_market(prs)
    s06_order_engine(prs)
    s07_portfolio(prs)
    s08_sales_tax(prs)
    s09_alerts(prs)
    s10_admin(prs)
    s11_demo(prs)
    s12_impact(prs)
    s13_thanks(prs)

    prs.save(output_path)
    print(f"Built {output_path} with {len(prs.slides._sldIdLst)} slides")
    return 0

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "tradesense_deck.pptx"
    sys.exit(build(out))
