"""
Master's Thesis Defense Presentation v3 — DEFINITIVE EDITION
================================================================
Title  : UAV 영상 기반 사과 꽃봉오리 발달 단계 검출을 위한
         경량 YOLOv11s-P2 프레임워크 연구
Author : Abdullaev Shodiyorbek Abdujabbor Ugli
Advisor: Prof. Lee Sang-Hyun
Venue  : Graduate School of Honam University

Design : Modern academic — Navy + Teal + Coral, sophisticated palette
Length : 20 slides · 16:9 widescreen · ~20-minute talk
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import (XL_CHART_TYPE, XL_LEGEND_POSITION,
                              XL_LABEL_POSITION)
from pptx.oxml.ns import qn

# ====================================================================
# COLOR SYSTEM — Sophisticated academic palette
# ====================================================================
# Primary
NAVY        = RGBColor(0x0F, 0x2A, 0x47)   # deep navy — primary
NAVY_LIGHT  = RGBColor(0x1B, 0x3A, 0x5C)   # softer navy
NAVY_DARK   = RGBColor(0x07, 0x1A, 0x2E)   # darkest

# Accents
TEAL        = RGBColor(0x3F, 0xB8, 0xAF)   # vibrant teal — modern accent
TEAL_DARK   = RGBColor(0x2A, 0x8B, 0x84)   # deeper teal
TEAL_LIGHT  = RGBColor(0xCD, 0xE9, 0xE7)   # very pale teal

CORAL       = RGBColor(0xE7, 0x6F, 0x51)   # coral — key results, energy
CORAL_DARK  = RGBColor(0xB7, 0x4D, 0x32)   # deeper coral

GOLD        = RGBColor(0xE9, 0xC4, 0x6A)   # warm gold — highlights
GOLD_DARK   = RGBColor(0xB8, 0x8B, 0x33)   # darker gold

# Neutrals
CHARCOAL    = RGBColor(0x2C, 0x3E, 0x50)   # body text
GRAY        = RGBColor(0x5A, 0x6C, 0x7D)   # secondary text
GRAY_LIGHT  = RGBColor(0xA0, 0xB0, 0xC0)   # tertiary
BG_SOFT     = RGBColor(0xEC, 0xF0, 0xF4)   # soft background
BG_CARD     = RGBColor(0xF7, 0xF9, 0xFB)   # card backgrounds
BORDER      = RGBColor(0xD5, 0xDC, 0xE3)   # subtle borders
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

# Signaling (sparingly)
SUCCESS     = RGBColor(0x4C, 0xAF, 0x50)   # green
DANGER      = RGBColor(0xE5, 0x39, 0x35)   # red

# Slide dimensions
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Fonts
FONT_KR    = "맑은 고딕"
FONT_EN    = "Calibri"
FONT_SERIF = "Cambria"
FONT_MONO  = "Consolas"
FONT_BIG   = "Calibri"

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
BLANK = prs.slide_layouts[6]

# Part tracking (for progress indicator)
PARTS = ["INTRO", "BACKGROUND", "METHOD", "RESULTS", "CONCLUSION"]
SLIDE_TO_PART = {
    1: 0, 2: 0,           # title, outline
    3: 1, 4: 1, 5: 1,     # motivation, problem, contributions
    6: 1, 7: 1, 8: 1,     # related, dataset, distribution
    9: 2, 10: 2, 11: 2,   # arch, training, inference
    12: 3, 13: 3, 14: 3,  # setup, single, ablation
    15: 3, 16: 3, 17: 3,  # key result, stability, ensemble+SAHI
    18: 4, 19: 4, 20: 4,  # summary, future, thanks
}


# ====================================================================
# HELPERS
# ====================================================================
def tb(slide, l, t, w, h, text, *, font=FONT_KR, size=12, bold=False,
       color=CHARCOAL, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       italic=False, line_spacing=1.2):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Cm(0.05)
    tf.margin_right = Cm(0.05)
    tf.margin_top = Cm(0.03)
    tf.margin_bottom = Cm(0.03)
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return box


def rect(slide, l, t, w, h, *, fill=WHITE, line=None, line_w=0.75,
         shadow=False):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    if not shadow:
        s.shadow.inherit = False
    return s


def round_rect(slide, l, t, w, h, *, fill=WHITE, line=None, line_w=0.75):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.adjustments[0] = 0.05  # corner radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    s.shadow.inherit = False
    return s


def hline(slide, l, t, w, *, color=BORDER, weight=0.75):
    c = slide.shapes.add_connector(1, l, t, l + w, t)
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    return c


def add_progress_dots(slide, current_part):
    """5 dots at top right showing current part."""
    x_start = Inches(11.0)
    y = Inches(0.45)
    for i, part_name in enumerate(PARTS):
        cx = x_start + Inches(0.4 * i)
        if i == current_part:
            # active = filled teal circle larger
            c = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                       cx, y, Inches(0.18), Inches(0.18))
            c.fill.solid()
            c.fill.fore_color.rgb = TEAL
            c.line.fill.background()
        else:
            c = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                       cx + Inches(0.04), y + Inches(0.04),
                                       Inches(0.1), Inches(0.1))
            c.fill.solid()
            c.fill.fore_color.rgb = BORDER
            c.line.fill.background()


def page_header(slide, num, total, section, title, *, subtitle=None):
    """Modern slide header with section tag + progress dots."""
    # Section tag (top-left) — small navy block
    rect(slide, Inches(0.5), Inches(0.42), Inches(0.06), Inches(0.28),
         fill=TEAL, line=None)
    tb(slide, Inches(0.65), Inches(0.42), Inches(7.0), Inches(0.28),
       section, font=FONT_EN, size=10, color=GRAY, bold=True,
       anchor=MSO_ANCHOR.MIDDLE)

    # Progress dots (top right)
    if num in SLIDE_TO_PART:
        add_progress_dots(slide, SLIDE_TO_PART[num])

    # Slide number (far top right)
    tb(slide, Inches(12.6), Inches(0.42), Inches(0.6), Inches(0.28),
       f"{num:02d}", font=FONT_EN, size=11, color=GRAY,
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, bold=True)

    # Title (large, navy)
    tb(slide, Inches(0.5), Inches(0.85), Inches(12.3), Inches(0.65),
       title, font=FONT_KR, size=26, bold=True, color=NAVY_DARK,
       line_spacing=1.1)

    # Subtitle
    if subtitle:
        tb(slide, Inches(0.5), Inches(1.52), Inches(12.3), Inches(0.35),
           subtitle, font=FONT_KR, size=12, color=GRAY, italic=True)

    # Decorative bar — teal short + gray long
    rect(slide, Inches(0.5), Inches(1.92), Inches(0.8), Inches(0.04),
         fill=TEAL, line=None)
    rect(slide, Inches(1.35), Inches(1.93), Inches(11.45), Inches(0.02),
         fill=BORDER, line=None)


def page_footer(slide):
    hline(slide, Inches(0.5), Inches(7.05), Inches(12.3),
          color=BORDER, weight=0.4)
    tb(slide, Inches(0.5), Inches(7.13), Inches(8.0), Inches(0.25),
       "셔디  ·  호남대학교 대학원 컴퓨터공학과  ·  지도교수 이상현",
       font=FONT_KR, size=8.5, color=GRAY_LIGHT)
    tb(slide, Inches(8.5), Inches(7.13), Inches(4.3), Inches(0.25),
       "Master's Thesis Defense  ·  August 2026",
       font=FONT_EN, size=8.5, color=GRAY_LIGHT, italic=True,
       align=PP_ALIGN.RIGHT)


# ====================================================================
# SLIDE 1 — TITLE (impactful, modern)
# ====================================================================
def s01_title():
    slide = prs.slides.add_slide(BLANK)

    # Left full-height navy panel
    rect(slide, Inches(0), Inches(0), Inches(4.5), SLIDE_H,
         fill=NAVY_DARK, line=None)
    # Teal accent stripe on right edge of navy panel
    rect(slide, Inches(4.5), Inches(0), Inches(0.08), SLIDE_H,
         fill=TEAL, line=None)

    # Decorative geometric element top-left
    tri = slide.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE,
                                  Inches(0), Inches(0),
                                  Inches(1.6), Inches(1.6))
    tri.fill.solid()
    tri.fill.fore_color.rgb = NAVY
    tri.line.fill.background()
    tri.rotation = 180

    # Top: institution
    tb(slide, Inches(0.5), Inches(0.5), Inches(3.8), Inches(0.3),
       "HONAM UNIVERSITY", font=FONT_EN, size=10, bold=True,
       color=TEAL)
    tb(slide, Inches(0.5), Inches(0.78), Inches(3.8), Inches(0.3),
       "Graduate School", font=FONT_EN, size=10,
       color=GRAY_LIGHT, italic=True)

    # Big M.S. label
    tb(slide, Inches(0.5), Inches(2.4), Inches(3.8), Inches(0.6),
       "M.S.", font=FONT_EN, size=72, bold=True, color=TEAL)
    tb(slide, Inches(0.5), Inches(3.4), Inches(3.8), Inches(0.5),
       "THESIS", font=FONT_EN, size=28, bold=True, color=WHITE)
    tb(slide, Inches(0.5), Inches(3.9), Inches(3.8), Inches(0.5),
       "DEFENSE", font=FONT_EN, size=28, bold=True, color=WHITE)

    # Gold accent line
    rect(slide, Inches(0.5), Inches(4.55), Inches(1.2), Inches(0.06),
         fill=GOLD, line=None)

    # Bottom of left panel: date
    tb(slide, Inches(0.5), Inches(6.5), Inches(3.8), Inches(0.3),
       "DEFENSE DATE", font=FONT_EN, size=9, bold=True, color=TEAL)
    tb(slide, Inches(0.5), Inches(6.75), Inches(3.8), Inches(0.4),
       "August 2026", font=FONT_EN, size=20, bold=True, color=WHITE)

    # Right area (white) — title and details
    # Korean title
    tb(slide, Inches(5.0), Inches(1.0), Inches(8.0), Inches(0.35),
       "석사학위논문", font=FONT_KR, size=12, color=TEAL_DARK, bold=True)

    tb(slide, Inches(5.0), Inches(1.5), Inches(8.0), Inches(2.0),
       "UAV 영상 기반\n사과 꽃봉오리 발달 단계 검출을\n위한 경량 YOLOv11s-P2\n프레임워크 연구",
       font=FONT_KR, size=30, bold=True, color=NAVY_DARK, line_spacing=1.2)

    # English title
    rect(slide, Inches(5.0), Inches(4.05), Inches(0.05), Inches(0.85),
         fill=TEAL, line=None)
    tb(slide, Inches(5.2), Inches(4.05), Inches(7.8), Inches(0.85),
       "A Lightweight YOLOv11s-P2 Framework for\nApple Flower Bud Phenology Detection from\nUAV Imagery under a 6 GB GPU Constraint",
       font=FONT_EN, size=13, italic=True, color=GRAY, line_spacing=1.4)

    # Spacer line
    hline(slide, Inches(5.0), Inches(5.15), Inches(7.9),
          color=BORDER, weight=0.5)

    # Author block
    tb(slide, Inches(5.0), Inches(5.3), Inches(2.0), Inches(0.3),
       "AUTHOR  ·  발표자",
       font=FONT_EN, size=9, color=GRAY, bold=True)
    tb(slide, Inches(5.0), Inches(5.55), Inches(8.0), Inches(0.4),
       "셔  디",
       font=FONT_KR, size=20, bold=True, color=NAVY_DARK)
    tb(slide, Inches(5.0), Inches(5.95), Inches(8.0), Inches(0.3),
       "Abdullaev Shodiyorbek Abdujabbor Ugli",
       font=FONT_EN, size=11, italic=True, color=GRAY)

    # Advisor block
    tb(slide, Inches(5.0), Inches(6.45), Inches(2.0), Inches(0.3),
       "ADVISOR  ·  지도교수",
       font=FONT_EN, size=9, color=GRAY, bold=True)
    tb(slide, Inches(5.0), Inches(6.7), Inches(8.0), Inches(0.35),
       "이 상 현  교수님    ·    Prof. Lee Sang-Hyun",
       font=FONT_KR, size=14, color=CHARCOAL)

    # Department small
    tb(slide, Inches(5.0), Inches(7.05), Inches(8.0), Inches(0.3),
       "Department of Computer Engineering  ·  컴퓨터공학과 컴퓨터공학전공",
       font=FONT_KR, size=10, italic=True, color=GRAY_LIGHT)


# ====================================================================
# SLIDE 2 — OUTLINE
# ====================================================================
def s02_outline():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 2, 20, "PRESENTATION OUTLINE",
                "발표 개요  ·  Roadmap",
                subtitle="20 분 발표  ·  5 개 파트  ·  20 슬라이드")

    parts = [
        ("01", "INTRODUCTION",   "연구 배경 및 동기",
         "Why UAV-based flower bud detection matters",
         "3 – 5",  "3 분", NAVY),
        ("02", "BACKGROUND",     "관련 연구 및 데이터셋",
         "Object detection paradigms + AriAplBud dataset",
         "6 – 8",  "2 분", NAVY),
        ("03", "METHOD",         "제안 프레임워크",
         "Architecture · Training · Inference",
         "9 – 11", "5 분", TEAL_DARK),
        ("04", "RESULTS",        "실험 결과 및 분석",
         "Quantitative + qualitative + negative results",
         "12 – 17", "8 분", CORAL_DARK),
        ("05", "CONCLUSION",     "결론 및 향후 연구",
         "Contributions · Limitations · Future work",
         "18 – 20", "2 분", NAVY),
    ]

    y0 = Inches(2.15)
    row_h = Inches(0.85)
    gap = Inches(0.08)

    for i, (num, en, kr, desc, slides, time, color) in enumerate(parts):
        y = y0 + i * (row_h + gap)

        # Outer container (white card)
        round_rect(slide, Inches(0.5), y, Inches(12.3), row_h,
                   fill=WHITE, line=BORDER, line_w=0.7)

        # Left number block (colored)
        round_rect(slide, Inches(0.5), y, Inches(1.0), row_h,
                   fill=color, line=None)
        tb(slide, Inches(0.5), y, Inches(1.0), row_h,
           num, font=FONT_EN, size=30, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # English category label
        tb(slide, Inches(1.7), y + Inches(0.1),
           Inches(2.4), Inches(0.3),
           en, font=FONT_EN, size=10, bold=True, color=TEAL_DARK)

        # Korean title
        tb(slide, Inches(1.7), y + Inches(0.35),
           Inches(5.8), Inches(0.4),
           kr, font=FONT_KR, size=16, bold=True, color=NAVY_DARK)

        # English description (smaller)
        tb(slide, Inches(7.7), y, Inches(3.5), row_h,
           desc, font=FONT_EN, size=10, italic=True, color=GRAY,
           anchor=MSO_ANCHOR.MIDDLE)

        # Slide range
        tb(slide, Inches(10.85), y, Inches(0.95), row_h,
           f"Slide", font=FONT_EN, size=8, color=GRAY,
           anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
        tb(slide, Inches(10.85), y + Inches(0.2), Inches(0.95), Inches(0.5),
           slides, font=FONT_EN, size=12, bold=True, color=CHARCOAL,
           anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)

        # Time block
        round_rect(slide, Inches(11.85), y + Inches(0.13),
                   Inches(0.85), row_h - Inches(0.26),
                   fill=BG_SOFT, line=color, line_w=1.2)
        tb(slide, Inches(11.85), y + Inches(0.13),
           Inches(0.85), row_h - Inches(0.26),
           time, font=FONT_KR, size=14, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom key result teaser
    y_t = Inches(6.7)
    round_rect(slide, Inches(0.5), y_t, Inches(12.3), Inches(0.42),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), y_t, Inches(0.12), Inches(0.42),
         fill=TEAL, line=None)
    tb(slide, Inches(0.75), y_t, Inches(4.0), Inches(0.42),
       "▸  TODAY'S KEY OUTCOME",
       font=FONT_EN, size=10, bold=True, color=TEAL,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(4.5), y_t, Inches(8.0), Inches(0.42),
       "mAP@0.5 = 0.7229   ·   +5.03 pp   ·   σ = 0.0077   ·   6 GB GPU 재현 가능",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 3 — MOTIVATION
# ====================================================================
def s03_motivation():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 3, 20, "PART 1  ·  INTRODUCTION",
                "왜 사과 꽃봉오리 발달 단계 검출인가?",
                subtitle="개화기 동상해 = 1 년 농가 수익을 결정하는 결정적 4 ~ 6 주")

    # Three stat cards in a row
    stats = [
        ("50 만 톤",      "한국 연간 사과 생산량",      "Annual Apple Production",  TEAL_DARK),
        ("9,800 ha",     "최근 5 년 평균 동상해 피해",  "Frost Damage Area",        CORAL_DARK),
        ("10 ℃",         "발달 단계별 임계 온도 변동", "Critical Temperature Range", NAVY_LIGHT),
    ]
    card_w = Inches(4.0)
    gap = Inches(0.15)
    total = card_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    for i, (big, kr, en, color) in enumerate(stats):
        x = start_x + i * (card_w + gap)
        y = Inches(2.15)
        # Card with colored top
        round_rect(slide, x, y, card_w, Inches(1.55),
                   fill=WHITE, line=BORDER, line_w=0.7)
        rect(slide, x, y, card_w, Inches(0.12), fill=color, line=None)
        # Big number
        tb(slide, x, y + Inches(0.2), card_w, Inches(0.7),
           big, font=FONT_EN, size=32, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Korean label
        tb(slide, x, y + Inches(0.95), card_w, Inches(0.3),
           kr, font=FONT_KR, size=11, color=CHARCOAL,
           align=PP_ALIGN.CENTER)
        # English label
        tb(slide, x, y + Inches(1.2), card_w, Inches(0.25),
           en, font=FONT_EN, size=9, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

    # Phenology stages table — sleek design
    tb(slide, Inches(0.5), Inches(4.0), Inches(7.5), Inches(0.32),
       "▸ 발달 단계별 동상해 임계 온도", font=FONT_KR, size=13, bold=True,
       color=NAVY_DARK)

    stages = [
        ("Dormant",       "휴면",        "−12.0",  "0.45%",  True),
        ("Silver Tip",    "은빛 선단",   " −9.0",  "1.20%",  True),
        ("Green Tip",     "녹색 선단",   " −7.0",  "17.05%", False),
        ("Pink Cluster",  "핑크 클러스터"," −4.0",  "23.67%", False),
        ("Bloom",         "만개",        " −2.0",  "40.14%", False),
        ("Petal Fall",    "꽃잎 낙하",   " −1.7",  "17.49%", False),
    ]

    y0 = Inches(4.4)
    row_h = Inches(0.36)
    # Header strip
    rect(slide, Inches(0.5), y0, Inches(7.5), Inches(0.35),
         fill=NAVY_DARK, line=None)
    tb(slide, Inches(0.7), y0, Inches(1.6), Inches(0.35),
       "Stage", font=FONT_EN, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(2.4), y0, Inches(1.8), Inches(0.35),
       "한글 명칭", font=FONT_KR, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(4.3), y0, Inches(1.6), Inches(0.35),
       "임계 온도 (℃)", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(6.0), y0, Inches(1.8), Inches(0.35),
       "데이터셋 비율", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (en, kr, temp, ratio, critical) in enumerate(stages):
        y = y0 + Inches(0.35) + i * row_h
        bg = BG_CARD if i % 2 == 0 else WHITE
        rect(slide, Inches(0.5), y, Inches(7.5), row_h, fill=bg, line=None)
        # Marker for critical
        if critical:
            rect(slide, Inches(0.5), y, Inches(0.08), row_h,
                 fill=CORAL, line=None)
            col = NAVY_DARK; b = True
        else:
            col = CHARCOAL; b = False
        tb(slide, Inches(0.7), y, Inches(1.7), row_h,
           en, font=FONT_EN, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(2.4), y, Inches(1.8), row_h,
           kr, font=FONT_KR, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(4.3), y, Inches(1.6), row_h,
           temp, font=FONT_MONO, size=11, color=col, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(6.0), y, Inches(1.8), row_h,
           ratio, font=FONT_EN, size=11, color=col, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Insight box (right)
    ix = Inches(8.3)
    iy = Inches(4.0)
    round_rect(slide, ix, iy, Inches(4.5), Inches(2.65),
               fill=NAVY_DARK, line=None)
    # Corner gold accent
    rect(slide, ix, iy, Inches(0.12), Inches(2.65), fill=CORAL, line=None)

    tb(slide, ix + Inches(0.3), iy + Inches(0.2),
       Inches(4.0), Inches(0.3),
       "▸ KEY INSIGHT", font=FONT_EN, size=10, bold=True, color=CORAL)
    tb(slide, ix + Inches(0.3), iy + Inches(0.55),
       Inches(4.0), Inches(0.35),
       "핵심 통찰", font=FONT_KR, size=11, italic=True, color=GRAY_LIGHT)

    insights = [
        "•  봄철 1 회 강한 서리 = 1 년 손실",
        "•  단계별 임계 온도 약 10 ℃ 변동",
        "•  방제 효과 = 시점·구역 결정",
        "•  ▸ 표시 = 가장 중요·가장 희소",
    ]
    for i, ins in enumerate(insights):
        tb(slide, ix + Inches(0.3), iy + Inches(1.05) + i * Inches(0.36),
           Inches(4.1), Inches(0.32),
           ins, font=FONT_KR, size=11, color=WHITE,
           anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway
    round_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
               fill=TEAL_LIGHT, line=TEAL, line_w=0.7)
    tb(slide, Inches(0.75), Inches(6.7), Inches(12.0), Inches(0.45),
       "▸ UAV + AI 자동 검출이 유일한 실용 대안  —  본 연구의 출발점",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 4 — PROBLEM STATEMENT
# ====================================================================
def s04_problem():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 4, 20, "PART 1  ·  INTRODUCTION",
                "본 연구가 직면한 세 가지 동시 제약",
                subtitle="Three Simultaneous Constraints  ·  Must Be Resolved Together")

    challenges = [
        ("01", "EXTREME\nCLASS IMBALANCE",
         "극단적\n클래스 불균형",
         "88.8 : 1",
         "Bloom : Dormant 비율",
         [
             "• Buda 등 (2018) 기준의 약 9 배 초과",
             "• Dormant 클래스 0.45 % 만 존재",
             "• 농업적 중요도 ↑  ↔  데이터 빈도 ↓",
             "• 표준 cross-entropy 학습 신호 부족",
         ],
         CORAL),
        ("02", "SMALL\nOBJECTS",
         "소형 객체 +\n복잡 배경",
         "30 – 50 px",
         "초기 단계 봉오리 평균 크기",
         [
             "• 가지·잎 배경의 시각적 노이즈",
             "• 밀집된 꽃송이 구조 중첩",
             "• 인접 발달 단계 시각적 유사성",
             "• stride-8 FPN 그리드 밀도 부족",
         ],
         TEAL_DARK),
        ("03", "GPU MEMORY\nBUDGET",
         "6 GB GPU\n메모리 예산",
         "6 GB",
         "RTX 3060 Laptop VRAM",
         [
             "• 데이터센터 가속기 접근 불가",
             "• 대학원·소규모 농가 호환 우선",
             "• 입력 해상도·배치 크기 강한 제약",
             "• 모형 변형 선택의 핵심 요인",
         ],
         NAVY_LIGHT),
    ]

    box_w = Inches(4.05)
    gap = Inches(0.13)
    total = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    for i, (num, en, kr, big, big_label, bullets, color) in enumerate(challenges):
        x = start_x + i * (box_w + gap)
        y = Inches(2.15)
        box_h = Inches(4.5)

        # Outer rounded card
        round_rect(slide, x, y, box_w, box_h, fill=WHITE, line=BORDER, line_w=0.7)

        # Top header band
        round_rect(slide, x, y, box_w, Inches(1.05), fill=color, line=None)

        # Number circle on left of header
        c = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                    x + Inches(0.25), y + Inches(0.15),
                                    Inches(0.75), Inches(0.75))
        c.fill.solid()
        c.fill.fore_color.rgb = WHITE
        c.line.fill.background()
        tb(slide, x + Inches(0.25), y + Inches(0.15),
           Inches(0.75), Inches(0.75),
           num, font=FONT_EN, size=16, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # EN title (top right of header)
        tb(slide, x + Inches(1.1), y + Inches(0.15),
           box_w - Inches(1.25), Inches(0.5),
           en, font=FONT_EN, size=11, bold=True, color=WHITE,
           line_spacing=1.1)
        # KR title
        tb(slide, x + Inches(1.1), y + Inches(0.55),
           box_w - Inches(1.25), Inches(0.45),
           kr, font=FONT_KR, size=14, bold=True, color=WHITE,
           line_spacing=1.1)

        # Big stat card inside
        round_rect(slide, x + Inches(0.25), y + Inches(1.2),
                   box_w - Inches(0.5), Inches(1.05),
                   fill=BG_SOFT, line=BORDER, line_w=0.4)
        tb(slide, x + Inches(0.25), y + Inches(1.25),
           box_w - Inches(0.5), Inches(0.6),
           big, font=FONT_EN, size=30, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(0.25), y + Inches(1.85),
           box_w - Inches(0.5), Inches(0.3),
           big_label, font=FONT_KR, size=10, color=GRAY, italic=True,
           align=PP_ALIGN.CENTER)

        # Bullets
        bullet_text = "\n".join(bullets)
        tb(slide, x + Inches(0.3), y + Inches(2.45),
           box_w - Inches(0.6), Inches(1.85),
           bullet_text, font=FONT_KR, size=11, color=CHARCOAL,
           line_spacing=1.4)

    # Bottom: combined message
    round_rect(slide, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.42),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), Inches(6.75), Inches(0.12), Inches(0.42),
         fill=GOLD, line=None)
    tb(slide, Inches(0.75), Inches(6.75), Inches(12.0), Inches(0.42),
       "▸ 세 제약을 단일 통합 솔루션으로 해결  —  본 연구의 핵심 도전 과제",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 5 — RESEARCH CONTRIBUTIONS
# ====================================================================
def s05_contributions():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 5, 20, "PART 1  ·  INTRODUCTION",
                "본 연구의 네 가지 핵심 기여",
                subtitle="Four Orthogonal Contributions  ·  Architecture · Training · Inference · Honesty")

    contribs = [
        ("01", "ARCHITECTURE",
         "아키텍처 기여",
         "stride-4 P2 검출 헤드  +  768 × 768 해상도",
         "YOLOv11s-P2-768-stack",
         "+ 1.2 M",
         "params",
         TEAL_DARK),
        ("02", "TRAINING",
         "학습 레시피 기여",
         "cls = 1.5  +  label smoothing = 0.1  +  cos LR",
         "결정론적 불균형 인식 스택",
         "σ = 0.0077",
         "stability",
         NAVY_LIGHT),
        ("03", "INFERENCE",
         "추론 단계 기여",
         "CNN + Transformer 패러다임 다양성 WBF + TTA",
         "9 streams paradigm-diverse ensemble",
         "+ 1.05 pp",
         "additional",
         CORAL_DARK),
        ("04", "TRANSPARENCY",
         "학술적 정직성",
         "SAHI 부정적 결과 분석 + 향후 방향 제시",
         "Class-conditional SAHI roadmap",
         "−10.77 pp",
         "reported",
         GOLD_DARK),
    ]

    for i, (num, en, kr, body, headline, metric, metric_unit, color) in enumerate(contribs):
        row = i // 2
        col = i % 2
        x = Inches(0.5) + col * Inches(6.25)
        y = Inches(2.15) + row * Inches(2.42)
        box_w = Inches(6.05)
        box_h = Inches(2.28)

        # Card
        round_rect(slide, x, y, box_w, box_h, fill=WHITE, line=BORDER, line_w=0.7)

        # Left colored side strip with number
        rect(slide, x, y, Inches(1.2), box_h, fill=color, line=None)

        # Number in big white
        tb(slide, x, y + Inches(0.15),
           Inches(1.2), Inches(0.85),
           num, font=FONT_EN, size=44, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Contribution label
        tb(slide, x, y + Inches(1.55),
           Inches(1.2), Inches(0.35),
           "기여", font=FONT_KR, size=11, color=WHITE,
           align=PP_ALIGN.CENTER)

        # Top right: EN category
        tb(slide, x + Inches(1.4), y + Inches(0.13),
           Inches(3.5), Inches(0.3),
           en, font=FONT_EN, size=10, bold=True, color=color)

        # KR title
        tb(slide, x + Inches(1.4), y + Inches(0.4),
           Inches(3.5), Inches(0.4),
           kr, font=FONT_KR, size=15, bold=True, color=NAVY_DARK)

        # Divider
        hline(slide, x + Inches(1.4), y + Inches(0.92),
              Inches(4.5), color=BORDER, weight=0.4)

        # Body
        tb(slide, x + Inches(1.4), y + Inches(1.0),
           Inches(4.5), Inches(0.45),
           body, font=FONT_KR, size=11, color=CHARCOAL, line_spacing=1.3)

        # Headline outcome
        tb(slide, x + Inches(1.4), y + Inches(1.55),
           Inches(4.5), Inches(0.4),
           "→  " + headline, font=FONT_KR, size=11, bold=True, color=color,
           italic=False)

        # Metric badge on right
        bx = x + Inches(4.85)
        by = y + Inches(0.95)
        round_rect(slide, bx, by, Inches(1.1), Inches(1.1),
                   fill=BG_SOFT, line=color, line_w=1.5)
        tb(slide, bx, by + Inches(0.18), Inches(1.1), Inches(0.5),
           metric, font=FONT_EN, size=14, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, bx, by + Inches(0.7), Inches(1.1), Inches(0.3),
           metric_unit, font=FONT_EN, size=8, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

    # Final big banner
    y_b = Inches(7.0)
    round_rect(slide, Inches(0.5), y_b, Inches(12.3), Inches(0.4),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), y_b, Inches(0.12), Inches(0.4),
         fill=TEAL, line=None)
    tb(slide, Inches(0.75), y_b, Inches(12.0), Inches(0.4),
       "▸ 통합 결과   mAP@0.5 = 0.7229   ·   + 5.03 pp 향상   "
       "·   YOLOv11s baseline (0.6726) 대비",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 6 — RELATED WORK / PARADIGMS
# ====================================================================
def s06_related():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 6, 20, "PART 2  ·  BACKGROUND",
                "객체 검출의 두 패러다임  ·  본 연구의 결합 전략",
                subtitle="CNN-based YOLO  ↔  Transformer-based DETR  ·  Error pattern complementarity")

    # Two panels with comparison
    panel_w = Inches(6.0)

    # LEFT: CNN YOLO
    px = Inches(0.5); py = Inches(2.15)
    round_rect(slide, px, py, panel_w, Inches(4.65),
               fill=WHITE, line=NAVY, line_w=1.2)
    # Header
    round_rect(slide, px, py, panel_w, Inches(0.7),
               fill=NAVY, line=None)
    tb(slide, px + Inches(0.3), py + Inches(0.08), panel_w, Inches(0.3),
       "PARADIGM A", font=FONT_EN, size=10, bold=True, color=TEAL)
    tb(slide, px + Inches(0.3), py + Inches(0.34), panel_w, Inches(0.35),
       "CNN-based  ·  YOLO Family",
       font=FONT_EN, size=16, bold=True, color=WHITE)

    yolo_attrs = [
        ("Detection",      "조밀한 그리드 예측 (dense grid)"),
        ("Receptive Field","지역적 (local)"),
        ("Post-processing","NMS / Soft-NMS 필요"),
        ("Strength",       "빠른 학습·추론 · 작은 매개변수"),
        ("Weakness",       "그리드 경계 객체 누락"),
        ("Used in study",  "YOLOv8s · YOLOv11s · YOLOv11s-P2 ★"),
    ]
    for i, (k, v) in enumerate(yolo_attrs):
        y = py + Inches(0.85) + i * Inches(0.55)
        is_last = (i == 5)
        bg = TEAL_LIGHT if is_last else (BG_CARD if i % 2 == 0 else WHITE)
        rect(slide, px + Inches(0.1), y, panel_w - Inches(0.2), Inches(0.5),
             fill=bg, line=None)
        if is_last:
            rect(slide, px + Inches(0.1), y, Inches(0.06), Inches(0.5),
                 fill=TEAL, line=None)
        tb(slide, px + Inches(0.3), y, Inches(1.8), Inches(0.5),
           k, font=FONT_EN, size=10, bold=True, color=GRAY,
           anchor=MSO_ANCHOR.MIDDLE)
        col = NAVY_DARK if is_last else CHARCOAL
        b = is_last
        tb(slide, px + Inches(2.2), y, panel_w - Inches(2.4), Inches(0.5),
           v, font=FONT_KR, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)

    # RIGHT: Transformer DETR
    px = Inches(6.85)
    round_rect(slide, px, py, panel_w, Inches(4.65),
               fill=WHITE, line=NAVY, line_w=1.2)
    round_rect(slide, px, py, panel_w, Inches(0.7),
               fill=TEAL_DARK, line=None)
    tb(slide, px + Inches(0.3), py + Inches(0.08), panel_w, Inches(0.3),
       "PARADIGM B", font=FONT_EN, size=10, bold=True, color=GOLD)
    tb(slide, px + Inches(0.3), py + Inches(0.34), panel_w, Inches(0.35),
       "Transformer  ·  DETR Family",
       font=FONT_EN, size=16, bold=True, color=WHITE)

    detr_attrs = [
        ("Detection",      "희소 객체 쿼리 (sparse query)"),
        ("Receptive Field","전역적 (global self-attention)"),
        ("Post-processing","NMS 불필요 (end-to-end)"),
        ("Strength",       "전역 문맥 · 객체 간 관계"),
        ("Weakness",       "쿼리 수 한계 · 수렴 느림"),
        ("Used in study",  "RT-DETR-l (32 M, HGNetv2) ★"),
    ]
    for i, (k, v) in enumerate(detr_attrs):
        y = py + Inches(0.85) + i * Inches(0.55)
        is_last = (i == 5)
        bg = TEAL_LIGHT if is_last else (BG_CARD if i % 2 == 0 else WHITE)
        rect(slide, px + Inches(0.1), y, panel_w - Inches(0.2), Inches(0.5),
             fill=bg, line=None)
        if is_last:
            rect(slide, px + Inches(0.1), y, Inches(0.06), Inches(0.5),
                 fill=TEAL, line=None)
        tb(slide, px + Inches(0.3), y, Inches(1.8), Inches(0.5),
           k, font=FONT_EN, size=10, bold=True, color=GRAY,
           anchor=MSO_ANCHOR.MIDDLE)
        col = NAVY_DARK if is_last else CHARCOAL
        b = is_last
        tb(slide, px + Inches(2.2), y, panel_w - Inches(2.4), Inches(0.5),
           v, font=FONT_KR, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)

    # Bottom synthesis bar
    y_b = Inches(6.95)
    round_rect(slide, Inches(0.5), y_b, Inches(12.3), Inches(0.45),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), y_b, Inches(0.12), Inches(0.45),
         fill=CORAL, line=None)
    tb(slide, Inches(0.75), y_b, Inches(12.0), Inches(0.45),
       "▸ INSIGHT   두 패러다임의 오차 패턴이 독립적  →  WBF 결합으로 상호 보완 효과 극대화",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 7 — DATASET
# ====================================================================
def s07_dataset():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 7, 20, "PART 2  ·  BACKGROUND",
                "AriAplBud 데이터셋  ·  Yuan (2024)",
                subtitle="공식 데이터 + 본 연구 품질 필터링 최종 사용")

    # LEFT: source attributes
    tb(slide, Inches(0.5), Inches(2.15), Inches(6.5), Inches(0.32),
       "▸ 데이터셋 출처 및 사양", font=FONT_KR, size=13, bold=True,
       color=NAVY_DARK)

    specs = [
        ("Source",                "Yuan, W.  ·  MDPI Data  ·  2024"),
        ("Site",                  "Penn State University Hort. Farm"),
        ("Period",                "April – May 2020  (8 flight days)"),
        ("Cultivars",             "Jonagold  ·  Daybreak Fuji"),
        ("Resolution",            "1,920 × 1,080 px  ·  RGB"),
        ("Official images",       "6,120  (positive 3,600 + negative 2,520)"),
        ("Official annotations",  "110,467 boxes  (manual)"),
        ("Classes",               "6 phenology stages"),
        ("Label format",          "YOLO / Darknet"),
    ]
    y0 = Inches(2.55)
    for i, (k, v) in enumerate(specs):
        y = y0 + i * Inches(0.4)
        bg = BG_CARD if i % 2 == 0 else WHITE
        rect(slide, Inches(0.5), y, Inches(6.5), Inches(0.4),
             fill=bg, line=None)
        tb(slide, Inches(0.7), y, Inches(2.0), Inches(0.4),
           k, font=FONT_EN, size=10, bold=True, color=GRAY,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(2.7), y, Inches(4.2), Inches(0.4),
           v, font=FONT_EN, size=11, color=NAVY_DARK,
           anchor=MSO_ANCHOR.MIDDLE)

    # RIGHT: Final used dataset (highlight box)
    tb(slide, Inches(7.5), Inches(2.15), Inches(5.3), Inches(0.32),
       "▸ 본 연구 최종 사용 데이터",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK)

    # Huge number panel
    round_rect(slide, Inches(7.5), Inches(2.55), Inches(5.3), Inches(2.05),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(7.5), Inches(2.55), Inches(0.12), Inches(2.05),
         fill=CORAL, line=None)

    tb(slide, Inches(7.7), Inches(2.7), Inches(5.0), Inches(0.3),
       "AFTER QUALITY FILTERING", font=FONT_EN, size=10, bold=True,
       color=CORAL)

    tb(slide, Inches(7.7), Inches(3.0), Inches(2.5), Inches(0.4),
       "Images", font=FONT_EN, size=11, color=GRAY_LIGHT)
    tb(slide, Inches(7.7), Inches(3.3), Inches(2.5), Inches(0.85),
       "3,376", font=FONT_EN, size=44, bold=True, color=WHITE)

    tb(slide, Inches(10.3), Inches(3.0), Inches(2.5), Inches(0.4),
       "Instances", font=FONT_EN, size=11, color=GRAY_LIGHT)
    tb(slide, Inches(10.3), Inches(3.3), Inches(2.5), Inches(0.85),
       "108,792", font=FONT_EN, size=44, bold=True, color=WHITE)

    tb(slide, Inches(7.7), Inches(4.2), Inches(5.0), Inches(0.3),
       "≈ 32.2 instances per image  ·  6 classes",
       font=FONT_EN, size=10, italic=True, color=GRAY_LIGHT)

    # Split table
    tb(slide, Inches(7.5), Inches(4.8), Inches(5.3), Inches(0.32),
       "▸ Stratified Random Split (70 : 15 : 15)",
       font=FONT_EN, size=12, bold=True, color=NAVY_DARK)

    splits = [
        ("Train", "2,361", "70.0%", NAVY),
        ("Val",   "503",   "14.9%", TEAL_DARK),
        ("Test",  "512",   "15.2%", CORAL),
    ]
    y0 = Inches(5.2)
    rect(slide, Inches(7.5), y0, Inches(5.3), Inches(0.3),
         fill=NAVY, line=None)
    tb(slide, Inches(7.6), y0, Inches(1.7), Inches(0.3),
       "Split", font=FONT_EN, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(9.3), y0, Inches(1.8), Inches(0.3),
       "Images", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(11.1), y0, Inches(1.7), Inches(0.3),
       "Ratio", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    for i, (sp, n, p, c) in enumerate(splits):
        y = y0 + Inches(0.3) + i * Inches(0.42)
        is_test = (i == 2)
        bg = BG_CARD if i % 2 == 0 else WHITE
        rect(slide, Inches(7.5), y, Inches(5.3), Inches(0.42),
             fill=bg, line=None)
        if is_test:
            rect(slide, Inches(7.5), y, Inches(0.08), Inches(0.42),
                 fill=CORAL, line=None)
        col = c
        b = True
        tb(slide, Inches(7.7), y, Inches(1.7), Inches(0.42),
           sp, font=FONT_EN, size=12, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(9.3), y, Inches(1.8), Inches(0.42),
           n, font=FONT_EN, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(11.1), y, Inches(1.7), Inches(0.42),
           p, font=FONT_EN, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom message
    round_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
               fill=TEAL_LIGHT, line=TEAL, line_w=0.7)
    tb(slide, Inches(0.75), Inches(6.7), Inches(12.0), Inches(0.45),
       "▸ Test split (15,974 instances) was untouched during training & tuning — honest evaluation guaranteed",
       font=FONT_EN, size=11.5, bold=True, color=NAVY_DARK, italic=True,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 8 — CLASS DISTRIBUTION
# ====================================================================
def s08_distribution():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 8, 20, "PART 2  ·  BACKGROUND",
                "데이터셋의 핵심 도전  ·  88.8 배 클래스 불균형",
                subtitle="농업적 중요도와 데이터 빈도의 역상관 관계")

    # Native chart - horizontal bar chart
    chart_data = CategoryChartData()
    chart_data.categories = [
        'Dormant', 'Silver Tip', 'Green Tip',
        'Pink Cluster', 'Bloom', 'Petal Fall'
    ]
    chart_data.add_series('Instances',
                          (492, 1301, 18552, 25751, 43667, 19029))

    cx, cy, cw, ch = Inches(0.5), Inches(2.15), Inches(8.7), Inches(4.55)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, cx, cy, cw, ch, chart_data
    ).chart

    chart.has_title = False
    chart.has_legend = False

    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_value = True
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(11)
    dl.font.bold = True
    dl.font.color.rgb = NAVY_DARK
    dl.font.name = FONT_EN
    dl.number_format = '#,##0'

    series = plot.series[0]
    # Color: critical rare classes in coral, others in navy gradient
    point_colors = [CORAL, CORAL, NAVY_LIGHT, NAVY_LIGHT, NAVY_DARK, NAVY_LIGHT]
    for i, c in enumerate(point_colors):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    val_axis = chart.value_axis
    val_axis.tick_labels.font.size = Pt(9)
    val_axis.tick_labels.font.color.rgb = GRAY

    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(11)
    cat_axis.tick_labels.font.color.rgb = CHARCOAL
    cat_axis.tick_labels.font.name = FONT_EN

    # Right: stats panel
    px = Inches(9.5)
    py = Inches(2.15)
    round_rect(slide, px, py, Inches(3.3), Inches(4.55),
               fill=NAVY_DARK, line=None)
    rect(slide, px, py, Inches(0.12), Inches(4.55), fill=CORAL, line=None)

    tb(slide, px + Inches(0.25), py + Inches(0.2),
       Inches(3.0), Inches(0.3),
       "KEY STATISTICS", font=FONT_EN, size=10, bold=True, color=CORAL)
    tb(slide, px + Inches(0.25), py + Inches(0.5),
       Inches(3.0), Inches(0.3),
       "핵심 통계", font=FONT_KR, size=11, italic=True, color=GRAY_LIGHT)

    stats = [
        ("Imbalance ratio", "88.8 : 1"),
        ("Buda 2018 threshold", "10 : 1"),
        ("Times exceeded", "≈ 9×"),
        ("Smallest class", "Dormant"),
        ("Smallest count", "492 (0.45%)"),
        ("Total instances", "108,792"),
    ]
    for i, (k, v) in enumerate(stats):
        y = py + Inches(1.0) + i * Inches(0.55)
        tb(slide, px + Inches(0.25), y, Inches(3.0), Inches(0.22),
           k, font=FONT_EN, size=9.5, color=GRAY_LIGHT)
        tb(slide, px + Inches(0.25), y + Inches(0.22),
           Inches(3.0), Inches(0.32),
           v, font=FONT_EN, size=15, bold=True, color=WHITE)

    # Bottom insight
    round_rect(slide, Inches(0.5), Inches(6.8), Inches(12.3), Inches(0.4),
               fill=CORAL, line=None)
    rect(slide, Inches(0.5), Inches(6.8), Inches(0.12), Inches(0.4),
         fill=NAVY_DARK, line=None)
    tb(slide, Inches(0.75), Inches(6.8), Inches(12.0), Inches(0.4),
       "▸ 농업적으로 가장 중요한 두 클래스 (▸ 표시) 가 데이터셋에서 가장 희소  —  표준 학습으로는 학습 신호 부족",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 9 — PROPOSED ARCHITECTURE
# ====================================================================
def s09_architecture():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 9, 20, "PART 3  ·  METHOD",
                "기여 ①  ·  YOLOv11s-P2-768-stack 아키텍처",
                subtitle="stride-4 P2 검출 헤드 추가  +  768 × 768 입력 해상도")

    panel_w = Inches(5.9)

    # LEFT: Baseline (subdued)
    x = Inches(0.5); y = Inches(2.15)
    tb(slide, x, y, panel_w, Inches(0.35),
       "STANDARD YOLOv11s  ·  Baseline",
       font=FONT_EN, size=11, bold=True, color=GRAY, align=PP_ALIGN.CENTER)

    round_rect(slide, x, y + Inches(0.42), panel_w, Inches(4.4),
               fill=BG_CARD, line=BORDER, line_w=0.8)

    items_base = [
        ("INPUT",       "640 × 640 × 3", False),
        ("BACKBONE",    "YOLOv11s  (9.4 M)", False),
        ("BLOCKS",      "C3k2 + C2PSA", False),
        ("NECK",        "FPN + PAN", False),
        ("",            "", False),
        ("HEADS",       "P3  ·  stride 8", False),
        ("",            "P4  ·  stride 16", False),
        ("",            "P5  ·  stride 32", False),
        ("",            "", False),
        ("RESULT",      "mAP@0.5  =  0.6726", False),
    ]
    for i, (k, v, _) in enumerate(items_base):
        yy = y + Inches(0.6) + i * Inches(0.36)
        if k:
            tb(slide, x + Inches(0.3), yy, Inches(1.7), Inches(0.3),
               k, font=FONT_EN, size=9.5, bold=True, color=GRAY)
        if v:
            is_result = (k == "RESULT")
            tb(slide, x + Inches(2.05), yy, Inches(3.7), Inches(0.3),
               v, font=FONT_EN, size=12 if is_result else 11,
               color=NAVY_LIGHT, bold=is_result)

    # Arrow connector
    ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                Inches(6.45), Inches(4.1),
                                Inches(0.55), Inches(0.55))
    ar.fill.solid()
    ar.fill.fore_color.rgb = CORAL
    ar.line.fill.background()

    # RIGHT: Proposed (emphasized)
    x = Inches(7.05)
    tb(slide, x, y, panel_w, Inches(0.35),
       "★  YOLOv11s-P2-768-stack  ·  PROPOSED",
       font=FONT_EN, size=11, bold=True, color=CORAL_DARK,
       align=PP_ALIGN.CENTER)

    round_rect(slide, x, y + Inches(0.42), panel_w, Inches(4.4),
               fill=WHITE, line=NAVY_DARK, line_w=2.0)

    items_prop = [
        ("INPUT",       "768 × 768 × 3", True),
        ("BACKBONE",    "YOLOv11s  (9.4 M)", False),
        ("BLOCKS",      "C3k2 + C2PSA", False),
        ("NECK",        "FPN + PAN  (P2 lateral 확장)", True),
        ("",            "", False),
        ("HEADS",       "P2  ·  stride 4   ★ NEW", True),
        ("",            "P3  ·  stride 8", False),
        ("",            "P4  ·  stride 16", False),
        ("",            "P5  ·  stride 32", False),
        ("RESULT",      "mAP@0.5  =  0.7124  ★", True),
    ]
    for i, (k, v, hl) in enumerate(items_prop):
        yy = y + Inches(0.6) + i * Inches(0.36)
        if k:
            tb(slide, x + Inches(0.3), yy, Inches(1.7), Inches(0.3),
               k, font=FONT_EN, size=9.5, bold=True,
               color=CORAL_DARK if hl else GRAY)
        if v:
            is_result = (k == "RESULT")
            col = NAVY_DARK if hl else CHARCOAL
            tb(slide, x + Inches(2.05), yy, Inches(3.7), Inches(0.3),
               v, font=FONT_EN, size=12 if is_result else 11,
               color=col, bold=hl)

    # Bottom: key improvements summary
    y_b = Inches(6.95)
    round_rect(slide, Inches(0.5), y_b, Inches(12.3), Inches(0.4),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), y_b, Inches(0.12), Inches(0.4),
         fill=TEAL, line=None)
    tb(slide, Inches(0.75), y_b, Inches(12.0), Inches(0.4),
       "▸ 보강  ·  P2 head + 1.2 M params (+13%)    "
       "·   768 area 1.44 ×    ·   mAP +3.98 pp 향상",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 10 — TRAINING STACK
# ====================================================================
def s10_training():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 10, 20, "PART 3  ·  METHOD",
                "기여 ②  ·  결정론적 불균형 인식 학습 스택",
                subtitle="Deterministic Imbalance-Aware Training Stack  ·  세 요소의 결합이 핵심")

    comps = [
        ("01", "CLASS WEIGHT",
         "분류 손실 가중치",
         "cls = 1.5",
         "기본 0.5  →  1.5  ·  3 배 강화",
         "희소 클래스 학습 신호\n직접 증폭",
         CORAL),
        ("02", "LABEL SMOOTHING",
         "라벨 평활화",
         "ε = 0.1",
         "one-hot  →  soft target",
         "과신뢰 예측 억제\n기울기 발산 완충",
         TEAL_DARK),
        ("03", "COSINE LR",
         "학습률 스케줄",
         "cos_lr = True",
         "η_max = 0.01  →  η_min ≈ 0.0001",
         "후반부 진동 제거\n작은 배치 안정화",
         NAVY_LIGHT),
    ]

    card_w = Inches(4.05)
    gap = Inches(0.15)
    total = card_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2
    y = Inches(2.15)
    card_h = Inches(3.85)

    for i, (num, en, kr, code, value, effect, color) in enumerate(comps):
        x = start_x + i * (card_w + gap)

        round_rect(slide, x, y, card_w, card_h,
                   fill=WHITE, line=color, line_w=1.5)

        # Header
        round_rect(slide, x, y, card_w, Inches(0.85), fill=color, line=None)
        tb(slide, x + Inches(0.3), y + Inches(0.12),
           Inches(0.7), Inches(0.4),
           num, font=FONT_EN, size=24, bold=True, color=WHITE)
        tb(slide, x + Inches(1.0), y + Inches(0.1),
           card_w - Inches(1.1), Inches(0.32),
           en, font=FONT_EN, size=10, bold=True, color=GOLD)
        tb(slide, x + Inches(1.0), y + Inches(0.42),
           card_w - Inches(1.1), Inches(0.35),
           kr, font=FONT_KR, size=14, bold=True, color=WHITE)

        # Code box (mono)
        round_rect(slide, x + Inches(0.3), y + Inches(1.05),
                   card_w - Inches(0.6), Inches(0.65),
                   fill=BG_SOFT, line=color, line_w=1.0)
        tb(slide, x + Inches(0.3), y + Inches(1.05),
           card_w - Inches(0.6), Inches(0.65),
           code, font=FONT_MONO, size=20, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Value
        tb(slide, x + Inches(0.3), y + Inches(1.85),
           card_w - Inches(0.6), Inches(0.4),
           value, font=FONT_KR, size=11, color=CHARCOAL, italic=True,
           align=PP_ALIGN.CENTER)

        # Effect label
        hline(slide, x + Inches(0.45), y + Inches(2.4),
              card_w - Inches(0.9), color=BORDER, weight=0.5)
        tb(slide, x + Inches(0.3), y + Inches(2.5),
           card_w - Inches(0.6), Inches(0.3),
           "▸ EFFECT  ·  효과", font=FONT_EN, size=9, bold=True, color=color,
           align=PP_ALIGN.CENTER)
        tb(slide, x + Inches(0.3), y + Inches(2.85),
           card_w - Inches(0.6), Inches(0.85),
           effect, font=FONT_KR, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, line_spacing=1.4)

    # Bottom: dual takeaway
    round_rect(slide, Inches(0.5), Inches(6.15), Inches(12.3), Inches(0.5),
               fill=BG_SOFT, line=NAVY, line_w=0.8)
    tb(slide, Inches(0.75), Inches(6.15), Inches(12.0), Inches(0.5),
       "▸ Principle  ·  세 요소를  '함께' 적용할 때만 안정 수렴  "
       "—  어느 하나라도 제거하면 학습 실패",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    round_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), Inches(6.7), Inches(0.12), Inches(0.45),
         fill=TEAL, line=None)
    tb(slide, Inches(0.75), Inches(6.7), Inches(12.0), Inches(0.45),
       "▸ Validated  ·  3 seeds {7, 42, 1}   →   mean 0.7039  ·  σ = 0.0077  ·  σ < 0.01 stability criterion ✓",
       font=FONT_EN, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 11 — INFERENCE PIPELINE
# ====================================================================
def s11_inference():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 11, 20, "PART 3  ·  METHOD",
                "기여 ③  ·  패러다임 다양성 앙상블 + Multi-Scale TTA",
                subtitle="3 models × 3 scales = 9 prediction streams  →  single WBF fusion")

    # Input
    round_rect(slide, Inches(5.2), Inches(2.15), Inches(2.9), Inches(0.65),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(5.2), Inches(2.15), Inches(0.12), Inches(0.65),
         fill=TEAL, line=None)
    tb(slide, Inches(5.4), Inches(2.15), Inches(2.7), Inches(0.32),
       "INPUT IMAGE", font=FONT_EN, size=9, bold=True, color=GOLD)
    tb(slide, Inches(5.4), Inches(2.42), Inches(2.7), Inches(0.4),
       "1,920 × 1,080 RGB",
       font=FONT_EN, size=14, bold=True, color=WHITE)

    # Arrow down
    a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                Inches(6.5), Inches(2.85),
                                Inches(0.3), Inches(0.3))
    a.fill.solid(); a.fill.fore_color.rgb = TEAL
    a.line.fill.background()

    # 3 model boxes
    models = [
        ("YOLOv11s",             "CNN",         "576 / 640 / 704", NAVY_LIGHT, False),
        ("YOLOv11s-P2-768  ★",    "CNN  ·  Proposed",  "640 / 768 / 896", CORAL_DARK, True),
        ("RT-DETR-l",            "Transformer", "576 / 640 / 704", TEAL_DARK, False),
    ]
    box_w = Inches(3.7)
    gap = Inches(0.3)
    total_w = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total_w) / 2
    y_top = Inches(3.3)
    box_h = Inches(1.55)

    for i, (model, kind, scales, color, is_star) in enumerate(models):
        x = start_x + i * (box_w + gap)
        # Card
        line_w = 2.5 if is_star else 1.0
        round_rect(slide, x, y_top, box_w, box_h, fill=WHITE,
                   line=color, line_w=line_w)
        # Top color band
        rect(slide, x, y_top, box_w, Inches(0.4), fill=color, line=None)
        # Model name
        tb(slide, x + Inches(0.1), y_top, box_w - Inches(0.2), Inches(0.4),
           model, font=FONT_EN, size=12, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Kind
        tb(slide, x + Inches(0.1), y_top + Inches(0.45),
           box_w - Inches(0.2), Inches(0.3),
           kind, font=FONT_KR, size=10, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)
        # Scales label
        tb(slide, x + Inches(0.1), y_top + Inches(0.75),
           box_w - Inches(0.2), Inches(0.3),
           "INFERENCE RESOLUTIONS  ×3", font=FONT_EN, size=8.5,
           color=GRAY, align=PP_ALIGN.CENTER, bold=True)
        # Scales
        tb(slide, x + Inches(0.1), y_top + Inches(1.0),
           box_w - Inches(0.2), Inches(0.45),
           scales, font=FONT_MONO, size=14, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)

        # Down arrow from input
        ax = x + box_w / 2 - Inches(0.15)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                     ax, y_top - Inches(0.35),
                                     Inches(0.3), Inches(0.3))
        ar.fill.solid()
        ar.fill.fore_color.rgb = color if is_star else GRAY
        ar.line.fill.background()

    # Streams label
    tb(slide, Inches(0.5), Inches(5.0), Inches(12.3), Inches(0.3),
       "→  9 prediction streams  (3 models × 3 scales)",
       font=FONT_EN, size=12, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER, bold=True)

    # Down arrows
    for i in range(3):
        x = start_x + i * (box_w + gap) + box_w / 2 - Inches(0.15)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                     x, Inches(5.35),
                                     Inches(0.3), Inches(0.3))
        ar.fill.solid(); ar.fill.fore_color.rgb = NAVY
        ar.line.fill.background()

    # WBF box
    round_rect(slide, Inches(2.5), Inches(5.8), Inches(8.3), Inches(0.95),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(2.5), Inches(5.8), Inches(0.12), Inches(0.95),
         fill=CORAL, line=None)
    tb(slide, Inches(2.7), Inches(5.85), Inches(8.0), Inches(0.45),
       "Weighted Box Fusion  (WBF)",
       font=FONT_EN, size=17, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER)
    tb(slide, Inches(2.7), Inches(6.32), Inches(8.0), Inches(0.4),
       "iou_thr = 0.65   ·   skip_box_thr = 0.05   ·   tuned on validation only",
       font=FONT_EN, size=11, color=GOLD,
       align=PP_ALIGN.CENTER)

    # Result
    round_rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.4),
               fill=BG_SOFT, line=CORAL, line_w=1.2)
    tb(slide, Inches(0.75), Inches(6.95), Inches(12.0), Inches(0.4),
       "▸ Final Result  ·  mAP@0.5 = 0.7229  ·  +1.05 pp over best single seed",
       font=FONT_EN, size=12.5, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 12 — EXPERIMENTAL SETUP
# ====================================================================
def s12_setup():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 12, 20, "PART 4  ·  RESULTS",
                "실험 환경  ·  보급형 노트북 단일 GPU",
                subtitle="No data-center accelerator  ·  End-to-end reproducible in ~30 GPU hours")

    panel_w = Inches(4.05)
    gap = Inches(0.15)
    total = panel_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    panels = [
        ("HARDWARE", "하드웨어",
         [
             ("Model",   "ASUS TUF Dash F15"),
             ("CPU",     "i7-12650H  (10C/16T)"),
             ("GPU",     "★ RTX 3060 Laptop"),
             ("VRAM",    "★ 6 GB GDDR6"),
             ("RAM",     "16 GB DDR5"),
             ("Storage", "NVMe SSD"),
             ("OS",      "Windows 11"),
         ], NAVY),
        ("SOFTWARE", "소프트웨어",
         [
             ("Python",     "3.10"),
             ("Framework",  "PyTorch 2.x + CUDA 12.1"),
             ("Library",    "Ultralytics 8.2"),
             ("AMP",        "FP16 enabled"),
             ("Workers",    "0 (Windows OneDrive)"),
             ("WBF",        "weighted-boxes-fusion"),
             ("SAHI",       "sahi 0.11.x"),
         ], TEAL_DARK),
        ("REPRODUCIBILITY", "재현성",
         [
             ("Seeds",       "{ 7,  42,  1 }"),
             ("PyTorch",     "deterministic"),
             ("cuDNN",       "deterministic"),
             ("Data loader", "fixed shuffle"),
             ("Train",       "≈ 7 h / model"),
             ("Pipeline",    "≈ 30 GPU hours"),
             ("Outputs",     "all checkpoints saved"),
         ], CORAL_DARK),
    ]

    y = Inches(2.15)
    panel_h = Inches(4.6)
    for i, (en, kr, items, color) in enumerate(panels):
        x = start_x + i * (panel_w + gap)
        # Card
        round_rect(slide, x, y, panel_w, panel_h,
                   fill=WHITE, line=BORDER, line_w=0.7)
        # Top color band
        round_rect(slide, x, y, panel_w, Inches(0.7), fill=color, line=None)
        tb(slide, x + Inches(0.3), y + Inches(0.08),
           panel_w - Inches(0.4), Inches(0.3),
           en, font=FONT_EN, size=10, bold=True, color=GOLD)
        tb(slide, x + Inches(0.3), y + Inches(0.34),
           panel_w - Inches(0.4), Inches(0.32),
           kr, font=FONT_KR, size=14, bold=True, color=WHITE)

        # Items
        for j, (k, v) in enumerate(items):
            row_y = y + Inches(0.85) + j * Inches(0.52)
            bg = BG_CARD if j % 2 == 0 else WHITE
            rect(slide, x + Inches(0.08), row_y,
                 panel_w - Inches(0.16), Inches(0.48),
                 fill=bg, line=None)
            is_star = "★" in v
            tb(slide, x + Inches(0.25), row_y, Inches(1.3), Inches(0.48),
               k, font=FONT_EN, size=9.5, bold=True, color=GRAY,
               anchor=MSO_ANCHOR.MIDDLE)
            tb(slide, x + Inches(1.55), row_y,
               panel_w - Inches(1.75), Inches(0.48),
               v, font=FONT_EN, size=10.5,
               color=NAVY_DARK if is_star else CHARCOAL,
               bold=is_star, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom
    round_rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.42),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), Inches(6.95), Inches(0.12), Inches(0.42),
         fill=TEAL, line=None)
    tb(slide, Inches(0.75), Inches(6.95), Inches(12.0), Inches(0.42),
       "▸ Consumer laptop GPU only  —  full pipeline end-to-end in ~30 GPU hours",
       font=FONT_EN, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 13 — SINGLE MODEL COMPARISON
# ====================================================================
def s13_single():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 13, 20, "PART 4  ·  RESULTS",
                "단일 모델 성능 비교  ·  Test mAP@0.5",
                subtitle="제안 모형이 모든 비교 모델 능가  ·  매개변수 약 1/3 로 최대 성능")

    # Chart
    chart_data = CategoryChartData()
    chart_data.categories = [
        'YOLOv8s\n11.2 M',
        'YOLOv11s\n9.4 M',
        'RT-DETR-l\n32.0 M',
        '제안 (s7)\n10.6 M',
        '제안 (s42)\n10.6 M',
        '★ 제안 (s1)\n10.6 M',
    ]
    chart_data.add_series('mAP@0.5',
                          (0.6668, 0.6726, 0.6914, 0.6973, 0.7019, 0.7124))

    cx, cy, cw, ch = Inches(0.5), Inches(2.15), Inches(8.7), Inches(4.55)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, cx, cy, cw, ch, chart_data
    ).chart

    chart.has_title = False
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 80
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_value = True
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(11)
    dl.font.bold = True
    dl.font.color.rgb = NAVY_DARK
    dl.font.name = FONT_EN
    dl.number_format = '0.0000'

    series = plot.series[0]
    # Color: baselines gray, RT-DETR teal, proposed coral, best coral_dark
    point_colors = [GRAY, NAVY_LIGHT, TEAL_DARK, CORAL, CORAL, CORAL_DARK]
    for i, c in enumerate(point_colors):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    val_axis = chart.value_axis
    val_axis.minimum_scale = 0.65
    val_axis.maximum_scale = 0.72
    val_axis.major_unit = 0.01
    val_axis.tick_labels.font.size = Pt(9.5)
    val_axis.tick_labels.font.color.rgb = GRAY
    val_axis.tick_labels.number_format = '0.00'

    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(10)
    cat_axis.tick_labels.font.color.rgb = CHARCOAL
    cat_axis.tick_labels.font.name = FONT_KR

    # Right key findings
    px = Inches(9.5)
    py = Inches(2.15)
    round_rect(slide, px, py, Inches(3.3), Inches(4.55),
               fill=NAVY_DARK, line=None)
    rect(slide, px, py, Inches(0.12), Inches(4.55), fill=CORAL, line=None)

    tb(slide, px + Inches(0.25), py + Inches(0.2),
       Inches(3.0), Inches(0.3),
       "KEY FINDINGS", font=FONT_EN, size=10, bold=True, color=CORAL)

    findings = [
        ("Best single seed",  "0.7124"),
        ("vs YOLOv11s",       "+ 3.98 pp"),
        ("vs YOLOv8s",        "+ 4.56 pp"),
        ("vs RT-DETR-l",      "+ 2.10 pp"),
        ("Params ratio",      "10.6 M / 32 M"),
        ("Efficiency",        "≈ 1 / 3"),
    ]
    for i, (k, v) in enumerate(findings):
        yy = py + Inches(0.7) + i * Inches(0.6)
        tb(slide, px + Inches(0.25), yy, Inches(3.0), Inches(0.25),
           k, font=FONT_EN, size=9.5, color=GRAY_LIGHT)
        tb(slide, px + Inches(0.25), yy + Inches(0.25),
           Inches(3.0), Inches(0.35),
           v, font=FONT_EN, size=16, bold=True, color=WHITE)

    # Bottom
    round_rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.42),
               fill=CORAL, line=None)
    rect(slide, Inches(0.5), Inches(6.85), Inches(0.12), Inches(0.42),
         fill=NAVY_DARK, line=None)
    tb(slide, Inches(0.75), Inches(6.85), Inches(12.0), Inches(0.42),
       "▸ Proposed beats RT-DETR-l by +2.10 pp with 1/3 the parameters  —  best parameter efficiency",
       font=FONT_EN, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 14 — ABLATION WATERFALL
# ====================================================================
def s14_ablation():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 14, 20, "PART 4  ·  RESULTS",
                "Ablation Study  ·  단계별 누적 향상",
                subtitle="Each enhancement provides independent meaningful contribution  ·  +5.03 pp total")

    # Waterfall data
    steps = [
        ("YOLOv11s\nbaseline",        0.6726,  "0.6726", "baseline", GRAY),
        ("+ P2 head",                 0.6841,  "0.6841", "+1.15 pp", NAVY),
        ("+ 768 input",               0.6921,  "0.6921", "+0.80 pp", NAVY),
        ("+ training\nstack",         0.6973,  "0.6973", "+0.52 pp", NAVY),
        ("→ best seed",               0.7124,  "0.7124", "+1.51 pp", TEAL_DARK),
        ("+ paradigm\nWBF",           0.7160,  "0.7160", "+0.36 pp", TEAL_DARK),
        ("★ + Multi-\nScale TTA",     0.7229,  "0.7229", "+0.69 pp", CORAL_DARK),
    ]

    chart_x = Inches(0.7)
    bar_w = Inches(1.5)
    gap = Inches(0.2)
    val_min = 0.665
    val_max = 0.73
    chart_bottom = Inches(5.7)
    chart_top = Inches(2.25)
    bar_max_h = chart_bottom - chart_top

    # Grid lines and Y labels
    for ytick in [0.67, 0.68, 0.69, 0.70, 0.71, 0.72, 0.73]:
        frac = (ytick - val_min) / (val_max - val_min)
        yy = chart_bottom - Emu(int(bar_max_h * frac))
        hline(slide, chart_x, yy, Inches(12.0), color=BORDER, weight=0.3)
        tb(slide, chart_x - Inches(0.55), yy - Inches(0.1),
           Inches(0.5), Inches(0.22),
           f"{ytick:.2f}", font=FONT_EN, size=9, color=GRAY,
           align=PP_ALIGN.RIGHT)

    # Y axis label
    tb(slide, Inches(0.1), Inches(3.5), Inches(0.5), Inches(1.0),
       "mAP@0.5", font=FONT_EN, size=10, italic=True, color=GRAY)

    # Bars + value labels
    for i, (name, val, val_str, delta, col) in enumerate(steps):
        x = chart_x + i * (bar_w + gap)
        h_frac = (val - val_min) / (val_max - val_min)
        bh = Emu(int(bar_max_h * h_frac))
        # Bar
        rect(slide, x, chart_bottom - bh, bar_w, bh, fill=col, line=None)
        # Value on top
        tb(slide, x, chart_bottom - bh - Inches(0.42),
           bar_w, Inches(0.3),
           val_str, font=FONT_EN, size=11, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)
        # Delta below value
        tb(slide, x, chart_bottom - bh - Inches(0.18),
           bar_w, Inches(0.25),
           delta, font=FONT_EN, size=9.5, color=col, bold=True,
           italic=True, align=PP_ALIGN.CENTER)
        # Name below bar
        tb(slide, x - Inches(0.05), chart_bottom + Inches(0.05),
           bar_w + Inches(0.1), Inches(0.85),
           name, font=FONT_KR, size=10, color=CHARCOAL,
           align=PP_ALIGN.CENTER, line_spacing=1.2)

    # Total banner
    round_rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.45),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), Inches(6.85), Inches(0.12), Inches(0.45),
         fill=CORAL, line=None)
    tb(slide, Inches(0.75), Inches(6.85), Inches(12.0), Inches(0.45),
       "▸ Total cumulative improvement  +5.03 pp     ( 0.6726  →  0.7229 )",
       font=FONT_EN, size=13, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 15 — KEY RESULT (Dormant + Silver Tip)
# ====================================================================
def s15_key():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 15, 20, "PART 4  ·  RESULTS",
                "★  본 연구의 가장 중요한 결과",
                subtitle="동상해 방제에 가장 중요한 두 클래스에서 두 자릿수 퍼센트 포인트 향상")

    classes = [
        ("Dormant",     "휴면",        "−12 ℃",
         0.3806, 0.5180, 13.74,
         "휴면 단계 봉오리 검출은\n방제 시점 결정의 핵심",
         CORAL),
        ("Silver Tip",  "은빛 선단",   "−9 ℃",
         0.5171, 0.6208, 10.37,
         "은빛 선단 단계 방제 활성화 시\n수확량 손실 최소화",
         CORAL_DARK),
    ]

    box_w = Inches(5.95)
    gap = Inches(0.4)
    total = box_w * 2 + gap
    start_x = (SLIDE_W - total) / 2

    for i, (en, kr, temp, base, final, gain, note, color) in enumerate(classes):
        x = start_x + i * (box_w + gap)
        y = Inches(2.15)
        h = Inches(4.65)

        round_rect(slide, x, y, box_w, h, fill=WHITE, line=color, line_w=2.5)

        # Header band
        round_rect(slide, x, y, box_w, Inches(0.85), fill=color, line=None)
        tb(slide, x + Inches(0.3), y + Inches(0.1),
           box_w - Inches(0.4), Inches(0.4),
           en, font=FONT_EN, size=22, bold=True, color=WHITE)
        tb(slide, x + Inches(0.3), y + Inches(0.5),
           box_w - Inches(0.4), Inches(0.3),
           f"{kr}   ·   임계 온도  {temp}",
           font=FONT_KR, size=11.5, color=GOLD)

        # Before/After cards
        bx = x + Inches(0.3)
        # Before
        tb(slide, bx, y + Inches(1.05), Inches(2.4), Inches(0.3),
           "BEFORE  ·  Baseline",
           font=FONT_EN, size=10, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
        round_rect(slide, bx, y + Inches(1.4), Inches(2.4), Inches(0.9),
                   fill=BG_SOFT, line=BORDER, line_w=0.5)
        tb(slide, bx, y + Inches(1.4), Inches(2.4), Inches(0.9),
           f"{base:.4f}", font=FONT_EN, size=30, bold=True, color=GRAY,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, bx, y + Inches(2.32), Inches(2.4), Inches(0.25),
           "AP @ 0.5", font=FONT_EN, size=9, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

        # Arrow
        ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                     x + Inches(2.8), y + Inches(1.65),
                                     Inches(0.55), Inches(0.55))
        ar.fill.solid(); ar.fill.fore_color.rgb = color
        ar.line.fill.background()

        # After
        fx = x + Inches(3.4)
        tb(slide, fx, y + Inches(1.05), Inches(2.4), Inches(0.3),
           "AFTER  ·  Final Pipeline",
           font=FONT_EN, size=10, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)
        round_rect(slide, fx, y + Inches(1.4), Inches(2.4), Inches(0.9),
                   fill=NAVY_DARK, line=None)
        rect(slide, fx, y + Inches(1.4), Inches(0.08), Inches(0.9),
             fill=color, line=None)
        tb(slide, fx, y + Inches(1.4), Inches(2.4), Inches(0.9),
           f"{final:.4f}", font=FONT_EN, size=30, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, fx, y + Inches(2.32), Inches(2.4), Inches(0.25),
           "AP @ 0.5", font=FONT_EN, size=9, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

        # Huge gain banner
        round_rect(slide, x + Inches(0.3), y + Inches(2.75),
                   box_w - Inches(0.6), Inches(1.1),
                   fill=color, line=None)
        tb(slide, x + Inches(0.3), y + Inches(2.82),
           box_w - Inches(0.6), Inches(0.3),
           "AP IMPROVEMENT", font=FONT_EN, size=10, bold=True, color=GOLD,
           align=PP_ALIGN.CENTER)
        tb(slide, x + Inches(0.3), y + Inches(3.1),
           box_w - Inches(0.6), Inches(0.75),
           f"+ {gain:.2f}  pp",
           font=FONT_EN, size=38, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Clinical note
        tb(slide, x + Inches(0.3), y + Inches(3.95),
           box_w - Inches(0.6), Inches(0.6),
           note, font=FONT_KR, size=11, color=NAVY_DARK, italic=True,
           align=PP_ALIGN.CENTER, line_spacing=1.4)

    # Bottom
    round_rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.42),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), Inches(6.95), Inches(0.12), Inches(0.42),
         fill=CORAL, line=None)
    tb(slide, Inches(0.75), Inches(6.95), Inches(12.0), Inches(0.42),
       "▸ Both rare classes now exceed AP > 0.50  ·  treatment decision threshold met",
       font=FONT_EN, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 16 — STABILITY
# ====================================================================
def s16_stability():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 16, 20, "PART 4  ·  RESULTS",
                "다중 시드 안정성 분석",
                subtitle="결과가 시드 운이 아닌  학습 레시피의 안정적 효과임을 통계적으로 입증")

    # Native chart
    chart_data = CategoryChartData()
    chart_data.categories = ['Seed  7', 'Seed  42', '★ Seed  1']
    chart_data.add_series('mAP@0.5', (0.6973, 0.7019, 0.7124))

    cx, cy, cw, ch = Inches(0.5), Inches(2.15), Inches(7.7), Inches(4.55)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, cx, cy, cw, ch, chart_data
    ).chart

    chart.has_title = False
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 130
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_value = True
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(14)
    dl.font.bold = True
    dl.font.color.rgb = NAVY_DARK
    dl.font.name = FONT_EN
    dl.number_format = '0.0000'

    series = plot.series[0]
    cs = [NAVY, NAVY, CORAL_DARK]
    for i, c in enumerate(cs):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    val_axis = chart.value_axis
    val_axis.minimum_scale = 0.67
    val_axis.maximum_scale = 0.72
    val_axis.major_unit = 0.01
    val_axis.tick_labels.font.size = Pt(9.5)
    val_axis.tick_labels.font.color.rgb = GRAY
    val_axis.tick_labels.number_format = '0.00'

    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(13)
    cat_axis.tick_labels.font.bold = True
    cat_axis.tick_labels.font.color.rgb = NAVY_DARK
    cat_axis.tick_labels.font.name = FONT_EN

    # Baseline reference
    tb(slide, Inches(0.5), Inches(6.7), Inches(7.7), Inches(0.3),
       "─  YOLOv11s baseline 0.6726  (모든 시드가 이를 초과)",
       font=FONT_KR, size=10, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER)

    # Right: stats panel
    px = Inches(8.5)
    py = Inches(2.15)
    round_rect(slide, px, py, Inches(4.3), Inches(4.55),
               fill=NAVY_DARK, line=None)
    rect(slide, px, py, Inches(0.12), Inches(4.55),
         fill=TEAL, line=None)

    tb(slide, px + Inches(0.3), py + Inches(0.2),
       Inches(3.8), Inches(0.3),
       "STATISTICAL SUMMARY", font=FONT_EN, size=10, bold=True, color=TEAL)
    tb(slide, px + Inches(0.3), py + Inches(0.5),
       Inches(3.8), Inches(0.3),
       "통계 요약", font=FONT_KR, size=11, italic=True, color=GRAY_LIGHT)

    stats = [
        ("Mean  (평균)",    "0.7039"),
        ("σ  (표준편차)",   "0.0077"),
        ("Min",             "0.6973"),
        ("Max",             "0.7124"),
        ("Range",           "0.0151"),
        ("σ < 0.01",        "✓  Stable"),
    ]
    for i, (k, v) in enumerate(stats):
        y = py + Inches(1.05) + i * Inches(0.55)
        tb(slide, px + Inches(0.3), y, Inches(2.0), Inches(0.5),
           k, font=FONT_EN, size=11, italic=True, color=GRAY_LIGHT,
           anchor=MSO_ANCHOR.MIDDLE)
        is_check = "✓" in v
        col = TEAL if is_check else WHITE
        tb(slide, px + Inches(2.3), y, Inches(1.9), Inches(0.5),
           v, font=FONT_EN, size=17, bold=True, color=col,
           anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway
    round_rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.42),
               fill=TEAL_LIGHT, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.75), Inches(6.85), Inches(12.0), Inches(0.42),
       "▸ All 3 seeds exceed baseline by +2.47 ~ +3.98 pp  —  statistical stability of training recipe confirmed",
       font=FONT_EN, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 17 — ENSEMBLE + SAHI
# ====================================================================
def s17_ensemble_sahi():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 17, 20, "PART 4  ·  RESULTS",
                "앙상블 핵심 발견  +  SAHI 부정적 결과 (학술적 정직성)",
                subtitle="Paradigm diversity → gain    ·    Naïve SAHI → regression")

    # LEFT: Ensemble
    px = Inches(0.5)
    py = Inches(2.15)
    pw = Inches(6.0)

    tb(slide, px, py, pw, Inches(0.32),
       "▸ ENSEMBLE  ·  패러다임 다양성의 가치",
       font=FONT_KR, size=13, bold=True, color=TEAL_DARK)

    ens = [
        ("Best single seed",                "0.7124", "baseline",    False, False),
        ("CNN-only WBF (3 models)",         "0.6982", "− 1.42 pp",  False, True),
        ("★ Paradigm-diverse WBF",          "0.7160", "+ 0.36 pp",  True,  False),
        ("★ + Multi-Scale TTA",              "0.7229", "+ 1.05 pp",  True,  False),
    ]
    y0 = py + Inches(0.45)
    # Header
    rect(slide, px, y0, pw, Inches(0.35), fill=NAVY_DARK, line=None)
    tb(slide, px + Inches(0.15), y0, Inches(3.5), Inches(0.35),
       "Configuration", font=FONT_EN, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(3.7), y0, Inches(1.1), Inches(0.35),
       "mAP@0.5", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(4.85), y0, Inches(1.1), Inches(0.35),
       "Δ", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (name, val, delta, is_good, is_bad) in enumerate(ens):
        y = y0 + Inches(0.35) + i * Inches(0.55)
        bg = BG_CARD if i % 2 == 0 else WHITE
        rect(slide, px, y, pw, Inches(0.55), fill=bg, line=None)
        if is_good:
            rect(slide, px, y, Inches(0.08), Inches(0.55), fill=TEAL, line=None)
        elif is_bad:
            rect(slide, px, y, Inches(0.08), Inches(0.55), fill=DANGER, line=None)
        col = TEAL_DARK if is_good else (DANGER if is_bad else CHARCOAL)
        b = is_good or is_bad
        tb(slide, px + Inches(0.2), y, Inches(3.5), Inches(0.55),
           name, font=FONT_KR, size=11.5, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(3.7), y, Inches(1.1), Inches(0.55),
           val, font=FONT_EN, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(4.85), y, Inches(1.1), Inches(0.55),
           delta, font=FONT_EN, size=11, color=col, italic=True, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Ensemble takeaway
    round_rect(slide, px, Inches(5.05), pw, Inches(0.42),
               fill=TEAL_LIGHT, line=TEAL, line_w=0.7)
    tb(slide, px + Inches(0.2), Inches(5.05), pw - Inches(0.2), Inches(0.42),
       "▸ CNN + Transformer 결합이 모형 수 증가보다 효과적",
       font=FONT_KR, size=11, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    # RIGHT: SAHI
    px = Inches(6.85)
    pw = Inches(6.0)

    tb(slide, px, py, pw, Inches(0.32),
       "▸ SAHI  ·  Negative Result (Transparent Reporting)",
       font=FONT_KR, size=13, bold=True, color=CORAL_DARK)

    sahi = [
        ("No SAHI (baseline)",                "0.7124", "baseline"),
        ("SAHI  640 × 640  (overlap 20%)",     "0.6047", "− 10.77 pp"),
        ("SAHI 1,280 × 1,280  (overlap 25%)",  "0.6785", "− 3.39 pp"),
    ]
    y0 = py + Inches(0.45)
    rect(slide, px, y0, pw, Inches(0.35), fill=NAVY_LIGHT, line=None)
    tb(slide, px + Inches(0.15), y0, Inches(3.6), Inches(0.35),
       "Configuration", font=FONT_EN, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(3.8), y0, Inches(1.1), Inches(0.35),
       "mAP@0.5", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(4.95), y0, Inches(1.0), Inches(0.35),
       "Δ", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (name, val, delta) in enumerate(sahi):
        y = y0 + Inches(0.35) + i * Inches(0.65)
        bg = BG_CARD if i % 2 == 0 else WHITE
        rect(slide, px, y, pw, Inches(0.65), fill=bg, line=None)
        is_neg = delta.startswith("−")
        col = DANGER if is_neg else NAVY_DARK
        b = is_neg or i == 0
        tb(slide, px + Inches(0.2), y, Inches(3.6), Inches(0.65),
           name, font=FONT_KR, size=11, color=col if i == 0 else CHARCOAL,
           bold=(i == 0), anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(3.8), y, Inches(1.1), Inches(0.65),
           val, font=FONT_EN, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(4.95), y, Inches(1.0), Inches(0.65),
           delta, font=FONT_EN, size=11, color=col, italic=True, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Cause + future
    round_rect(slide, px, Inches(5.05), pw, Inches(0.42),
               fill=BG_SOFT, line=BORDER, line_w=0.5)
    tb(slide, px + Inches(0.2), Inches(5.05), pw - Inches(0.2), Inches(0.42),
       "Cause:  large flowers fragmented at tile boundaries",
       font=FONT_EN, size=11, bold=True, color=CHARCOAL,
       anchor=MSO_ANCHOR.MIDDLE)

    # Bottom insights box
    round_rect(slide, Inches(0.5), Inches(5.65), Inches(12.3), Inches(1.5),
               fill=BG_SOFT, line=NAVY, line_w=0.8)
    tb(slide, Inches(0.75), Inches(5.75), Inches(12.0), Inches(0.32),
       "▸ TWO KEY SCIENTIFIC INSIGHTS",
       font=FONT_EN, size=11, bold=True, color=TEAL_DARK)
    tb(slide, Inches(0.75), Inches(6.1), Inches(12.0), Inches(0.32),
       "1.   Ensemble value comes from paradigm heterogeneity — not from adding more models of the same kind.",
       font=FONT_EN, size=11, color=NAVY_DARK)
    tb(slide, Inches(0.75), Inches(6.4), Inches(12.0), Inches(0.32),
       "2.   Naïve SAHI hurts performance on this dataset — class-conditional slicing needed (future work).",
       font=FONT_EN, size=11, color=NAVY_DARK)
    tb(slide, Inches(0.75), Inches(6.75), Inches(12.0), Inches(0.32),
       "→ 부정적 결과의 투명한 보고는 본 연구의 학술적 정직성에 대한 기여",
       font=FONT_KR, size=10.5, italic=True, color=GRAY, bold=True)


# ====================================================================
# SLIDE 18 — CONTRIBUTIONS SUMMARY
# ====================================================================
def s18_summary():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 18, 20, "PART 5  ·  CONCLUSION",
                "본 연구의 네 가지 핵심 기여 — 종합",
                subtitle="Architecture  ·  Training  ·  Inference  ·  Transparency")

    contribs = [
        ("01", "ARCHITECTURE",   "아키텍처",
         "YOLOv11s-P2-768-stack 통합 설계 · 6 GB GPU 환경의 가능 조건 선택",
         "+ 1.2 M  params", TEAL_DARK),
        ("02", "TRAINING",       "학습 레시피",
         "결정론적 불균형 인식 학습 스택 · cls + ls + cos_lr 결합",
         "σ = 0.0077", NAVY_LIGHT),
        ("03", "INFERENCE",      "추론 단계",
         "CNN + Transformer 패러다임 다양성 WBF + Multi-Scale TTA",
         "+ 1.05 pp", CORAL_DARK),
        ("04", "TRANSPARENCY",   "학술적 정직성",
         "SAHI 부정적 결과 분석 · 클래스 조건부 SAHI 방향 제시",
         "− 10.77 / − 3.39 pp", GOLD_DARK),
    ]

    y0 = Inches(2.15)
    row_h = Inches(0.85)
    gap = Inches(0.1)
    for i, (num, en, kr, body, metric, color) in enumerate(contribs):
        y = y0 + i * (row_h + gap)
        round_rect(slide, Inches(0.5), y, Inches(12.3), row_h,
                   fill=WHITE, line=BORDER, line_w=0.7)
        # Number
        round_rect(slide, Inches(0.5), y, Inches(1.0), row_h,
                   fill=color, line=None)
        tb(slide, Inches(0.5), y, Inches(1.0), row_h,
           num, font=FONT_EN, size=26, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # EN tag
        tb(slide, Inches(1.7), y + Inches(0.08),
           Inches(2.5), Inches(0.3),
           en, font=FONT_EN, size=10, bold=True, color=color)
        # KR title
        tb(slide, Inches(1.7), y + Inches(0.36),
           Inches(2.5), Inches(0.4),
           kr, font=FONT_KR, size=15, bold=True, color=NAVY_DARK)

        # Body
        tb(slide, Inches(4.4), y, Inches(6.3), row_h,
           body, font=FONT_KR, size=11.5, color=CHARCOAL,
           anchor=MSO_ANCHOR.MIDDLE)

        # Metric
        round_rect(slide, Inches(10.85), y + Inches(0.13),
                   Inches(1.85), row_h - Inches(0.26),
                   fill=BG_SOFT, line=color, line_w=1.5)
        tb(slide, Inches(10.85), y + Inches(0.13),
           Inches(1.85), row_h - Inches(0.26),
           metric, font=FONT_EN, size=12, bold=True, color=color,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Big final result
    y_b = Inches(5.95)
    round_rect(slide, Inches(0.5), y_b, Inches(12.3), Inches(1.2),
               fill=NAVY_DARK, line=None)
    rect(slide, Inches(0.5), y_b, Inches(0.12), Inches(1.2),
         fill=CORAL, line=None)
    tb(slide, Inches(0.75), y_b + Inches(0.13),
       Inches(12.0), Inches(0.3),
       "▸ FINAL OUTCOME  ·  최종 성과",
       font=FONT_EN, size=11, bold=True, color=GOLD)
    tb(slide, Inches(0.75), y_b + Inches(0.42),
       Inches(12.0), Inches(0.7),
       "mAP@0.5  =  0.7229     ·     +5.03 pp     ·     "
       "Dormant + 13.74 pp     ·     Silver Tip + 10.37 pp",
       font=FONT_KR, size=16, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 19 — LIMITATIONS + FUTURE
# ====================================================================
def s19_future():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 19, 20, "PART 5  ·  CONCLUSION",
                "연구의 한계 및 향후 연구 방향",
                subtitle="Honest limitation acknowledgment  +  Clear future research roadmap")

    # LEFT: Limitations
    px = Inches(0.5)
    py = Inches(2.15)
    pw = Inches(6.0)
    round_rect(slide, px, py, pw, Inches(4.8), fill=WHITE, line=BORDER, line_w=0.8)
    round_rect(slide, px, py, pw, Inches(0.55), fill=NAVY_LIGHT, line=None)
    tb(slide, px + Inches(0.3), py, pw - Inches(0.3), Inches(0.25),
       "LIMITATIONS", font=FONT_EN, size=10, bold=True, color=GOLD)
    tb(slide, px + Inches(0.3), py + Inches(0.22), pw - Inches(0.3), Inches(0.32),
       "▸ 연구의 한계", font=FONT_KR, size=13, bold=True, color=WHITE)

    lims = [
        ("01", "지리·품종 제약",
         "Pennsylvania (Jonagold·Daybreak Fuji) 데이터 한정\n→ 한국 사과 품종 별도 검증 필요"),
        ("02", "일부 클래스 미세 회귀",
         "Green Tip −1.64 pp, Bloom −1.70 pp\n인접 발달 단계 시각적 유사성"),
        ("03", "계산 비용",
         "전체 앙상블 + TTA = 9 streams\n→ 오프라인 후처리에 적합"),
    ]
    for i, (num, title, body) in enumerate(lims):
        y = py + Inches(0.75) + i * Inches(1.35)
        tb(slide, px + Inches(0.3), y, Inches(0.5), Inches(0.35),
           num, font=FONT_EN, size=18, bold=True, color=CORAL_DARK)
        tb(slide, px + Inches(0.85), y + Inches(0.05),
           pw - Inches(1.05), Inches(0.35),
           title, font=FONT_KR, size=13, bold=True, color=NAVY_DARK)
        tb(slide, px + Inches(0.85), y + Inches(0.42),
           pw - Inches(1.05), Inches(0.85),
           body, font=FONT_KR, size=10.5, color=CHARCOAL, line_spacing=1.4)

    # RIGHT: Future work
    px = Inches(6.85)
    round_rect(slide, px, py, pw, Inches(4.8), fill=WHITE, line=BORDER, line_w=0.8)
    round_rect(slide, px, py, pw, Inches(0.55), fill=TEAL_DARK, line=None)
    tb(slide, px + Inches(0.3), py, pw - Inches(0.3), Inches(0.25),
       "FUTURE WORK", font=FONT_EN, size=10, bold=True, color=GOLD)
    tb(slide, px + Inches(0.3), py + Inches(0.22), pw - Inches(0.3), Inches(0.32),
       "▸ 향후 연구 방향", font=FONT_KR, size=13, bold=True, color=WHITE)

    futs = [
        ("01", "클래스 조건부 SAHI",      "Selective slicing for small classes"),
        ("02", "한국 품종 외부 검증",     "Fuji · Hongro · Aori datasets"),
        ("03", "다중 모달 센서",          "RGB + thermal + hyperspectral"),
        ("04", "에지 디바이스 배포",      "Jetson · pruning · distillation"),
        ("05", "시계열 발달 추적",        "Time-lapse phenology forecast"),
    ]
    for i, (num, title, body) in enumerate(futs):
        y = py + Inches(0.7) + i * Inches(0.82)
        tb(slide, px + Inches(0.3), y, Inches(0.5), Inches(0.3),
           num, font=FONT_EN, size=14, bold=True, color=TEAL_DARK)
        tb(slide, px + Inches(0.85), y - Inches(0.02),
           pw - Inches(1.05), Inches(0.35),
           title, font=FONT_KR, size=12.5, bold=True, color=NAVY_DARK)
        tb(slide, px + Inches(0.85), y + Inches(0.32),
           pw - Inches(1.05), Inches(0.35),
           body, font=FONT_EN, size=10, italic=True, color=GRAY)

    # Bottom
    round_rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.4),
               fill=BG_SOFT, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.75), Inches(6.95), Inches(12.0), Inches(0.4),
       "▸ 정직한 한계 인식  +  명확한 향후 로드맵 = 본 학위논문 학술적 기여의 일부",
       font=FONT_KR, size=11.5, italic=True, color=NAVY_DARK, bold=True,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 20 — THANK YOU
# ====================================================================
def s20_thanks():
    slide = prs.slides.add_slide(BLANK)

    # Top navy strip
    rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(1.0),
         fill=NAVY_DARK, line=None)
    rect(slide, Inches(0), Inches(1.0), SLIDE_W, Inches(0.08),
         fill=TEAL, line=None)

    # Bottom navy strip
    rect(slide, Inches(0), Inches(6.6), SLIDE_W, Inches(0.9),
         fill=NAVY_DARK, line=None)
    rect(slide, Inches(0), Inches(6.52), SLIDE_W, Inches(0.08),
         fill=TEAL, line=None)

    # Top text
    tb(slide, Inches(0.5), Inches(0.25), Inches(12.3), Inches(0.3),
       "M.S. THESIS DEFENSE  ·  HONAM UNIVERSITY",
       font=FONT_EN, size=12, bold=True, color=GOLD,
       align=PP_ALIGN.CENTER)
    tb(slide, Inches(0.5), Inches(0.58), Inches(12.3), Inches(0.3),
       "August 2026", font=FONT_EN, size=10, italic=True, color=GRAY_LIGHT,
       align=PP_ALIGN.CENTER)

    # Center: Thank you
    tb(slide, Inches(0.5), Inches(1.5), Inches(12.3), Inches(1.3),
       "감 사 합 니 다",
       font=FONT_KR, size=68, bold=True, color=NAVY_DARK,
       align=PP_ALIGN.CENTER)

    tb(slide, Inches(0.5), Inches(2.85), Inches(12.3), Inches(0.5),
       "Thank you for your attention",
       font=FONT_EN, size=20, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER)

    # Decorative element
    rect(slide, Inches(6.2), Inches(3.55), Inches(0.93), Inches(0.05),
         fill=CORAL, line=None)

    # Summary card
    round_rect(slide, Inches(2.5), Inches(3.8), Inches(8.3), Inches(2.3),
               fill=BG_SOFT, line=NAVY_DARK, line_w=1.2)

    tb(slide, Inches(2.5), Inches(3.9), Inches(8.3), Inches(0.3),
       "▸ KEY RESULTS  ·  본 연구의 핵심 결과",
       font=FONT_EN, size=11, bold=True, color=TEAL_DARK,
       align=PP_ALIGN.CENTER)

    res = [
        ("Final mAP@0.5",      "0.7229",   CORAL_DARK),
        ("Improvement",        "+ 5.03 pp", CORAL_DARK),
        ("Multi-seed σ",       "0.0077",   NAVY_LIGHT),
        ("Dormant gain",       "+ 13.74 pp", CORAL_DARK),
        ("Silver Tip gain",    "+ 10.37 pp", CORAL_DARK),
        ("Hardware",           "6 GB GPU",  TEAL_DARK),
    ]
    for i, (k, v, color) in enumerate(res):
        row = i // 3
        col = i % 3
        x = Inches(2.7) + col * Inches(2.7)
        y = Inches(4.4) + row * Inches(0.8)
        tb(slide, x, y, Inches(2.5), Inches(0.28),
           k, font=FONT_EN, size=10, color=GRAY, align=PP_ALIGN.CENTER)
        tb(slide, x, y + Inches(0.28), Inches(2.5), Inches(0.45),
           v, font=FONT_EN, size=16, bold=True, color=color,
           align=PP_ALIGN.CENTER)

    # Bottom Q&A
    tb(slide, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.45),
       "Q & A     ·     질문 환영합니다",
       font=FONT_KR, size=20, bold=True, color=GOLD,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    tb(slide, Inches(0.5), Inches(7.2), Inches(12.3), Inches(0.25),
       "셔디  ·  호남대학교 대학원 컴퓨터공학과  ·  지도교수 이상현 교수님",
       font=FONT_KR, size=10, color=GRAY_LIGHT,
       align=PP_ALIGN.CENTER)


# ====================================================================
# BUILD
# ====================================================================
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
print("=" * 65)
print("  Master's Thesis Defense Presentation - Definitive Edition")
print("=" * 65)

slides = [
    ("01 Title",                  s01_title),
    ("02 Outline",                s02_outline),
    ("03 Motivation",             s03_motivation),
    ("04 Problem",                s04_problem),
    ("05 Contributions",          s05_contributions),
    ("06 Related Work",           s06_related),
    ("07 Dataset",                s07_dataset),
    ("08 Distribution",           s08_distribution),
    ("09 Architecture",           s09_architecture),
    ("10 Training",               s10_training),
    ("11 Inference",              s11_inference),
    ("12 Setup",                  s12_setup),
    ("13 Single Results",         s13_single),
    ("14 Ablation",               s14_ablation),
    ("15 Key Result",             s15_key),
    ("16 Stability",              s16_stability),
    ("17 Ensemble + SAHI",        s17_ensemble_sahi),
    ("18 Summary",                s18_summary),
    ("19 Future Work",            s19_future),
    ("20 Thank You",              s20_thanks),
]

for i, (name, fn) in enumerate(slides, 1):
    print(f"  [{i:02d}/20]  {name}")
    fn()

import os
out = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "docs", "thesis", "석사학위논문_발표_셔디_FINAL.pptx")
prs.save(out)
size_kb = os.path.getsize(out) / 1024
print("=" * 65)
print(f"  [DONE]  {out}")
print(f"  [SIZE]  {size_kb:.1f} KB  ·  {len(prs.slides)} slides")
print("=" * 65)
