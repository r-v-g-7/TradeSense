#!/usr/bin/env python3
# pip install python-pptx
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Theme
DARK = RGBColor(0x0E, 0x10, 0x14)
CYAN = RGBColor(0x00, 0xD4, 0xFF)
GREEN = RGBColor(0x00, 0xFF, 0x88)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x9A, 0xA3, 0xAF)
LIGHT = RGBColor(0x1C, 0x21, 0x28)
LIGHT_GREY_BG = RGBColor(0xE2, 0xE8, 0xF0)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SLIDE = prs.slide_layouts[6]  # blank

def add_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_text(slide, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Segoe UI"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, (text, size, color, bold, align_l) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align_l
        run = p.add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.name = font
    return tb

def add_accent_bar(slide, x, y, w, color=CYAN, h=0.06):
    bar = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    bar.line.fill.background()
    return bar

# ---------- SLIDE 1 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, DARK)
add_text(s, 0.8, 1.8, 11.7, 1.2, [("TradeSense", 54, CYAN, True, PP_ALIGN.LEFT)])
add_text(s, 0.8, 2.9, 11.7, 1.0, [("Your smart trading cockpit, built for speed & clarity.", 22, WHITE, False, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 3.9, 2.5, GREEN, 0.08)
add_text(s, 0.8, 4.2, 11.7, 1.5, [
    ("MERN Stack · Real-time · Zero UI Noise", 16, GREY, False, PP_ALIGN.LEFT),
    ("Hackathon 2026 · Project SIH26035", 14, GREY, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_text(s, 0.8, 6.8, 1.5, 0.4, [("←", 12, GREY, True, PP_ALIGN.LEFT)])

# ---------- SLIDE 2 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, LIGHT)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("The Problem", 40, DARK, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 1.8, CYAN, 0.06)
add_text(s, 0.8, 2.0, 11.7, 1.5, [
    ("Too much noise, too little signal.", 36, DARK, True, PP_ALIGN.LEFT),
    ("Fragmented tools → wasted minutes. Cluttered dashboards → cognitive overload. Manual tracking → delayed insights.", 16, GREY, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_text(s, 0.8, 4.5, 5.5, 2.5, [
    ("Traders get overwhelmed by raw data instead of actionable insights.", 14, WHITE, False, PP_ALIGN.LEFT),
    ("Decisions slow down. Manual monitoring eats up focus.", 14, WHITE, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_text(s, 7.5, 2.2, 5.0, 4.0, [
    ("▸  Raw data dumps", 16, GREY, False, PP_ALIGN.LEFT),
    ("▸  Stale or delayed views", 16, GREY, False, PP_ALIGN.LEFT),
    ("▸  Tool sprawl → context switching", 16, GREY, False, PP_ALIGN.LEFT),
    ("▸  No unified view", 16, GREY, False, PP_ALIGN.LEFT),
    ("▸  Slow, reactive workflow", 16, GREY, False, PP_ALIGN.LEFT),
], font="Segoe UI")
add_text(s, 7.5, 5.8, 5.0, 1.0, [("→  TradeSense fixes all of this.", 18, GREEN, True, PP_ALIGN.LEFT)], font="Segoe UI")

# ---------- SLIDE 3 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, DARK)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("The Solution", 40, CYAN, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 2.0, GREEN, 0.06)
add_text(s, 0.8, 2.0, 11.7, 2.0, [
    ("TradeSense: one clean, fast, real-time trading cockpit.",
     36, WHITE, True, PP_ALIGN.LEFT),
    ("Unified dashboard: live market · portfolio · indicators · alerts",
     16, WHITE, False, PP_ALIGN.LEFT),
    ("Built for speed, clarity, and instant decision-making.",
     16, WHITE, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_text(s, 0.8, 5.5, 11.7, 1.5, [
    ("Watchlist", 14, CYAN, True, PP_ALIGN.LEFT),
    ("Portfolio P&L", 14, CYAN, True, PP_ALIGN.LEFT),
    ("Technical Indicators", 14, CYAN, True, PP_ALIGN.LEFT),
    ("Smart Alerts", 14, CYAN, True, PP_ALIGN.LEFT),
    ("Clean, responsive UI", 14, CYAN, True, PP_ALIGN.LEFT)
], font="Segoe UI")

# ---------- SLIDE 4 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, LIGHT_GREY_BG)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("Key Features", 40, DARK, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 1.8, CYAN, 0.06)
features = [
    ("Live Watchlist", "Real-time symbols, keep/remove, quick scan"),
    ("Portfolio Tracker", "Holdings, P&L, gains, live valuation"),
    ("12+ Indicators", "SMA, EMA, MACD, RSI, Bollinger, OBV, VWAP"),
    ("Smart Trade Flow", "Place, track, and update orders in one view"),
    ("Custom Alerts", "Threshold triggers, instant notifications"),
]
for i, (t, d) in enumerate(features):
    y = 2.2 + i * 0.95
    add_text(s, 1.0, y, 3.0, 0.5, [(t, 18, DARK, True, PP_ALIGN.LEFT)], font="Segoe UI")
    add_text(s, 4.2, y, 8.0, 0.9, [(d, 14, GREY, False, PP_ALIGN.LEFT)], font="Segoe UI")
    if i < 4:
        add_accent_bar(s, 1.0, y + 0.7, 11.5, LIGHT_GREY_BG, 0.03)

# ---------- SLIDE 5 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, LIGHT)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("Tech Stack", 40, DARK, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 1.8, CYAN, 0.06)
tech = [
    ("React 19 + Vite", "Fast, modern UI. Instant dev builds, lightweight runtimes."),
    ("Node.js + Express", "Async-native backend. Lightweight, RESTful, easy to extend."),
    ("MongoDB", "Flexible, schema-less. Fast reads/writes for live data."),
    ("UI & Charts", "Custom cards + lightweight charting. Smooth, responsive."),
]
for i, (t, d) in enumerate(tech):
    x = 0.8 + i * 3.1
    add_text(s, x, 2.2, 3.0, 0.6, [(t, 20, DARK, True, PP_ALIGN.CENTER)], font="Segoe UI")
    add_text(s, x, 2.9, 3.0, 1.5, [(d, 13, GREY, False, PP_ALIGN.CENTER)], font="Segoe UI")

# ---------- SLIDE 6 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, LIGHT)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("How It Works", 40, DARK, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 1.8, CYAN, 0.06)
steps = [
    ("1", "User authenticates", "Dashboard loads instantly"),
    ("2", "Live data streams", "UI updates without reload"),
    ("3", "Indicators calculate", "Client-side, instant feedback"),
    ("4", "Portfolio synced", "Unified balance & P&L view"),
    ("5", "Alerts trigger", "Smart, on-demand notifications"),
]
for i, (n, t, d) in enumerate(steps):
    x = 0.8 + i * 2.5
    add_text(s, x, 2.2, 2.2, 0.6, [(n, 24, GREEN, True, PP_ALIGN.CENTER)], font="Segoe UI")
    add_text(s, x, 2.9, 2.2, 1.0, [(t, 13, DARK, True, PP_ALIGN.CENTER)], font="Segoe UI")
    add_text(s, x, 3.8, 2.2, 0.8, [(d, 11, GREY, False, PP_ALIGN.CENTER)], font="Segoe UI")

# ---------- SLIDE 7 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, DARK)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("UI/UX Highlights", 40, CYAN, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 2.0, GREEN, 0.06)
add_text(s, 0.8, 2.1, 11.7, 4.0, [
    ("Dark/light mode", 16, WHITE, False, PP_ALIGN.LEFT),
    ("Card-based layout → zero visual noise", 16, WHITE, False, PP_ALIGN.LEFT),
    ("Smooth micro-interactions", 16, WHITE, False, PP_ALIGN.LEFT),
    ("Fully responsive", 16, WHITE, False, PP_ALIGN.LEFT),
    ("", 8, WHITE, False, PP_ALIGN.LEFT),
    ("“Built for fast, stress-free viewing.”", 22, GREEN, True, PP_ALIGN.LEFT),
    ("", 8, WHITE, False, PP_ALIGN.LEFT),
    ("▸ Instant renders · ▸ No clutter · ▸ Fits any screen", 14, GREY, False, PP_ALIGN.LEFT)
], font="Segoe UI")

# ---------- SLIDE 8 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, LIGHT)
add_text(s, 0.8, 0.6, 11.7, 1.0, [("Why It Stands Out", 40, DARK, True, PP_ALIGN.LEFT)])
add_accent_bar(s, 0.8, 1.6, 1.8, CYAN, 0.06)
add_text(s, 0.8, 2.2, 11.7, 3.5, [
    ("Built for performance", 16, DARK, True, PP_ALIGN.LEFT),
    ("Vite → instant dev & production builds", 14, GREY, False, PP_ALIGN.LEFT),
    ("Async APIs → no blocking UI", 14, GREY, False, PP_ALIGN.LEFT),
    ("Focused data → no dashboards of raw numbers", 14, GREY, False, PP_ALIGN.LEFT),
    ("", 10, WHITE, False, PP_ALIGN.LEFT),
    ("Production-ready structure", 16, DARK, True, PP_ALIGN.LEFT),
    ("Scalable · Fast · Clean", 14, GREY, False, PP_ALIGN.LEFT),
    ("", 10, WHITE, False, PP_ALIGN.LEFT),
    ("“Speed → Clarity → Confidence”", 22, CYAN, True, PP_ALIGN.LEFT)
], font="Segoe UI")

# ---------- SLIDE 9 ----------
s = prs.slides.add_slide(SLIDE)
add_bg(s, DARK)
add_text(s, 0.8, 2.5, 11.7, 2.0, [
    ("See it in action.", 44, GREEN, True, PP_ALIGN.LEFT),
    ("Live demo + Q&A", 18, CYAN, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_accent_bar(s, 0.8, 4.2, 3.0, CYAN, 0.08)
add_text(s, 0.8, 5.0, 5.0, 1.0, [
    ("Project link", 12, GREY, False, PP_ALIGN.LEFT),
    ("GitHub: r-v-g-7/Weighify", 12, WHITE, False, PP_ALIGN.LEFT)
], font="Segoe UI")
add_text(s, 8.0, 5.0, 5.0, 1.0, [
    ("Contact", 12, GREY, False, PP_ALIGN.RIGHT),
    ("Riddhi Vinayak Garg", 12, WHITE, False, PP_ALIGN.RIGHT),
    ("SIH26035", 12, GREY, False, PP_ALIGN.RIGHT)
], font="Segoe UI")

prs.save("TradeSense_Pitch.pptx")
print("✅ TradeSense_Pitch.pptx saved")
