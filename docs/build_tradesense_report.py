"""
Build exact-mirror TradeSense Project Report in BOTH PDF (exact layout/typography
replica of NIET SmartPark reference PDF) and editable DOCX formats.

Usage: python docs/build_tradesense_report.py
Outputs:
  - TradeSense_Project_Report.pdf
  - TradeSense_Project_Report.docx
"""
import base64
import html as html_mod
import os
import re
import sys

import fitz  # PyMuPDF
from playwright.sync_api import sync_playwright
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_data_part1 import METADATA, ABBREVIATIONS, ABSTRACT_PARAS, ABSTRACT_KEYWORDS, CHAPTERS_1_TO_7
from report_data_part2 import CHAPTERS_8_TO_14, REFERENCES

ALL_BLOCKS = CHAPTERS_1_TO_7 + CHAPTERS_8_TO_14
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF_OUT = os.path.join(ROOT, "TradeSense_Project_Report.pdf")
DOCX_OUT = os.path.join(ROOT, "TradeSense_Project_Report.docx")
TMP_DIR = os.path.join(ROOT, "docs", "_build")
os.makedirs(TMP_DIR, exist_ok=True)


def to_roman(n: int) -> str:
    vals = [(100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"),
            (5, "v"), (4, "iv"), (1, "i")]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)


def img_data_uri(rel_path: str) -> str:
    full = os.path.join(ROOT, rel_path)
    with open(full, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    ext = os.path.splitext(full)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
    return f"data:{mime};base64,{b64}"


def strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    return html_mod.unescape(s)


# ======================================================================
# EXACT CSS MIRRORING NIET SMARTPARK REFERENCE PDF
# ======================================================================
REPORT_CSS = """
@page {
  size: A4 portrait;
  margin: 72pt 72pt 72pt 72pt;
}
* { box-sizing: border-box; }
body {
  font-family: "Times New Roman", Times, Georgia, serif;
  font-size: 12pt;
  line-height: 15pt;
  color: #000000;
  margin: 0;
  padding: 0;
}
.page-break { page-break-before: always; break-before: page; }

/* Cover Page (New Report Style) */
.cover-new {
  text-align: center;
  margin: 0;
  padding: 0;
}
.cover-title-new {
  font-size: 20pt;
  font-weight: 700;
  line-height: 24pt;
  margin-top: 2pt;
  margin-bottom: 22pt;
}
.cover-sub-new {
  font-size: 14pt;
  font-weight: 700;
  font-style: italic;
  line-height: 18pt;
  margin-bottom: 20pt;
}
.cover-in-new {
  font-size: 14pt;
  font-weight: 700;
  margin-bottom: 20pt;
}
.cover-course-new {
  font-size: 14pt;
  font-weight: 700;
  line-height: 18pt;
  margin-bottom: 20pt;
}
.cover-sem-new {
  font-size: 14pt;
  font-weight: 700;
  margin-bottom: 20pt;
}
.cover-branch-new {
  font-size: 16pt;
  font-weight: 700;
  margin-bottom: 10pt;
}
.cover-by-new {
  font-size: 14pt;
  font-weight: 700;
  margin-bottom: 18pt;
}
.cover-student-new {
  font-size: 14pt;
  font-weight: 700;
  margin: 5pt 0;
}
.cover-sup-box-new {
  margin-top: 24pt;
  margin-bottom: 14pt;
}
.cover-sup-lbl-new {
  font-size: 12pt;
  font-weight: 700;
  margin-bottom: 4pt;
}
.cover-sup-name-new {
  font-size: 14pt;
  font-weight: 700;
  margin-bottom: 4pt;
}
.cover-sup-desig-new {
  font-size: 12pt;
  font-weight: 700;
}
.cover-logo-new {
  margin: 10pt auto 12pt;
}
.cover-logo-new img {
  width: 166pt;
  height: auto;
  display: block;
  margin: 0 auto;
}
.cover-inst-box-new {
  margin-top: 6pt;
}
.cover-dept-new {
  font-size: 12pt;
  font-weight: 700;
  line-height: 16pt;
  margin-bottom: 4pt;
}
.cover-inst-new {
  font-size: 14pt;
  font-weight: 700;
  line-height: 18.5pt;
}

/* Headings */
h1.front-title, h1.chap-title {
  font-size: 16pt;
  font-weight: 700;
  text-align: center;
  line-height: 21pt;
  margin: 0 0 15pt;
  text-transform: uppercase;
  page-break-after: avoid;
  break-after: avoid;
}
h2.sec-title {
  font-size: 14pt;
  font-weight: 700;
  text-align: left;
  line-height: 17pt;
  margin: 11pt 0 5pt;
  page-break-after: avoid;
  break-after: avoid;
}
h3.sub-title {
  font-size: 12pt;
  font-weight: 700;
  text-align: left;
  line-height: 15pt;
  margin: 8pt 0 2.5pt;
  page-break-after: avoid;
  break-after: avoid;
}

/* Paragraphs & Lists */
p {
  margin: 0 0 6pt;
  text-align: justify;
}
ul, ol {
  margin: 3pt 0 7pt 18pt;
  padding-left: 8pt;
}
li {
  margin-bottom: 3pt;
  text-align: justify;
}
code {
  font-family: "Courier New", Courier, monospace;
  font-size: 10.5pt;
}

/* Signature blocks on Certificate / Declaration */
.sig-block { margin-top: 26pt; text-align: left; }
.sig-line { margin-top: 22pt; margin-bottom: 2pt; }
.sig-sub { font-style: italic; margin-bottom: 14pt; }

/* TOC / LOF / LOT dotted leaders (exact REF row pitch) */
.toc-header {
  display: flex; justify-content: space-between;
  font-weight: 700; font-size: 12pt; margin-bottom: 6pt;
}
.toc-row {
  display: flex; align-items: baseline; margin-bottom: 2.2pt;
  font-size: 12pt; line-height: 14.5pt;
}
.toc-row.chap { font-weight: 700; font-size: 12pt; line-height: 14.5pt; margin-top: 4.5pt; margin-bottom: 1.4pt; }
.toc-row.sub { padding-left: 18pt; font-size: 11.5pt; line-height: 13.3pt; margin-bottom: 0.7pt; }
.toc-row.list-item { font-size: 11.5pt; line-height: 14.2pt; margin-bottom: 3.4pt; }
.toc-label { flex-shrink: 0; max-width: 89%; }
.toc-dots {
  flex: 1;
  border-bottom: 1.1pt dotted #000;
  margin: 0 3.5pt;
  min-width: 12pt;
  transform: translateY(-2.5pt);
}
.toc-pg { flex-shrink: 0; text-align: right; min-width: 20pt; }

/* Tables (exact SmartPark palette #D9DEE8 / #F4F6FA / #BFBFBF) */
.tbl-wrap { margin: 6pt 0 9pt; }
.tbl-wrap.keep-together { break-inside: avoid; page-break-inside: avoid; }
.caption {
  font-size: 11pt;
  line-height: 13.5pt;
  text-align: center;
  margin: 3pt 0 4.5pt;
  page-break-after: avoid;
  break-after: avoid;
}
.fig-caption {
  font-size: 11pt;
  line-height: 13.5pt;
  text-align: center;
  margin: 4pt 0 8pt;
  page-break-before: avoid;
  break-before: avoid;
}
table.rep-table {
  width: 100%;
  border-collapse: collapse;
  margin: 0 auto 3pt;
  table-layout: fixed;
  word-wrap: break-word;
  line-height: 1.24;
}
table.rep-table thead { display: table-header-group; }
table.rep-table tr { break-inside: avoid; page-break-inside: avoid; }
table.rep-table th {
  background-color: #d9dee8;
  border: 0.6pt solid #bfbfbf;
  padding: 4pt 4.5pt;
  text-align: center;
  font-weight: 700;
  vertical-align: middle;
}
table.rep-table td {
  border: 0.6pt solid #bfbfbf;
  padding: 3.8pt 4.8pt;
  text-align: left;
  vertical-align: top;
}
table.rep-table tbody tr:nth-child(even) td {
  background-color: #f4f6fa;
}
table.abbr-table th, table.abbr-table td {
  padding: 3.4pt 6pt;
  line-height: 1.2;
}

/* Code Blocks (exact SmartPark #F3F4F7 Courier 8pt) */
.code-wrap {
  margin: 6pt 0 9pt;
  break-inside: avoid;
  page-break-inside: avoid;
}
pre.code-box {
  background-color: #f3f4f7;
  font-family: "Courier New", Courier, monospace;
  font-size: 8.0pt;
  line-height: 1.28;
  padding: 6.5pt 8.5pt;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  border: 0.4pt solid #e2e5ec;
}

/* Callout / Note Boxes (exact SmartPark #FFF8E6 cream box) */
.note-box {
  background-color: #fff8e6;
  padding: 6.5pt 9.5pt;
  margin: 7pt 0 9pt;
  font-size: 11pt;
  line-height: 14pt;
  text-align: justify;
  break-inside: avoid;
  page-break-inside: avoid;
}

/* Figures */
.fig-wrap {
  text-align: center;
  margin: 6pt 0 8pt;
  break-inside: avoid;
  page-break-inside: avoid;
}
.fig-wrap img {
  max-width: 100%;
  max-height: 490pt;
  object-fit: contain;
  display: block;
  margin: 0 auto;
}
.fig-wrap img.screenshot {
  border: 0.6pt solid #c8cdd6;
  max-height: 222pt;
  width: auto !important;
  max-width: 86%;
}
.fig-wrap img.screenshot-mobile {
  border: none;
  max-height: 255pt;
  width: auto !important;
  max-width: 95%;
}

/* References (exact REF 12pt look on 1 full page) */
.ref-item {
  padding-left: 24pt;
  text-indent: -24pt;
  margin-bottom: 3.8pt;
  font-size: 11.4pt;
  line-height: 13.8pt;
  text-align: justify;
}
.abstract-body p {
  font-size: 12pt;
  line-height: 15pt;
  margin-bottom: 6pt;
}
.compact-chap h1.chap-title { margin-bottom: 10pt; }
.compact-chap h2.sec-title { margin: 8pt 0 3.5pt; }
.compact-chap p { margin-bottom: 4pt; line-height: 14pt; }
.compact-chap ol { margin: 2pt 0 5pt 18pt; }
.compact-chap li { margin-bottom: 1.5pt; line-height: 13.8pt; }
"""


def build_body_html():
    parts = []
    first_chapter = True
    in_compact = False
    for blk in ALL_BLOCKS:
        kind = blk[0]
        if kind == "h1":
            if in_compact:
                parts.append("</div>")
                in_compact = False
            _, chap_num, chap_name = blk
            cls = "" if first_chapter else " page-break"
            first_chapter = False
            if chap_num == "CHAPTER 13":
                parts.append(f'<div class="compact-chap{cls}" data-anchor="{html_mod.escape(chap_num)}">'
                             f'<h1 class="chap-title">{html_mod.escape(chap_num)}<br>{html_mod.escape(chap_name)}</h1>')
                in_compact = True
            else:
                parts.append(f'<div class="chap-marker{cls}" data-anchor="{html_mod.escape(chap_num)}">'
                             f'<h1 class="chap-title">{html_mod.escape(chap_num)}<br>{html_mod.escape(chap_name)}</h1></div>')
        elif kind == "h2":
            parts.append(f'<h2 class="sec-title">{html_mod.escape(blk[1])}</h2>')
        elif kind == "h3":
            parts.append(f'<h3 class="sub-title">{html_mod.escape(blk[1])}</h3>')
        elif kind == "p":
            parts.append(f'<p>{blk[1]}</p>')
        elif kind == "ul":
            items = "".join(f"<li>{it}</li>" for it in blk[1])
            parts.append(f"<ul>{items}</ul>")
        elif kind == "ol":
            items = "".join(f"<li>{it}</li>" for it in blk[1])
            parts.append(f"<ol>{items}</ol>")
        elif kind == "pagebreak":
            parts.append('<div class="page-break"></div>')
        elif kind == "table":
            _, tid, cap, headers, rows, widths, fpt = blk
            colgroup = "".join(f'<col style="width:{w}%;">' for w in widths)
            ths = "".join(f"<th>{h}</th>" for h in headers)
            trs = []
            for r in rows:
                tds = "".join(f"<td>{html_mod.escape(str(c))}</td>" for c in r)
                trs.append(f"<tr>{tds}</tr>")
            keep_cls = " keep-together" if len(rows) <= 10 else ""
            parts.append(
                f'<div class="tbl-wrap{keep_cls}">'
                f'<div class="caption"><b>{html_mod.escape(tid)}:</b> {html_mod.escape(cap)}</div>'
                f'<table class="rep-table" style="font-size:{fpt}pt;"><colgroup>{colgroup}</colgroup>'
                f'<thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'
            )
        elif kind == "fig":
            _, fid, cap, rel_path, wpct = blk
            uri = img_data_uri(rel_path)
            is_mobile = "mobile_responsive" in rel_path
            is_shot = "screenshots" in rel_path
            cls = ' class="screenshot-mobile"' if is_mobile else (' class="screenshot"' if is_shot else "")
            parts.append(
                f'<div class="fig-wrap">'
                f'<img src="{uri}"{cls} style="width:{wpct}%;"/>'
                f'<div class="fig-caption"><b>{html_mod.escape(fid)}:</b> {html_mod.escape(cap)}</div>'
                f'</div>'
            )
        elif kind == "code":
            _, cid, cap, code_txt = blk
            parts.append(
                f'<div class="code-wrap">'
                f'<div class="caption"><b>{html_mod.escape(cid)}:</b> {html_mod.escape(cap)}</div>'
                f'<pre class="code-box">{html_mod.escape(code_txt)}</pre>'
                f'</div>'
            )
        elif kind == "note":
            _, lead, body = blk
            parts.append(f'<div class="note-box"><b>{lead}</b> {body}</div>')

    # References chapter
    if in_compact:
        parts.append("</div>")
    parts.append('<div class="page-break"><h1 class="chap-title">REFERENCES</h1></div>')
    for ref in REFERENCES:
        parts.append(f'<div class="ref-item">{html_mod.escape(ref)}</div>')
    parts.append('<p style="margin-top:10pt;">Online resources accessed in November 2026.</p>')

    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{REPORT_CSS}</style></head><body>{"".join(parts)}</body></html>'


def build_prelim_html(toc_entries, lof_entries, lot_entries, prelim_pages):
    m = METADATA
    logo_uri = img_data_uri("docs/niet_logo_new.png")

    # Cover Page (Page 1 - New Report Style matching Lumière reference)
    cover = f"""
    <div class="cover-new">
      <div class="cover-title-new">TradeSense – Real-Time Paper Trading and<br>Analytics Platform</div>
      <div class="cover-sub-new">A Report Submitted in<br>Partial Fulfilment for<br>award of Bachelor of Technology</div>
      <div class="cover-in-new">In</div>
      <div class="cover-course-new">ADVANCED JAVA PROGRAMMING<br>(BCSE0551)</div>
      <div class="cover-sem-new">Vth SEMESTER</div>
      <div class="cover-branch-new">COMPUTER SCIENCE &amp; ENGINEERING</div>
      <div class="cover-by-new">By</div>
      <div class="cover-student-new">Riddhi Vinayak Garg (2401330100276)</div>
      <div class="cover-student-new">Prateek Singh Pal (2401330100253)</div>
      <div class="cover-sup-box-new">
        <div class="cover-sup-lbl-new">Under the Supervision of</div>
        <div class="cover-sup-name-new">{html_mod.escape(m['supervisor'])}</div>
        <div class="cover-sup-desig-new">{html_mod.escape(m['supervisor_designation'])}</div>
      </div>
      <div class="cover-logo-new"><img src="{logo_uri}" alt="NIET Greater Noida Logo"/></div>
      <div class="cover-inst-box-new">
        <div class="cover-dept-new">Department of Computer Science &amp; Engineering<br>School of Computer Science and Information Technology</div>
        <div class="cover-inst-new">{html_mod.escape(m['institute'])}<br>GREATER NOIDA<br>(An Autonomous Institute)<br>Affiliated to<br>{html_mod.escape(m['university'])}</div>
      </div>
    </div>
    """

    # Declaration (Page i)
    lead_name, lead_roll = m["students"][0]
    decl = f"""
    <div class="page-break">
      <h1 class="front-title" style="font-size:14pt;font-weight:700;margin-top:22pt;margin-bottom:44pt;">DECLARATION</h1>
      <p style="font-size:12pt;line-height:16.5pt;margin-bottom:56pt;text-align:justify;">We hereby declare that the work presented in this report was carried out by me. We have not submitted the matter embodied in this report for the award of any degree or diploma of any other University or Institute.</p>
      
      <div style="text-align:left;font-size:12pt;">
        <p style="margin-bottom:8pt;"><u><b>Team Leader:</b></u></p>
        <p style="margin-bottom:34pt;"><i>{html_mod.escape(lead_name)} (Roll No.: {html_mod.escape(lead_roll)})</i></p>
        <p style="margin-bottom:4pt;">______________________</p>
        <p style="margin-bottom:30pt;"><i>(Candidate’s Signature)</i></p>
        
        <p style="margin-bottom:12pt;"><u><b>Team Members:</b></u></p>
        <p style="margin-bottom:34pt;"><i>1.) {html_mod.escape(m['students'][1][0])} (Roll No.: {html_mod.escape(m['students'][1][1])})</i></p>
        <p style="margin-bottom:4pt;">_______________________</p>
        <p><i>(Candidate’s Signature)</i></p>
      </div>
    </div>
    """

    # Certificate (Page ii)
    cert = f"""
    <div class="page-break">
      <h1 class="front-title" style="font-size:16pt;font-weight:700;margin-top:14pt;margin-bottom:56pt;">CERTIFICATE</h1>
      <p style="font-size:12pt;line-height:17.5pt;margin-bottom:16pt;text-align:justify;">Certified that <b>{html_mod.escape(m['students'][0][0])} ({html_mod.escape(m['students'][0][1])})</b> and <b>{html_mod.escape(m['students'][1][0])} ({html_mod.escape(m['students'][1][1])})</b> have carried out the project work presented in this Project Report in partial fulfillment of the requirements for the award of <b>Bachelor of Technology</b>, <b>CSE, 3rd Year, 5th Sem</b> from <b>Noida Institute of Engineering &amp; Technology</b> under my supervision.</p>
      <p style="font-size:12pt;line-height:17.5pt;margin-bottom:50pt;text-align:justify;">The project entitled <b>{html_mod.escape(m['title_inline'])}</b> is an original work of the candidates.</p>
      
      <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-top:42pt;font-size:12pt;line-height:16pt;">
        <div>
          Signature:____________
        </div>
        <div style="text-align:right;">
          {html_mod.escape(m['supervisor'])}<br>
          Assistant Professor<br>
          CSE &amp; M.TECH INT.<br>
          NIET, Gr. Noida
        </div>
      </div>
    </div>
    """

    # Acknowledgement (Page iii)
    ack = f"""
    <div class="page-break">
      <h1 class="front-title" style="font-size:14pt;font-weight:700;margin-top:14pt;margin-bottom:50pt;">ACKNOWLEDGEMENT</h1>
      <p style="font-size:12pt;line-height:16.5pt;margin-bottom:18pt;text-align:justify;">I would like to express my heartfelt gratitude to <b>{html_mod.escape(m['supervisor'])}</b> for his invaluable guidance, support, and constant supervision throughout the development of this project. His expertise and encouragement have been pivotal in shaping the project.</p>
      <p style="font-size:12pt;line-height:16.5pt;margin-bottom:18pt;text-align:justify;">I would also like to extend my thanks and appreciation to our esteemed <b>HOD ({html_mod.escape(m['hod'])})</b> for her continuous motivation and support. Their encouragement has been instrumental in completing this project successfully.</p>
      <p style="font-size:12pt;line-height:16.5pt;margin-bottom:12pt;text-align:justify;">Finally, I am deeply thankful to my peers and everyone who directly or indirectly contributed to this project with their knowledge, advice, and assistance.</p>
    </div>
    """

    # Abstract (iv)
    abs_html = "".join(f"<p>{p}</p>" for p in ABSTRACT_PARAS)
    abstract = f"""
    <div class="page-break abstract-body">
      <h1 class="front-title">ABSTRACT</h1>
      {abs_html}
      <p style="margin-top:8pt;"><b>Keywords:</b> {html_mod.escape(ABSTRACT_KEYWORDS)}</p>
    </div>
    """

    # Table of Contents
    toc_rows = []
    for title, pg in [
        ("Declaration", prelim_pages.get("DECLARATION", "i")),
        ("Certificate", prelim_pages.get("CERTIFICATE", "ii")),
        ("Acknowledgement", prelim_pages.get("ACKNOWLEDGEMENT", "iii")),
        ("Abstract", prelim_pages.get("ABSTRACT", "iv")),
        ("List of Figures", prelim_pages.get("LIST OF FIGURES", "viii")),
        ("List of Tables", prelim_pages.get("LIST OF TABLES", "ix")),
        ("List of Abbreviations", prelim_pages.get("LIST OF ABBREVIATIONS", "x")),
    ]:
        toc_rows.append(f'<div class="toc-row"><span class="toc-label">{title}</span><span class="toc-dots"></span><span class="toc-pg">{pg}</span></div>')

    for kind, label, pg in toc_entries:
        cls = "chap" if kind == "h1" else "sub"
        toc_rows.append(f'<div class="toc-row {cls}"><span class="toc-label">{html_mod.escape(label)}</span><span class="toc-dots"></span><span class="toc-pg">{pg}</span></div>')

    toc = f"""
    <div class="page-break">
      <h1 class="front-title">TABLE OF CONTENTS</h1>
      <div class="toc-header"><span>Title</span><span>Page No.</span></div>
      {"".join(toc_rows)}
    </div>
    """

    # List of Figures
    lof_rows = "".join(
        f'<div class="toc-row list-item"><span class="toc-label">{html_mod.escape(lbl)}</span><span class="toc-dots"></span><span class="toc-pg">{pg}</span></div>'
        for lbl, pg in lof_entries
    )
    lof = f"""
    <div class="page-break">
      <h1 class="front-title">LIST OF FIGURES</h1>
      {lof_rows}
    </div>
    """

    # List of Tables
    lot_rows = "".join(
        f'<div class="toc-row list-item"><span class="toc-label">{html_mod.escape(lbl)}</span><span class="toc-dots"></span><span class="toc-pg">{pg}</span></div>'
        for lbl, pg in lot_entries
    )
    lot = f"""
    <div class="page-break">
      <h1 class="front-title">LIST OF TABLES</h1>
      {lot_rows}
    </div>
    """

    # List of Abbreviations
    abbr_rows = "".join(
        f"<tr><td>{html_mod.escape(a)}</td><td>{html_mod.escape(f)}</td></tr>"
        for a, f in ABBREVIATIONS
    )
    abbr = f"""
    <div class="page-break">
      <h1 class="front-title">LIST OF ABBREVIATIONS</h1>
      <table class="rep-table abbr-table" style="font-size:10.0pt;">
        <colgroup><col style="width:24%;"><col style="width:76%;"></colgroup>
        <thead><tr><th>Abbreviation</th><th>Full Form</th></tr></thead>
        <tbody>{abbr_rows}</tbody>
      </table>
    </div>
    """

    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{REPORT_CSS}</style></head><body>{cover}{decl}{cert}{ack}{abstract}{toc}{lof}{lot}{abbr}</body></html>'


def render_html_to_pdf(browser, html_str: str, out_path: str):
    page = browser.new_page()
    page.set_content(html_str, wait_until="load")
    page.pdf(
        path=out_path,
        format="A4",
        print_background=True,
        margin={"top": "1in", "bottom": "1in", "left": "1in", "right": "1in"},
    )
    page.close()


def find_page_of_text(doc, needle: str, start_idx: int = 0) -> int:
    """Return 1-based page number inside doc where needle appears (normalized whitespace)."""
    norm_needle = re.sub(r"\s+", " ", needle).strip().lower()
    for i in range(start_idx, len(doc)):
        txt = re.sub(r"\s+", " ", doc[i].get_text("text")).lower()
        if norm_needle in txt:
            return i + 1
    return start_idx + 1


def scan_body_pages(body_pdf_path: str):
    doc = fitz.open(body_pdf_path)
    toc_entries = []
    lof_entries = []
    lot_entries = []

    chap_cursor = 0
    for blk in ALL_BLOCKS:
        kind = blk[0]
        if kind == "h1":
            _, cnum, cname = blk
            pg = find_page_of_text(doc, f"{cnum} {cname}", chap_cursor)
            chap_cursor = pg - 1
            toc_entries.append(("h1", f"{cnum}: {cname}", str(pg)))
        elif kind == "h2":
            pg = find_page_of_text(doc, blk[1], chap_cursor)
            toc_entries.append(("h2", blk[1], str(pg)))
        elif kind == "fig":
            _, fid, cap, _, _ = blk
            pg = find_page_of_text(doc, f"{fid}: {cap}", chap_cursor)
            lof_entries.append((f"{fid}: {cap}", str(pg)))
        elif kind == "table":
            _, tid, cap, _, _, _, _ = blk
            pg = find_page_of_text(doc, f"{tid}: {cap}", chap_cursor)
            lot_entries.append((f"{tid}: {cap}", str(pg)))

    ref_pg = find_page_of_text(doc, "REFERENCES", chap_cursor)
    toc_entries.append(("h1", "REFERENCES", str(ref_pg)))
    total_body = len(doc)
    doc.close()
    return toc_entries, lof_entries, lot_entries, total_body


def scan_prelim_pages(prelim_pdf_path: str):
    doc = fitz.open(prelim_pdf_path)
    out = {}
    targets = ["DECLARATION", "CERTIFICATE", "ACKNOWLEDGEMENT", "ABSTRACT",
               "TABLE OF CONTENTS", "LIST OF FIGURES", "LIST OF TABLES", "LIST OF ABBREVIATIONS"]
    for t in targets:
        for i in range(1, len(doc)):  # skip cover page 0
            lines = [ln.strip().upper() for ln in doc[i].get_text("text").splitlines() if ln.strip()]
            if lines and lines[0] == t:
                out[t] = to_roman(i)  # page index 1 -> 'i'
                break
    doc.close()
    return out


def stamp_page_numbers_and_merge(prelim_pdf: str, body_pdf: str, out_pdf: str):
    pdoc = fitz.open(prelim_pdf)
    bdoc = fitz.open(body_pdf)

    # Draw double border on first 4 pages (Cover, Declaration, Certificate, Acknowledgement)
    r_outer = fitz.Rect(24.0, 24.0, 571.4, 818.0)
    r_inner = fitz.Rect(25.44, 25.44, 570.0, 816.6)
    for p_idx in range(min(4, len(pdoc))):
        p = pdoc[p_idx]
        p.draw_rect(r_outer, color=(0, 0, 0), width=0.5)
        p.draw_rect(r_inner, color=(0, 0, 0), width=0.5)

    # Stamp Roman numerals on prelim pages 1..end (skip Cover page 0)
    for idx in range(1, len(pdoc)):
        page = pdoc[idx]
        lbl = to_roman(idx)
        rect = fitz.Rect(0, 770, page.rect.width, 792)
        page.insert_textbox(rect, lbl, fontsize=12, fontname="tiro", color=(0, 0, 0), align=fitz.TEXT_ALIGN_CENTER)

    # Stamp Arabic numerals on body pages 1..N
    for idx in range(len(bdoc)):
        page = bdoc[idx]
        lbl = str(idx + 1)
        rect = fitz.Rect(0, 792, page.rect.width, 814)
        page.insert_textbox(rect, lbl, fontsize=11, fontname="tiro", color=(0, 0, 0), align=fitz.TEXT_ALIGN_CENTER)

    merged = fitz.open()
    merged.insert_pdf(pdoc)
    merged.insert_pdf(bdoc)
    merged.save(out_pdf, deflate=True, garbage=3)
    total = len(merged)
    merged.close()
    pdoc.close()
    bdoc.close()
    return total


# ======================================================================
# EDITABLE DOCX BUILDER (EXACT CONTENT & STYLING MIRROR)
# ======================================================================
def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_borders(cell, color="BFBFBF", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def add_rich_runs(paragraph, html_text, base_size=12, base_font="Times New Roman"):
    tokens = re.split(r"(<b>|</b>|<code>|</code>|<i>|</i>)", html_text)
    bold = False
    italic = False
    code = False
    for tok in tokens:
        if tok == "<b>": bold = True
        elif tok == "</b>": bold = False
        elif tok == "<i>": italic = True
        elif tok == "</i>": italic = False
        elif tok == "<code>": code = True
        elif tok == "</code>": code = False
        elif tok:
            r = paragraph.add_run(html_mod.unescape(tok))
            r.font.name = "Courier New" if code else base_font
            r.font.size = Pt(10.0 if code else base_size)
            r.bold = bold
            r.italic = italic
            r.font.color.rgb = RGBColor(0, 0, 0)


def build_docx(toc_entries, lof_entries, lot_entries, prelim_pages):
    doc = Document()
    m = METADATA

    # Page setup: A4, 1 inch margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin = Inches(1.0)
        sec.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(6)

    def add_centered(text, size=12, bold=False, italic=False, after=6, before=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        return p

    def add_styled_table(headers, rows, widths_pct, font_pt=9.5):
        t = doc.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        total_in = 6.27  # A4 usable width (8.27 - 2.0)
        hdr_cells = t.rows[0].cells
        # Repeat header row on page break
        trPr = t.rows[0]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
        for i, h in enumerate(headers):
            c = hdr_cells[i]
            c.width = Inches(total_in * widths_pct[i] / 100.0)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(c, "D9DEE8")
            set_cell_borders(c)
            set_cell_margins(c)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(strip_tags(str(h)))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_pt)
            r.bold = True

        for r_idx, row in enumerate(rows):
            rcells = t.add_row().cells
            fill = "F4F6FA" if r_idx % 2 == 1 else "FFFFFF"
            for i, val in enumerate(row):
                c = rcells[i]
                c.width = Inches(total_in * widths_pct[i] / 100.0)
                set_cell_shading(c, fill)
                set_cell_borders(c)
                set_cell_margins(c)
                p = c.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.15
                r = p.add_run(strip_tags(str(val)))
                r.font.name = "Times New Roman"
                r.font.size = Pt(font_pt)
        return t

    # ---- Cover Page ----
    add_centered("TradeSense – Real-Time Paper Trading and\nAnalytics Platform", size=20, bold=True, after=20)
    add_centered("A Report Submitted in\nPartial Fulfilment for\naward of Bachelor of Technology", size=14, bold=True, italic=True, after=16)
    add_centered("In", size=14, bold=True, after=16)
    add_centered("ADVANCED JAVA PROGRAMMING\n(BCSE0551)", size=14, bold=True, after=16)
    add_centered("Vth SEMESTER", size=14, bold=True, after=16)
    add_centered("COMPUTER SCIENCE & ENGINEERING", size=16, bold=True, after=10)
    add_centered("By", size=14, bold=True, after=14)
    for name, roll in m["students"]:
        add_centered(f"{name} ({roll})", size=14, bold=True, after=4)
    add_centered("Under the Supervision of", size=12, bold=True, before=16, after=4)
    add_centered(m["supervisor"], size=14, bold=True, after=4)
    add_centered(m["supervisor_designation"], size=12, bold=True, after=10)
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_after = Pt(8)
    p_logo.add_run().add_picture(os.path.join(ROOT, "docs", "niet_logo_new.png"), width=Inches(2.35))
    add_centered("Department of Computer Science & Engineering\nSchool of Computer Science and Information Technology", size=12, bold=True, after=4)
    add_centered(f"{m['institute']}\nGREATER NOIDA\n(An Autonomous Institute)\nAffiliated to\n{m['university']}", size=14, bold=True, after=0)
    doc.add_page_break()

    # ---- Declaration (Page i) ----
    add_centered("DECLARATION", size=14, bold=True, after=28, before=10)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(36)
    add_rich_runs(p, "We hereby declare that the work presented in this report was carried out by me. We have not submitted the matter embodied in this report for the award of any degree or diploma of any other University or Institute.")
    
    ln, lr = m["students"][0]
    p_tl = doc.add_paragraph()
    p_tl.paragraph_format.space_after = Pt(6)
    r_tl = p_tl.add_run("Team Leader:")
    r_tl.bold = True; r_tl.underline = True
    
    p_tln = doc.add_paragraph()
    p_tln.paragraph_format.space_after = Pt(28)
    r_tln = p_tln.add_run(f"{ln} (Roll No.: {lr})")
    r_tln.italic = True
    
    p_sig1 = doc.add_paragraph("______________________")
    p_sig1.paragraph_format.space_after = Pt(4)
    p_sig1_sub = doc.add_paragraph()
    p_sig1_sub.paragraph_format.space_after = Pt(24)
    r_sub1 = p_sig1_sub.add_run("(Candidate’s Signature)")
    r_sub1.italic = True
    
    p_tm = doc.add_paragraph()
    p_tm.paragraph_format.space_after = Pt(8)
    r_tm = p_tm.add_run("Team Members:")
    r_tm.bold = True; r_tm.underline = True
    
    for i, (n, r) in enumerate(m["students"][1:], 1):
        p_tmn = doc.add_paragraph()
        p_tmn.paragraph_format.space_after = Pt(28)
        r_mn = p_tmn.add_run(f"{i}.) {n} (Roll No.: {r})")
        r_mn.italic = True
        
        p_sig2 = doc.add_paragraph("_______________________")
        p_sig2.paragraph_format.space_after = Pt(4)
        p_sig2_sub = doc.add_paragraph()
        p_sig2_sub.paragraph_format.space_after = Pt(12)
        r_sub2 = p_sig2_sub.add_run("(Candidate’s Signature)")
        r_sub2.italic = True
    doc.add_page_break()

    # ---- Certificate (Page ii) ----
    add_centered("CERTIFICATE", size=16, bold=True, after=36, before=10)
    stud_str = f"<b>{m['students'][0][0]} ({m['students'][0][1]})</b> and <b>{m['students'][1][0]} ({m['students'][1][1]})</b>"
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(14)
    add_rich_runs(p, f"Certified that {stud_str} have carried out the project work presented in this Project Report in partial fulfillment of the requirements for the award of <b>Bachelor of Technology</b>, <b>CSE, 3rd Year, 5th Sem</b> from <b>Noida Institute of Engineering &amp; Technology</b> under my supervision.")
    
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p2.paragraph_format.line_spacing = 1.35
    p2.paragraph_format.space_after = Pt(36)
    add_rich_runs(p2, f"The project entitled <b>{m['title_inline']}</b> is an original work of the candidates.")
    
    t_cert = doc.add_table(rows=1, cols=2)
    t_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_left, c_right = t_cert.rows[0].cells
    c_left.width = Inches(3.1)
    c_right.width = Inches(3.1)
    p_sig_l = c_left.paragraphs[0]
    p_sig_l.add_run("Signature:____________")
    p_sig_r = c_right.paragraphs[0]
    p_sig_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig_r.add_run(f"{m['supervisor']}\n{m['supervisor_designation']}\nCSE & M.TECH INT.\nNIET, Gr. Noida")
    doc.add_page_break()

    # ---- Acknowledgement (Page iii) ----
    add_centered("ACKNOWLEDGEMENT", size=14, bold=True, after=36, before=10)
    p_ack1 = doc.add_paragraph(); p_ack1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ack1.paragraph_format.line_spacing = 1.35
    p_ack1.paragraph_format.space_after = Pt(14)
    add_rich_runs(p_ack1, f"I would like to express my heartfelt gratitude to <b>{m['supervisor']}</b> for his invaluable guidance, support, and constant supervision throughout the development of this project. His expertise and encouragement have been pivotal in shaping the project.")
    
    p_ack2 = doc.add_paragraph(); p_ack2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ack2.paragraph_format.line_spacing = 1.35
    p_ack2.paragraph_format.space_after = Pt(14)
    add_rich_runs(p_ack2, f"I would also like to extend my thanks and appreciation to our esteemed <b>HOD ({m['hod']})</b> for her continuous motivation and support. Their encouragement has been instrumental in completing this project successfully.")
    
    p_ack3 = doc.add_paragraph(); p_ack3.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_ack3.paragraph_format.line_spacing = 1.35
    p_ack3.paragraph_format.space_after = Pt(12)
    add_rich_runs(p_ack3, "Finally, I am deeply thankful to my peers and everyone who directly or indirectly contributed to this project with their knowledge, advice, and assistance.")
    doc.add_page_break()

    # ---- Abstract ----
    add_centered("ABSTRACT", size=16, bold=True, after=14)
    for para in ABSTRACT_PARAS:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_rich_runs(p, para)
    pk = doc.add_paragraph(); pk.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_rich_runs(pk, f"<b>Keywords:</b> {ABSTRACT_KEYWORDS}")
    doc.add_page_break()

    # ---- TOC / LOF / LOT / Abbreviations ----
    add_centered("TABLE OF CONTENTS", size=16, bold=True, after=12)
    toc_tbl_rows = [
        ["Declaration", prelim_pages.get("DECLARATION", "i")],
        ["Certificate", prelim_pages.get("CERTIFICATE", "ii")],
        ["Acknowledgement", prelim_pages.get("ACKNOWLEDGEMENT", "iii")],
        ["Abstract", prelim_pages.get("ABSTRACT", "iv")],
        ["List of Figures", prelim_pages.get("LIST OF FIGURES", "viii")],
        ["List of Tables", prelim_pages.get("LIST OF TABLES", "ix")],
        ["List of Abbreviations", prelim_pages.get("LIST OF ABBREVIATIONS", "x")],
    ] + [[("    " if k == "h2" else "") + lbl, pg] for k, lbl, pg in toc_entries]
    add_styled_table(["Title", "Page No."], toc_tbl_rows, [86, 14], 10.0)
    doc.add_page_break()

    add_centered("LIST OF FIGURES", size=16, bold=True, after=12)
    add_styled_table(["Figure", "Page No."], [[lbl, pg] for lbl, pg in lof_entries], [86, 14], 10.0)
    doc.add_page_break()

    add_centered("LIST OF TABLES", size=16, bold=True, after=12)
    add_styled_table(["Table", "Page No."], [[lbl, pg] for lbl, pg in lot_entries], [86, 14], 10.0)
    doc.add_page_break()

    add_centered("LIST OF ABBREVIATIONS", size=16, bold=True, after=12)
    add_styled_table(["Abbreviation", "Full Form"], [[a, f] for a, f in ABBREVIATIONS], [24, 76], 10.0)

    # ---- Chapters 1 to 14 ----
    for blk in ALL_BLOCKS:
        kind = blk[0]
        if kind == "pagebreak":
            doc.add_page_break()
        elif kind == "h1":
            doc.add_page_break()
            add_centered(f"{blk[1]}\n{blk[2]}", size=16, bold=True, after=12)
        elif kind == "h2":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(blk[1]); r.font.name = "Times New Roman"; r.font.size = Pt(14); r.bold = True
        elif kind == "h3":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(blk[1]); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
        elif kind == "p":
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_rich_runs(p, blk[1])
        elif kind == "ul":
            for it in blk[1]:
                p = doc.add_paragraph(style="List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_after = Pt(3)
                add_rich_runs(p, it)
        elif kind == "ol":
            for it in blk[1]:
                p = doc.add_paragraph(style="List Number")
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_after = Pt(3)
                add_rich_runs(p, it)
        elif kind == "table":
            _, tid, cap, headers, rows, widths, fpt = blk
            pc = doc.add_paragraph(); pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_before = Pt(6); pc.paragraph_format.space_after = Pt(4)
            pc.paragraph_format.keep_with_next = True
            add_rich_runs(pc, f"<b>{tid}:</b> {cap}", base_size=11)
            add_styled_table(headers, rows, widths, fpt)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == "fig":
            _, fid, cap, rel_path, wpct = blk
            p_img = doc.add_paragraph(); p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(6); p_img.paragraph_format.space_after = Pt(3)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(os.path.join(ROOT, rel_path), width=Inches(6.2 * wpct / 100.0))
            pc = doc.add_paragraph(); pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_after = Pt(10)
            add_rich_runs(pc, f"<b>{fid}:</b> {cap}", base_size=11)
        elif kind == "code":
            _, cid, cap, code_txt = blk
            pc = doc.add_paragraph(); pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_before = Pt(6); pc.paragraph_format.space_after = Pt(3)
            pc.paragraph_format.keep_with_next = True
            add_rich_runs(pc, f"<b>{cid}:</b> {cap}", base_size=11)
            ct = doc.add_table(rows=1, cols=1)
            ct.alignment = WD_TABLE_ALIGNMENT.CENTER
            cell = ct.rows[0].cells[0]
            cell.width = Inches(6.27)
            set_cell_shading(cell, "F3F4F7")
            set_cell_borders(cell, color="E2E5EC", sz="4")
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            cp = cell.paragraphs[0]
            cp.paragraph_format.line_spacing = 1.15
            cp.paragraph_format.space_after = Pt(0)
            r = cp.add_run(code_txt)
            r.font.name = "Courier New"
            r.font.size = Pt(8.0)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == "note":
            _, lead, body = blk
            nt = doc.add_table(rows=1, cols=1)
            nt.alignment = WD_TABLE_ALIGNMENT.CENTER
            cell = nt.rows[0].cells[0]
            cell.width = Inches(6.27)
            set_cell_shading(cell, "FFF8E6")
            set_cell_borders(cell, color="FFF8E6", sz="0")
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            np = cell.paragraphs[0]; np.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            np.paragraph_format.space_after = Pt(0)
            add_rich_runs(np, f"<b>{lead}</b> {body}", base_size=11)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---- References ----
    doc.add_page_break()
    add_centered("REFERENCES", size=16, bold=True, after=12)
    for ref in REFERENCES:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.32)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(ref); r.font.name = "Times New Roman"; r.font.size = Pt(11.5)
    p_acc = doc.add_paragraph("Online resources accessed in November 2026.")
    p_acc.paragraph_format.space_before = Pt(6)

    doc.save(DOCX_OUT)
    print(f"Saved editable DOCX: {DOCX_OUT}")


def main():
    body_pdf = os.path.join(TMP_DIR, "body.pdf")
    prelim_pdf = os.path.join(TMP_DIR, "prelim.pdf")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # Pass 1: Render Body PDF & extract exact page numbers
        print("Rendering main body (Chapters 1-14 + References)...")
        body_html = build_body_html()
        render_html_to_pdf(browser, body_html, body_pdf)
        toc_entries, lof_entries, lot_entries, body_pages = scan_body_pages(body_pdf)
        print(f"Body rendered: {body_pages} pages, {len(toc_entries)} TOC entries, {len(lof_entries)} figures, {len(lot_entries)} tables.")

        # Pass 1 Prelim: Render Preliminary pages to resolve Roman numerals
        prelim_pages = {}
        for _ in range(2):
            prelim_html = build_prelim_html(toc_entries, lof_entries, lot_entries, prelim_pages)
            render_html_to_pdf(browser, prelim_html, prelim_pdf)
            prelim_pages = scan_prelim_pages(prelim_pdf)

        # Final Pass Prelim with stabilized Roman page numbers
        prelim_html = build_prelim_html(toc_entries, lof_entries, lot_entries, prelim_pages)
        render_html_to_pdf(browser, prelim_html, prelim_pdf)
        browser.close()

    total_pages = stamp_page_numbers_and_merge(prelim_pdf, body_pdf, PDF_OUT)
    print(f"Saved exact-mirror PDF: {PDF_OUT} ({total_pages} pages total)")

    build_docx(toc_entries, lof_entries, lot_entries, prelim_pages)
    print("REPORT_BUILD_COMPLETE")


if __name__ == "__main__":
    main()
