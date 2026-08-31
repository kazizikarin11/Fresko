#!/usr/bin/env python3
"""
Generate weathergpt_presentation.pptx - a dense, SIH-finalist-style 6-slide deck
for SIH26068 "WeatherGPT: Conversational AI for Weather Forecasting, Alerts, and
Climate Information".

Content source: weathergpt_ppt_content.md (same directory).
Requires: python-pptx (tested with 1.0.2), Python 3.9.

Design language:
  - Widescreen 16:9
  - Dark-blue headers (#1B3A5C), green accents (#2E7D32), white/light-gray bg
  - Dense multi-column layouts, architecture diagrams from colored boxes + arrows,
    comparison tables, and colored tech-stack badges.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

# ----------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------
DARK_BLUE = RGBColor(0x1B, 0x3A, 0x5C)
MID_BLUE = RGBColor(0x2C, 0x5F, 0x8A)
LIGHT_BLUE = RGBColor(0xE3, 0xEF, 0xF7)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
LIGHT_GREEN = RGBColor(0xE6, 0xF2, 0xE6)
ORANGE = RGBColor(0xE8, 0x7A, 0x1E)
RED = RGBColor(0xC0, 0x39, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xF2, 0xF4, 0xF7)
MID_GRAY = RGBColor(0xD5, 0xDB, 0xE2)
DARK_TEXT = RGBColor(0x22, 0x2A, 0x33)
SLATE = RGBColor(0x45, 0x59, 0x6B)

# ----------------------------------------------------------------------------
# Presentation setup (16:9)
# ----------------------------------------------------------------------------
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW = prs.slide_width
SH = prs.slide_height


# ----------------------------------------------------------------------------
# Low-level helpers
# ----------------------------------------------------------------------------
def add_slide():
    return prs.slides.add_slide(BLANK)


def _set_fill(shape, color):
    if color is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = color


def _set_line(shape, color, width=0.75):
    if color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = color
        shape.line.width = Pt(width)


def rect(slide, x, y, w, h, fill=WHITE, line=MID_GRAY, line_w=0.75,
         shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    _set_fill(sp, fill)
    _set_line(sp, line, line_w)
    sp.shadow.inherit = False
    return sp


def _apply_runs(tf, lines, default_size, default_color, default_bold, align):
    """lines: list of dicts or strings. dict keys: text, size, color, bold,
    bullet(bool), level(int), align."""
    first = True
    for ln in lines:
        if isinstance(ln, str):
            ln = {"text": ln}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = ln.get("align", align)
        space = ln.get("space_after")
        if space is not None:
            p.space_after = Pt(space)
        else:
            p.space_after = Pt(2)
        p.space_before = Pt(ln.get("space_before", 0))
        r = p.add_run()
        prefix = ""
        if ln.get("bullet"):
            prefix = "\u2022 "
        elif ln.get("dash"):
            prefix = "\u2013 "
        r.text = prefix + ln.get("text", "")
        f = r.font
        f.size = Pt(ln.get("size", default_size))
        f.bold = ln.get("bold", default_bold)
        f.italic = ln.get("italic", False)
        f.color.rgb = ln.get("color", default_color)
        f.name = "Calibri"
        if ln.get("level"):
            try:
                p.level = ln["level"]
            except Exception:
                pass


def textbox(slide, x, y, w, h, lines, size=10, color=DARK_TEXT, bold=False,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, wrap=True,
            fill=None, line=None, line_w=0.75, margin=0.04):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(margin))
    if isinstance(lines, str):
        lines = [lines]
    _apply_runs(tf, lines, size, color, bold, align)
    if fill is not None or line is not None:
        # draw a backing rectangle behind (textbox itself has no reliable fill)
        pass
    return tb


def panel(slide, x, y, w, h, title, body_lines, title_fill=DARK_BLUE,
          title_color=WHITE, body_fill=WHITE, title_size=11, body_size=9,
          title_h=0.30, line=MID_GRAY, accent=None):
    """A titled panel: colored header bar + body box with bullet lines."""
    # body background
    rect(slide, x, y, w, h, fill=body_fill, line=line, line_w=0.75)
    # accent strip
    if accent:
        rect(slide, x, y, 0.06, h, fill=accent, line=None)
    # title bar
    rect(slide, x, y, w, title_h, fill=title_fill, line=None)
    textbox(slide, x + 0.05, y, w - 0.1, title_h, [title], size=title_size,
            color=title_color, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    # body
    textbox(slide, x + 0.08, y + title_h + 0.02, w - 0.16, h - title_h - 0.06,
            body_lines, size=body_size, color=DARK_TEXT)


def badge(slide, x, y, w, h, text, fill=MID_BLUE, color=WHITE, size=8):
    sp = rect(slide, x, y, w, h, fill=fill, line=None,
              shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(0.02))
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    r.font.name = "Calibri"
    return sp


def flow_box(slide, x, y, w, h, lines, fill=LIGHT_BLUE, line=MID_BLUE,
             title=None, title_color=DARK_BLUE, size=8, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = rect(slide, x, y, w, h, fill=fill, line=line, line_w=1.0, shape=shape)
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(0.03))
    body = []
    if title:
        body.append({"text": title, "bold": True, "color": title_color,
                     "size": size + 1, "align": PP_ALIGN.CENTER})
    if isinstance(lines, str):
        lines = [lines]
    for ln in lines:
        if isinstance(ln, str):
            body.append({"text": ln, "size": size, "align": PP_ALIGN.CENTER,
                         "color": DARK_TEXT})
        else:
            ln.setdefault("align", PP_ALIGN.CENTER)
            ln.setdefault("size", size)
            body.append(ln)
    _apply_runs(tf, body, size, DARK_TEXT, False, PP_ALIGN.CENTER)
    return sp


def arrow(slide, x1, y1, x2, y2, color=DARK_BLUE, width=1.75):
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                    Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    cn.line.color.rgb = color
    cn.line.width = Pt(width)
    # add arrowhead
    ln = cn.line._get_or_add_ln()
    tail = ln.makeelement(qn('a:tailEnd'),
                          {'type': 'triangle', 'w': 'med', 'len': 'med'})
    ln.append(tail)
    cn.shadow.inherit = False
    return cn


def title_bar(slide, text, sub=None):
    rect(slide, 0, 0, 13.333, 0.62, fill=DARK_BLUE, line=None)
    rect(slide, 0, 0.62, 13.333, 0.05, fill=GREEN, line=None)
    textbox(slide, 0.25, 0, 9.5, 0.62, [text], size=20, color=WHITE, bold=True,
            anchor=MSO_ANCHOR.MIDDLE)
    # SIH tag on right
    badge(slide, 11.55, 0.13, 1.55, 0.36, "SIH 2026  |  SIH26068",
          fill=GREEN, color=WHITE, size=8)
    if sub:
        textbox(slide, 0.25, 0.40, 9.5, 0.22, [sub], size=9, color=LIGHT_BLUE,
                anchor=MSO_ANCHOR.MIDDLE)


def make_table(slide, x, y, w, h, data, col_widths=None, header_fill=DARK_BLUE,
               header_color=WHITE, size=8, header_size=8, zebra=LIGHT_GRAY):
    rows = len(data)
    cols = len(data[0])
    gtbl = slide.shapes.add_table(rows, cols, Inches(x), Inches(y),
                                  Inches(w), Inches(h))
    tbl = gtbl.table
    tbl.first_row = True
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    for r in range(rows):
        for c in range(cols):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.01)
            cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if (r % 2) else zebra
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(data[r][c])
            run.font.size = Pt(header_size if r == 0 else size)
            run.font.bold = (r == 0) or (c == 0)
            run.font.name = "Calibri"
            run.font.color.rgb = header_color if r == 0 else DARK_TEXT
    return tbl


# ============================================================================
# SLIDE 1 - TITLE
# ============================================================================
def slide1():
    s = add_slide()
    rect(s, 0, 0, 13.333, 7.5, fill=DARK_BLUE, line=None)
    # decorative side band
    rect(s, 0, 0, 0.35, 7.5, fill=GREEN, line=None)
    rect(s, 0, 0, 13.333, 1.15, fill=MID_BLUE, line=None)
    rect(s, 0, 1.15, 13.333, 0.06, fill=GREEN, line=None)

    textbox(s, 0.6, 0.18, 12.2, 0.5, ["SMART INDIA HACKATHON 2026"], size=22,
            color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 0.6, 0.66, 12.2, 0.4,
            ["Ministry of Earth Sciences (MoES)  |  India Meteorological Department (IMD)"],
            size=12, color=LIGHT_BLUE, anchor=MSO_ANCHOR.MIDDLE)

    # PS id + category strip
    badge(s, 0.6, 1.5, 2.6, 0.5, "PS ID: SIH26068", fill=GREEN, size=13)
    badge(s, 3.35, 1.5, 3.0, 0.5, "Theme: Disaster Mgmt", fill=WHITE, color=DARK_BLUE, size=12)
    badge(s, 6.5, 1.5, 2.7, 0.5, "Category: Software", fill=WHITE, color=DARK_BLUE, size=12)
    badge(s, 9.35, 1.5, 3.35, 0.5, "Language: 22 Indic + EN", fill=ORANGE, size=11)

    # Main title
    textbox(s, 0.7, 2.35, 11.9, 1.6, [
        {"text": "WeatherGPT", "size": 54, "bold": True, "color": WHITE,
         "align": PP_ALIGN.CENTER, "space_after": 4},
        {"text": "Conversational AI for Weather Forecasting, Alerts, and Climate Information",
         "size": 22, "bold": True, "color": RGBColor(0x9F, 0xD8, 0xA8),
         "align": PP_ALIGN.CENTER},
    ], anchor=MSO_ANCHOR.MIDDLE)

    # tagline box
    rect(s, 1.8, 4.1, 9.73, 0.62, fill=MID_BLUE, line=GREEN, line_w=1.25,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, 1.9, 4.1, 9.53, 0.62,
            ["\"One conversation away from every weather answer - in every Indian language, on any device.\""],
            size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE)

    # Team info panel
    rect(s, 1.8, 5.05, 9.73, 1.55, fill=WHITE, line=GREEN, line_w=1.0,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, 1.8, 5.05, 9.73, 0.34, fill=DARK_BLUE, line=None)
    textbox(s, 1.9, 5.05, 9.53, 0.34, ["TEAM DETAILS"], size=12, color=WHITE,
            bold=True, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    textbox(s, 2.1, 5.5, 4.6, 1.0, [
        {"text": "Team Name:  [Team Name]", "size": 13, "bold": True, "color": DARK_TEXT},
        {"text": "Team ID:  [Team ID]", "size": 13, "bold": True, "color": DARK_TEXT},
    ], anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 6.9, 5.5, 4.5, 1.0, [
        {"text": "Organization: MoES / IMD", "size": 11, "color": SLATE},
        {"text": "PS Category: Software", "size": 11, "color": SLATE},
        {"text": "Theme: Disaster Management", "size": 11, "color": SLATE},
    ], anchor=MSO_ANCHOR.MIDDLE)

    textbox(s, 0.6, 6.95, 12.2, 0.4,
            ["Buildable today on confirmed-open sources: WIS2.0 MQTT  \u2022  SACHET CAP  \u2022  Open-Meteo  \u2022  GFS/ECMWF  \u2022  data.gov.in  \u2022  NASA POWER"],
            size=10, color=RGBColor(0x9F, 0xD8, 0xA8), align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE)


# ============================================================================
# SLIDE 2 - PROBLEM / SOLUTION / ARCHITECTURE
# ============================================================================
def slide2():
    s = add_slide()
    title_bar(s, "Problem, Proposed Solution & System Architecture")

    # ---- LEFT COLUMN ----
    lx, lw = 0.2, 5.2
    panel(s, lx, 0.82, lw, 1.95, "PROBLEM  (EXISTING GAPS)", [
        {"text": "Weather delivered as static bulletins & technical dashboards users must decode.", "bullet": True, "size": 9},
        {"text": "IMD JSON APIs gated: current_wx_api.php / cityweather.php = HTTP 401 \"IP needs whitelisting\" (probed live).", "bullet": True, "size": 9, "color": RED},
        {"text": "Existing apps: single-source, English/Hindi-only, passive - no geo-targeted last-mile alerts.", "bullet": True, "size": 9},
        {"text": "Farmers/fishermen/low-literacy rural users underserved - no voice-first, dialect-aware access.", "bullet": True, "size": 9},
        {"text": "No decision support - users get raw numbers, not \"postpone the spray / don't go to sea\".", "bullet": True, "size": 9},
    ], title_fill=RED, body_size=9)

    panel(s, lx, 2.85, lw, 1.95, "PROPOSED SOLUTION", [
        {"text": "Agentic conversational AI - answers weather/alert/climate queries in 22 Indian languages, by voice or text, on low-end phone or PWA.", "bullet": True, "size": 9},
        {"text": "Routes around barriers: reads IMD data via open WMO WIS2.0 MQTT + live SACHET CAP feed, not the blocked direct APIs.", "bullet": True, "size": 9, "color": GREEN},
        {"text": "Proactive, geo-targeted alerts via real CAP 1.2 polygons + LGD district codes.", "bullet": True, "size": 9},
        {"text": "Source-cited, tool-calling LLM - every number fetched live, zero hallucinated weather.", "bullet": True, "size": 9},
    ], title_fill=GREEN, body_size=9)

    panel(s, lx, 4.88, lw, 2.4, "OUR UNIQUE VALUE PROPOSITION", [
        {"text": "Buildable TODAY on confirmed-open sources (WIS2.0 + SACHET + Open-Meteo + GFS + data.gov.in + NASA POWER) - no paywall, no waiting on allow-listing.", "bullet": True, "size": 9, "bold": True, "color": DARK_BLUE},
        {"text": "One CAP pipeline covers IMD + INCOIS + CWC + all SDMAs at once.", "bullet": True, "size": 9},
        {"text": "India-first, offline-aware, self-hostable (AI4Bharat + Llama) for government deployment.", "bullet": True, "size": 9},
        {"text": "WIS2.0 GDC probe: 201 IMD datasets published (CAP alerts, INSAT, SYNOP/TEMP, nowcasts) - anonymous everyone:everyone.", "bullet": True, "size": 9, "color": GREEN},
    ], title_fill=DARK_BLUE, accent=GREEN, body_size=9)

    # ---- RIGHT COLUMN: ARCHITECTURE ----
    ax = 5.55
    aw = 7.6
    rect(s, ax, 0.82, aw, 6.46, fill=LIGHT_GRAY, line=MID_GRAY, line_w=1.0)
    rect(s, ax, 0.82, aw, 0.3, fill=MID_BLUE, line=None)
    textbox(s, ax + 0.05, 0.82, aw - 0.1, 0.3, ["END-TO-END ARCHITECTURE  (data flows bottom -> top; user <-> LLM)"],
            size=10, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    cx = ax + 0.15
    cw = aw - 0.3
    # layer heights
    y = 1.22
    # 1 USER ACCESS
    flow_box(s, cx, y, cw, 0.5, [
        {"text": "USER ACCESS: Login -> Voice / Touch / App / PWA / Web (multilingual)", "size": 9, "bold": True}],
        fill=DARK_BLUE, line=DARK_BLUE, title=None)
    for b in s.shapes:
        pass
    # recolor text white for the dark box
    _white_last(s)

    y2 = 1.9
    flow_box(s, cx, y2, cw, 0.62, [
        {"text": "MULTILINGUAL + VOICE LAYER", "bold": True, "color": DARK_BLUE, "size": 9},
        {"text": "IndicWhisper ASR  ->  IndicTrans2 MT  ->  (LLM)  ...  Indic-TTS out", "size": 8}],
        fill=LIGHT_GREEN, line=GREEN)

    y3 = 2.66
    flow_box(s, cx, y3, cw, 0.9, [
        {"text": "LLM ORCHESTRATION (agent)  -  Gemini / Llama + LangChain", "bold": True, "color": WHITE, "size": 9},
        {"text": "NLU intent+entities -> TOOL-CALLING: get_forecast / get_alerts / get_history /", "size": 8, "color": WHITE},
        {"text": "get_agri / get_marine  ->  RAG grounding  ->  source-cited answer composer", "size": 8, "color": WHITE}],
        fill=MID_BLUE, line=DARK_BLUE)

    y4 = 3.7
    flow_box(s, cx, y4, cw, 0.72, [
        {"text": "NORMALISED DATA STORE", "bold": True, "color": DARK_BLUE, "size": 9},
        {"text": "PostGIS (polygons/LGD) | TimescaleDB (obs/forecast) | MongoDB (CAP) | pgvector (RAG) | Redis (cache)", "size": 8}],
        fill=WHITE, line=DARK_BLUE)

    y5 = 4.56
    flow_box(s, cx, y5, cw, 0.9, [
        {"text": "DATA INGESTION LAYER  (FastAPI workers + Kafka + Airflow)", "bold": True, "color": DARK_BLUE, "size": 9},
        {"text": "WIS2.0 MQTT subscriber | SACHET CAP poller |", "size": 8},
        {"text": "REST pollers (Open-Meteo, data.gov.in, NASA POWER) | GFS/GRIB (Herbie+cfgrib+xarray)", "size": 8}],
        fill=LIGHT_BLUE, line=MID_BLUE)

    y6 = 5.6
    # data sources row - 3 mini badges
    textbox(s, cx, y6, cw, 0.22, ["DATA SOURCES  (access status probed live)"], size=9,
            bold=True, color=DARK_BLUE)
    bw = (cw - 0.3) / 3
    src = [
        ("IMD via WIS2.0\n201 datasets, CAP/INSAT/obs", GREEN),
        ("SACHET CAP\nlive CAP 1.2 (IMD/INCOIS/CWC)", GREEN),
        ("Open-Meteo\nforecast+ERA5+marine (no key)", MID_BLUE),
    ]
    for i, (t, col) in enumerate(src):
        flow_box(s, cx + i * (bw + 0.15), y6 + 0.24, bw, 0.55,
                 [{"text": t.replace("\n", "  \u2013  "), "size": 7.5, "color": WHITE, "bold": True}],
                 fill=col, line=col)
    src2 = [
        ("GFS / ECMWF Open Data - raw GRIB2", MID_BLUE),
        ("data.gov.in - rainfall/normals (free key)", MID_BLUE),
        ("INCOIS / Bhuvan / NASA POWER", SLATE),
    ]
    for i, (t, col) in enumerate(src2):
        flow_box(s, cx + i * (bw + 0.15), y6 + 0.83, bw, 0.42,
                 [{"text": t, "size": 7.5, "color": WHITE, "bold": True}],
                 fill=col, line=col)

    # NOT-USED note
    textbox(s, cx, y6 + 1.28, cw, 0.22,
            [{"text": "IMD direct JSON API = HTTP 401 (IP allow-list) -> NOT on the live path.", "size": 7.5, "color": RED, "bold": True}])

    # arrows (bottom-up flow)
    xa = ax + aw / 2
    arrow(s, xa, y6, xa, y5 + 0.9)      # sources -> ingestion
    arrow(s, xa, y5, xa, y4 + 0.72)     # ingestion -> store
    arrow(s, xa, y4, xa, y3 + 0.9)      # store -> LLM
    # user <-> voice <-> LLM (down)
    arrow(s, xa, y + 0.5, xa, y2, color=GREEN)      # user -> voice
    arrow(s, xa, y2 + 0.62, xa, y3, color=GREEN)    # voice -> LLM


def _white_last(slide):
    """Force the most recently added shape's text runs to white."""
    sp = slide.shapes[-1]
    if sp.has_text_frame:
        for p in sp.text_frame.paragraphs:
            for r in p.runs:
                r.font.color.rgb = WHITE


# ============================================================================
# SLIDE 3 - TECHNICAL APPROACH
# ============================================================================
def slide3():
    s = add_slide()
    title_bar(s, "Technical Approach - How WeatherGPT Works")

    # Interaction modes row
    textbox(s, 0.2, 0.75, 4.5, 0.25, ["HOW DO YOU WANT TO INTERACT?"], size=11,
            bold=True, color=DARK_BLUE)
    modes = [("VOICE", "speak in your language\n(low-literacy / rural)", GREEN),
             ("APP / PWA", "chat UI + offline cache", MID_BLUE),
             ("WEB", "browser + push alerts", ORANGE)]
    for i, (t, d, col) in enumerate(modes):
        x = 0.2 + i * 1.55
        flow_box(s, x, 1.02, 1.45, 0.62,
                 [{"text": t, "bold": True, "color": WHITE, "size": 10},
                  {"text": d.replace("\n", " "), "size": 7, "color": WHITE}],
                 fill=col, line=col)

    # Pipeline heading
    textbox(s, 5.2, 0.75, 8.0, 0.25, ["STEP-BY-STEP PROCESSING PIPELINE"], size=11,
            bold=True, color=DARK_BLUE)

    # Pipeline flow - two rows of boxes with arrows
    steps_r1 = [
        ("1. Query", "voice/text\n22 langs", LIGHT_GREEN, GREEN),
        ("2. ASR", "IndicWhisper\n/Whisper", LIGHT_BLUE, MID_BLUE),
        ("3. Translate", "IndicTrans2\n/Bhashini", LIGHT_BLUE, MID_BLUE),
        ("4. NLU", "intent +\nentities", LIGHT_BLUE, MID_BLUE),
    ]
    y1 = 1.05
    bw, bh = 1.85, 0.72
    xs = 5.2
    for i, (t, d, fc, lc) in enumerate(steps_r1):
        x = xs + i * (bw + 0.13)
        flow_box(s, x, y1, bw, bh,
                 [{"text": t, "bold": True, "color": lc, "size": 9},
                  {"text": d.replace("\n", " "), "size": 7.5}],
                 fill=fc, line=lc)
        if i < len(steps_r1) - 1:
            arrow(s, x + bw, y1 + bh / 2, x + bw + 0.13, y1 + bh / 2)

    # step 5 tool-calling (wide box)
    y2 = 2.0
    tc = rect(s, 5.2, y2, 7.9, 0.72, fill=DARK_BLUE, line=DARK_BLUE,
              shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, 5.3, y2, 7.7, 0.72, [
        {"text": "5. AGENTIC TOOL-CALLING  (the LLM invokes live tools - no static answers)",
         "bold": True, "color": WHITE, "size": 9},
        {"text": "get_current() get_forecast() get_history() get_marine() get_air_quality() get_flood() get_active_alerts() get_agri_advisory() get_climate_trend()",
         "size": 7.5, "color": RGBColor(0x9F, 0xD8, 0xA8)},
    ], anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, 9.1, y1 + bh, 9.1, y2)

    # step 6 data sources (4 boxes)
    y3 = 2.92
    textbox(s, 5.2, y3 - 0.02, 7.9, 0.22, ["6. DATA SOURCE INTEGRATION (tools fetch from):"],
            size=9, bold=True, color=DARK_BLUE)
    dsrc = [
        ("WIS2.0 MQTT", "IMD CAP + INSAT + obs + nowcasts (in-imd)", GREEN),
        ("SACHET CAP", "live CAP 1.2 (IMD/INCOIS/CWC/SDMA)", GREEN),
        ("Open-Meteo", "forecast+ERA5+marine+flood (no key)", MID_BLUE),
        ("GFS / ECMWF", "raw GRIB2 hyperlocal microservice", MID_BLUE),
    ]
    dw = 1.9
    for i, (t, d, col) in enumerate(dsrc):
        x = 5.2 + i * (dw + 0.08)
        flow_box(s, x, y3 + 0.22, dw, 0.68,
                 [{"text": t, "bold": True, "color": WHITE, "size": 8.5},
                  {"text": d, "size": 7, "color": WHITE}],
                 fill=col, line=col)

    # steps 7-9 row
    y4 = 4.0
    steps_r3 = [
        ("7. RAG grounding", "historical/climate/CAP vector store", LIGHT_BLUE, MID_BLUE),
        ("8. Answer composer", "plain-language, SOURCE-CITED, persona-tuned", LIGHT_GREEN, GREEN),
        ("9. Translate + TTS", "Indic-TTS -> WebSocket / push", LIGHT_BLUE, MID_BLUE),
    ]
    sw3 = 2.55
    for i, (t, d, fc, lc) in enumerate(steps_r3):
        x = 5.2 + i * (sw3 + 0.13)
        flow_box(s, x, y4, sw3, 0.66,
                 [{"text": t, "bold": True, "color": lc, "size": 8.5},
                  {"text": d, "size": 7.5}],
                 fill=fc, line=lc)
        if i < len(steps_r3) - 1:
            arrow(s, x + sw3, y4 + 0.33, x + sw3 + 0.13, y4 + 0.33)

    # proactive alert branch
    y5 = 4.8
    pa = rect(s, 5.2, y5, 7.9, 0.5, fill=RED, line=RED, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    textbox(s, 5.3, y5, 7.7, 0.5, [
        {"text": "10. PROACTIVE ALERT BRANCH:  new CAP -> parse -> PostGIS geo-match (point-in-polygon / LGD code) -> localise -> geo-targeted push",
         "size": 8, "bold": True, "color": WHITE}], anchor=MSO_ANCHOR.MIDDLE)

    # LEFT lower - key innovation callouts under interaction modes
    panel(s, 0.2, 1.8, 4.7, 3.5, "WHY IT'S DIFFERENT (KEY INNOVATIONS)", [
        {"text": "Agentic tool-use over live IMD+GFS data, NOT a static chatbot.", "bullet": True, "size": 8.5},
        {"text": "CAP-driven proactive, geo-targeted alerts (real polygon + LGD code captured).", "bullet": True, "size": 8.5},
        {"text": "RAG over historical/climate archives (ERA5 back to 1940, data.gov.in).", "bullet": True, "size": 8.5},
        {"text": "Per-persona decision support (farmer/fisher/pilot/collector).", "bullet": True, "size": 8.5},
        {"text": "Offline + low-bandwidth voice for rural users (self-hosted Indic models).", "bullet": True, "size": 8.5},
        {"text": "Source-cited answers reduce hallucination; verbatim CAP for life-safety.", "bullet": True, "size": 8.5},
        {"text": "Standards-based: WIS2.0 MQTT + CAP + OGC - interoperable with WMO & SACHET.", "bullet": True, "size": 8.5},
    ], title_fill=GREEN, accent=GREEN, body_size=8.5)

    # TECH STACK badge row (bottom, full width)
    ty = 5.5
    rect(s, 0.2, ty, 12.93, 1.85, fill=LIGHT_GRAY, line=MID_GRAY, line_w=1.0)
    rect(s, 0.2, ty, 12.93, 0.3, fill=DARK_BLUE, line=None)
    textbox(s, 0.3, ty, 12.7, 0.3, ["TECH STACK"], size=11, color=WHITE, bold=True,
            anchor=MSO_ANCHOR.MIDDLE)
    stack_rows = [
        [("React Native", MID_BLUE), ("Flutter", MID_BLUE), ("PWA", MID_BLUE),
         ("IndicWhisper", GREEN), ("Indic-TTS", GREEN), ("IndicTrans2", GREEN),
         ("Bhashini", GREEN), ("Whisper", GREEN), ("Gemini", ORANGE), ("Llama / Ollama", ORANGE)],
        [("llama.cpp", ORANGE), ("LangChain", ORANGE), ("Python / FastAPI", DARK_BLUE),
         ("Node.js WS", DARK_BLUE), ("Kafka", SLATE), ("Airflow", SLATE),
         ("paho-mqtt", SLATE), ("Herbie", SLATE), ("cfgrib", SLATE), ("xarray / ecCodes", SLATE)],
        [("PostGIS", MID_BLUE), ("TimescaleDB", MID_BLUE), ("Redis", MID_BLUE),
         ("MongoDB", MID_BLUE), ("pgvector", MID_BLUE), ("GDAL / Rasterio", SLATE),
         ("Leaflet / Mapbox", SLATE), ("cap2geojson", SLATE), ("Docker / K8s", DARK_BLUE),
         ("Prometheus / Grafana / ELK", DARK_BLUE)],
    ]
    bx0, byh = 0.3, 0.42
    for ri, row in enumerate(stack_rows):
        y = ty + 0.36 + ri * 0.46
        n = len(row)
        bwd = (12.73 - (n - 1) * 0.06) / n
        for ci, (t, col) in enumerate(row):
            badge(s, bx0 + ci * (bwd + 0.06), y, bwd, byh, t, fill=col, color=WHITE, size=7.5)


# ============================================================================
# SLIDE 4 - FEASIBILITY AND VIABILITY
# ============================================================================
def slide4():
    s = add_slide()
    title_bar(s, "Feasibility & Viability")

    lx, lw = 0.2, 6.4
    rx = 6.75
    rw = 6.4

    # FEASIBILITY
    panel(s, lx, 0.8, lw, 2.75, "FEASIBILITY", [
        {"text": "Technical: primary sources probed live & open - WIS2.0 GDC = 201 IMD datasets; SACHET CAP RSS + CAP 1.2 XML HTTP 200; Open-Meteo/GFS/NASA POWER HTTP 200. Mature OSS: LangChain, xarray, cfgrib, Herbie, AI4Bharat.", "bullet": True, "size": 8.5},
        {"text": "Data Safety: authoritative feeds only; tool-calling not model recall; source-cited answers; official CAP wording verbatim for life-safety.", "bullet": True, "size": 8.5},
        {"text": "Innovation: agentic tool-use + CAP-driven geo-targeted alerts + RAG over climate archives.", "bullet": True, "size": 8.5},
        {"text": "Operational: MVP needs ZERO credentials (open sources); degrades gracefully offline; multichannel app/voice/push.", "bullet": True, "size": 8.5},
        {"text": "Economic: no paywalls - free open data + self-hostable models keep per-query cost near zero at scale.", "bullet": True, "size": 8.5},
    ], title_fill=DARK_BLUE, accent=GREEN, body_size=8.5)

    make_table(s, lx, 3.72, lw, 3.5, [
        ["TECHNICAL CHALLENGE (RISK)", "MITIGATION"],
        ["IMD allow-listing delayed (HTTP 401)", "Ship on WIS2.0 + SACHET now; add direct API later"],
        ["Single Global Broker down", "Subscribe to 4 brokers (CMA/MF/INMET/NOAA) + SACHET RSS"],
        ["LLM hallucination", "Tool-calling only, source citations, guardrails, verbatim CAP"],
        ["Indic ASR/TTS dialect quality", "IndicWhisper primary, Whisper fallback, text channel"],
        ["Severe-weather load spike", "K8s auto-scale + Redis hot-cache + precomputed payloads"],
        ["Rural low-bandwidth", "Offline cache + lightweight payloads + cell-broadcast echo"],
    ], col_widths=[2.7, 3.7], size=8, header_size=8.5)
    textbox(s, lx, 3.5, lw, 0.22, ["TECHNICAL CHALLENGES  -  Risks & Mitigations"],
            size=10, bold=True, color=RED)

    # VIABILITY
    panel(s, rx, 0.8, rw, 2.95, "VIABILITY", [
        {"text": "Market: over a hundred million farmers, coastal fisher communities, aviation/transport, disaster agencies, general public - national-scale user base.", "bullet": True, "size": 8.5},
        {"text": "Policy & Ecosystem: aligned with MoES/IMD mandate, Digital India, Aatmanirbhar Bharat, WMO WIS2.0, NDMA SACHET; WMO-interoperable.", "bullet": True, "size": 8.5},
        {"text": "Revenue & Sustainability: public-good core (free) + premium tiers (aviation/agri APIs, analytics dashboards, SLA).", "bullet": True, "size": 8.5},
        {"text": "Investment & ROI: low capex (open data + open models); ROI = lives/livelihoods saved + reduced disaster losses.", "bullet": True, "size": 8.5},
        {"text": "Scalability & Adoption: microservices + K8s auto-scale; standards-based CAP/WIS2.0 eases institutional adoption; multilingual voice drives grassroots reach.", "bullet": True, "size": 8.5},
    ], title_fill=GREEN, accent=DARK_BLUE, body_size=8.5)

    make_table(s, rx, 3.92, rw, 3.3, [
        ["BUSINESS / USER CHALLENGE", "MITIGATION"],
        ["Institutional MoU / IMD allow-listing", "Not on critical path; open feeds cover the MVP"],
        ["User trust in AI weather answers", "Transparent source citations; defer to official cell broadcast"],
        ["Rural device / connectivity limits", "Low-end-phone app + offline mode + voice"],
        ["Sustaining ops cost", "Self-hosted models + caching + premium tiers subsidise core"],
    ], col_widths=[2.7, 3.7], size=8, header_size=8.5)
    textbox(s, rx, 3.7, rw, 0.22, ["BUSINESS / USER CHALLENGES  -  Risks & Mitigations"],
            size=10, bold=True, color=DARK_BLUE)


# ============================================================================
# SLIDE 5 - IMPACTS AND BENEFITS
# ============================================================================
def slide5():
    s = add_slide()
    title_bar(s, "Impact & Benefits")

    lx, lw = 0.2, 6.5
    rx = 6.85
    rw = 6.3

    panel(s, lx, 0.8, lw, 2.35, "IMPACT", [
        {"text": "Lives saved: proactive geo-targeted CAP alerts (cyclone/flood/tsunami/thunderstorm) reach exactly the affected polygon, in the user's language.", "bullet": True, "size": 8.5, "color": RED, "bold": True},
        {"text": "Farmer advisories: spray/sowing/irrigation guidance (Open-Meteo soil-moisture + NASA POWER ET) cuts crop loss & input waste.", "bullet": True, "size": 8.5},
        {"text": "Fisherman safety: INCOIS high-wave/PFZ via CAP + Open-Meteo marine answers \"is it safe to go to sea today\".", "bullet": True, "size": 8.5},
        {"text": "Accessibility: voice-first, 22 languages, low-literacy & offline support - reaches the underserved last mile.", "bullet": True, "size": 8.5},
        {"text": "Social & Governance: decision-support for collectors/disaster agencies; open, standards-based, in-country deployable.", "bullet": True, "size": 8.5},
    ], title_fill=DARK_BLUE, accent=GREEN, body_size=8.5)

    textbox(s, lx, 3.25, lw, 0.22, ["COMPARISON: Features vs Existing vs WeatherGPT"],
            size=10, bold=True, color=DARK_BLUE)
    make_table(s, lx, 3.48, lw, 3.75, [
        ["Feature", "Existing Weather Apps", "WeatherGPT"],
        ["Interface", "Static maps / forms", "Conversational NLU, voice + text"],
        ["Languages", "English / Hindi", "22 Indian languages, dialect-aware"],
        ["Data sourcing", "Single API, often blocked", "WIS2.0 + SACHET + Open-Meteo + GFS (open)"],
        ["Alerts", "Generic broadcast", "CAP-driven geo-targeted (polygon + LGD)"],
        ["Trust", "Opaque", "Source-cited, no hallucination"],
        ["Advisories", "Raw numbers", "Persona decision-support"],
        ["Offline / rural", "Limited", "Offline cache + voice + low-bandwidth"],
    ], col_widths=[1.5, 2.4, 2.6], size=8, header_size=8.5)

    # RIGHT - 3 modes
    textbox(s, rx, 0.8, rw, 0.25, ["HOW WEATHERGPT WORKS - 3 MODES"], size=12,
            bold=True, color=DARK_BLUE)
    modes = [
        ("MODE 1 - Conversational Query", GREEN, [
            "Ask (voice/text) -> ASR+MT -> NLU -> tool-call live data -> source-cited answer -> TTS.",
            "Time: <3-5s   |   Success: ~95% intent",
            "Best for: everyday users, farmers, planners"]),
        ("MODE 2 - Proactive Alert Push", RED, [
            "WIS2.0/SACHET new CAP -> parse -> PostGIS geo-match -> localise -> push.",
            "Time: seconds from issuance   |   Success: exact polygon targeting",
            "Best for: cyclone / flood / tsunami life-safety"]),
        ("MODE 3 - Offline / Voice Mode", MID_BLUE, [
            "Cached last forecast + active alerts; on-device Indic ASR/TTS; SMS/cell-broadcast echo.",
            "Time: instant (cached)   |   Success: works with no/low connectivity",
            "Best for: rural, coastal, low-literacy users"]),
    ]
    my = 1.12
    for t, col, body in modes:
        rect(s, rx, my, rw, 1.95, fill=WHITE, line=col, line_w=1.25,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        rect(s, rx, my, rw, 0.32, fill=col, line=None)
        textbox(s, rx + 0.08, my, rw - 0.16, 0.32, [t], size=10, color=WHITE,
                bold=True, anchor=MSO_ANCHOR.MIDDLE)
        lines = [{"text": body[0], "size": 8.5, "color": DARK_TEXT},
                 {"text": body[1], "size": 8.5, "bold": True, "color": col},
                 {"text": body[2], "size": 8.5, "italic": True, "color": SLATE}]
        textbox(s, rx + 0.12, my + 0.36, rw - 0.24, 1.5, lines, size=8.5)
        my += 2.05


# ============================================================================
# SLIDE 6 - RESEARCH AND REFERENCES
# ============================================================================
def slide6():
    s = add_slide()
    title_bar(s, "Research & References")

    lx, lw = 0.2, 7.0
    rx = 7.35
    rw = 5.8

    panel(s, lx, 0.8, lw, 3.15, "RESEARCH REFERENCES  (probed live)", [
        {"text": "IMD Mausam - mausam.imd.gov.in (portal 200; JSON API 401 IP allow-list).", "bullet": True, "size": 8.5},
        {"text": "SACHET CAP feed - sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml (live CAP 1.2, real Purulia alert captured).", "bullet": True, "size": 8.5, "color": GREEN},
        {"text": "WMO WIS2.0 GDC - wis2-gdc.weather.gc.ca (in-imd = 201 datasets; topic cache/a/wis2/in-imd/data/core/weather/advisories-warnings).", "bullet": True, "size": 8.5, "color": GREEN},
        {"text": "Open-Meteo - open-meteo.com (HTTP 200, no key; forecast + ERA5 + marine + flood).", "bullet": True, "size": 8.5},
        {"text": "NOAA GFS (AWS noaa-gfs-bdp-pds) ; ECMWF Open Data - data.ecmwf.int/forecasts.", "bullet": True, "size": 8.5},
        {"text": "data.gov.in - api.data.gov.in (free key, IMD rainfall/normals) ; NASA POWER - power.larc.nasa.gov.", "bullet": True, "size": 8.5},
        {"text": "AI4Bharat - IndicTrans2 / IndicWhisper (vistaar) / Indic-TTS ; Bhashini - bhashini.gov.in.", "bullet": True, "size": 8.5},
        {"text": "Tooling (GitHub-verified): LangChain, Ollama, llama.cpp, Herbie, cfgrib, xarray, WMO cap2geojson.", "bullet": True, "size": 8.5},
    ], title_fill=DARK_BLUE, accent=GREEN, body_size=8.5)

    textbox(s, lx, 4.0, lw, 0.22, ["SOLUTIONS ALREADY EXIST"], size=10, bold=True, color=DARK_BLUE)
    make_table(s, lx, 4.22, lw, 1.7, [
        ["App", "Coverage", "Limitation"],
        ["IMD Mausam / app", "Official India", "Static, technical, no conversation"],
        ["AccuWeather / Windy", "Global", "English-centric, single-source, no CAP geo-targeting"],
        ["Generic weather bots", "Chat UI", "Static single-API wrappers, hallucinate, no Indian alerts"],
    ], col_widths=[1.9, 1.6, 3.5], size=8, header_size=8.5)

    panel(s, lx, 6.05, lw, 1.25, "OUR SOLUTION STANDS OUT", [
        {"text": "Only agentic, SOURCE-CITED assistant over IMD (via WIS2.0) + SACHET CAP - bypasses the IMD API barrier.", "bullet": True, "size": 8.5},
        {"text": "22-language voice-first access + CAP-driven geo-targeted proactive alerts.", "bullet": True, "size": 8.5},
        {"text": "Buildable today on open sources, self-hostable, standards-based (WIS2.0 / CAP / OGC).", "bullet": True, "size": 8.5},
    ], title_fill=GREEN, accent=DARK_BLUE, body_size=8.5)

    # RIGHT: project resources + key finding callout
    panel(s, rx, 0.8, rw, 2.5, "PROJECT RESOURCES", [
        {"text": "Live Demo:  [link]", "bullet": True, "size": 10, "bold": True},
        {"text": "GitHub Repo:  [link]", "bullet": True, "size": 10, "bold": True},
        {"text": "Pitch Deck:  [link]", "bullet": True, "size": 10, "bold": True},
        {"text": "Architecture Docs: architecture_and_innovation.md", "bullet": True, "size": 9},
        {"text": "Research set: 7 markdown files with live-probed HTTP statuses.", "bullet": True, "size": 9},
    ], title_fill=DARK_BLUE, accent=GREEN, body_size=9)

    # Key finding highlight box
    rect(s, rx, 3.45, rw, 3.85, fill=LIGHT_GREEN, line=GREEN, line_w=1.25,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, rx, 3.45, rw, 0.34, fill=GREEN, line=None)
    textbox(s, rx + 0.08, 3.45, rw - 0.16, 0.34, ["KEY FINDING - THE BREAKTHROUGH"],
            size=11, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, rx + 0.15, 3.9, rw - 0.3, 3.3, [
        {"text": "IMD's direct web APIs are IP allow-listed (HTTP 401) - BUT IMD publishes 201 datasets, including official CAP alerts, to the WMO WIS2.0 network via public MQTT Global Brokers (anonymous everyone:everyone).", "size": 9.5, "color": DARK_TEXT},
        {"text": "", "size": 4},
        {"text": "This bypasses the barrier entirely.", "size": 10, "bold": True, "color": GREEN},
        {"text": "", "size": 4},
        {"text": "Combined with the live, open SACHET CAP feed (a real CAP 1.2 alert was captured), WeatherGPT can be built end-to-end TODAY on confirmed-open sources - no paywall, no waiting on institutional access.", "size": 9.5, "color": DARK_TEXT},
        {"text": "", "size": 4},
        {"text": "WIS2.0 + SACHET + Open-Meteo + GFS + data.gov.in + NASA POWER", "size": 9, "bold": True, "color": DARK_BLUE, "align": PP_ALIGN.CENTER},
    ], size=9.5)


# ----------------------------------------------------------------------------
# Build
# ----------------------------------------------------------------------------
def main():
    slide1()
    slide2()
    slide3()
    slide4()
    slide5()
    slide6()
    out = "weathergpt_presentation.pptx"
    prs.save(out)
    print("Saved", out, "with", len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    main()
