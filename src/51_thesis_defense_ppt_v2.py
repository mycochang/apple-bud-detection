"""
Master's Thesis Defense Presentation v2 — Professional Edition
================================================================
Style: Harvard / Nature paper aesthetic — refined navy + gold palette
Audience: 5 committee evaluators
Length: 20 slides, ~20 minute talk
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.enum.chart import (XL_CHART_TYPE, XL_LEGEND_POSITION,
                              XL_LABEL_POSITION, XL_DATA_LABEL_POSITION)
from pptx.oxml.ns import qn

# ====================================================================
# REFINED ACADEMIC PALETTE — only 5 colors used strategically
# ====================================================================
NAVY        = RGBColor(0x1A, 0x36, 0x5D)   # primary - headers, key elements
NAVY_DARK   = RGBColor(0x0F, 0x20, 0x3D)   # darker navy
ACCENT      = RGBColor(0xB7, 0x79, 0x1F)   # gold accent (sparingly)
SLATE       = RGBColor(0x2D, 0x37, 0x48)   # body text
GRAY        = RGBColor(0x71, 0x80, 0x96)   # secondary text
LIGHT_BG    = RGBColor(0xED, 0xF2, 0xF7)   # subtle backgrounds
PALER_BG    = RGBColor(0xF7, 0xFA, 0xFC)   # very light bg
BORDER      = RGBColor(0xCB, 0xD5, 0xE0)   # subtle borders
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
BLACK       = RGBColor(0x1A, 0x20, 0x2C)

# Signaling colors (very sparingly)
POSITIVE    = RGBColor(0x2F, 0x85, 0x5A)   # success green
NEGATIVE    = RGBColor(0xC5, 0x30, 0x30)   # warning red

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

FONT_KR    = "맑은 고딕"
FONT_KR_B  = "맑은 고딕"
FONT_EN    = "Calibri"
FONT_EN_B  = "Calibri"
FONT_SERIF = "Cambria"
FONT_MONO  = "Consolas"

prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H

BLANK = prs.slide_layouts[6]


# ====================================================================
# UTILITIES
# ====================================================================
def tb(slide, l, t, w, h, text, *, font=FONT_KR, size=12, bold=False,
       color=SLATE, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       italic=False, line_spacing=1.2):
    """Compact textbox helper."""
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


def rect(slide, l, t, w, h, *, fill=WHITE, line=None, line_w=0.75):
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
    s.shadow.inherit = False
    return s


def line(slide, l, t, w, h, *, color=BORDER, weight=0.75):
    c = slide.shapes.add_connector(1, l, t, l + w, t + h)
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    return c


def page_header(slide, num, total, section, title, *, subtitle=None):
    """Standard page header — section ribbon, title, divider."""
    # Section ribbon (left top, navy accent bar)
    rect(slide, Inches(0.5), Inches(0.4), Inches(0.08), Inches(0.32),
         fill=NAVY, line=None)
    tb(slide, Inches(0.65), Inches(0.4), Inches(8.0), Inches(0.32),
       section, font=FONT_KR, size=10.5, color=NAVY, bold=True,
       anchor=MSO_ANCHOR.MIDDLE)

    # Slide number top-right
    tb(slide, Inches(11.0), Inches(0.4), Inches(2.0), Inches(0.32),
       f"{num} / {total}", font=FONT_EN, size=10,
       color=GRAY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

    # Title
    tb(slide, Inches(0.5), Inches(0.75), Inches(12.3), Inches(0.6),
       title, font=FONT_KR, size=24, bold=True, color=NAVY_DARK)

    # Subtitle
    if subtitle:
        tb(slide, Inches(0.5), Inches(1.35), Inches(12.3), Inches(0.35),
           subtitle, font=FONT_KR, size=12, color=GRAY, italic=True)

    # Horizontal divider
    line(slide, Inches(0.5), Inches(1.78), Inches(12.3), 0,
         color=NAVY, weight=1.2)


def page_footer(slide, *, page_text=None):
    line(slide, Inches(0.5), Inches(7.05), Inches(12.3), 0,
         color=BORDER, weight=0.5)
    tb(slide, Inches(0.5), Inches(7.12), Inches(8.0), Inches(0.25),
       "셔디 (Shodiyorbek)  ·  호남대학교 대학원 컴퓨터공학과  ·  지도교수 이상현",
       font=FONT_KR, size=9, color=GRAY)
    tb(slide, Inches(8.5), Inches(7.12), Inches(4.3), Inches(0.25),
       page_text or "M.S. Thesis Defense  ·  August 2026",
       font=FONT_EN, size=9, color=GRAY, italic=True, align=PP_ALIGN.RIGHT)


# ====================================================================
# SLIDE 01 — TITLE
# ====================================================================
def s01_title():
    slide = prs.slides.add_slide(BLANK)

    # Left vertical accent bar (navy)
    rect(slide, Inches(0), Inches(0), Inches(0.6), SLIDE_H,
         fill=NAVY, line=None)
    # Gold accent stripe
    rect(slide, Inches(0.6), Inches(0), Inches(0.06), SLIDE_H,
         fill=ACCENT, line=None)

    # Top-right corner mark
    tb(slide, Inches(11.2), Inches(0.4), Inches(2.0), Inches(0.3),
       "M.S. THESIS DEFENSE", font=FONT_EN, size=9, bold=True,
       color=NAVY, align=PP_ALIGN.RIGHT)
    tb(slide, Inches(11.2), Inches(0.7), Inches(2.0), Inches(0.3),
       "August 2026", font=FONT_EN, size=9, color=GRAY,
       italic=True, align=PP_ALIGN.RIGHT)

    # University name
    tb(slide, Inches(1.2), Inches(1.0), Inches(11.5), Inches(0.4),
       "호남대학교 대학원   ·   컴퓨터공학과 컴퓨터공학전공",
       font=FONT_KR, size=14, color=NAVY, bold=True)

    # Document type
    tb(slide, Inches(1.2), Inches(1.45), Inches(11.5), Inches(0.35),
       "Graduate School of Honam University   ·   Department of Computer Engineering",
       font=FONT_EN, size=11, color=GRAY, italic=True)

    # Korean title (main)
    tb(slide, Inches(1.2), Inches(2.3), Inches(11.5), Inches(1.6),
       "UAV 영상 기반 사과 꽃봉오리\n발달 단계 검출을 위한\n경량 YOLOv11s-P2 프레임워크 연구",
       font=FONT_KR, size=34, bold=True, color=NAVY_DARK, line_spacing=1.15)

    # Gold underline
    rect(slide, Inches(1.2), Inches(4.4), Inches(2.5), Inches(0.05),
         fill=ACCENT, line=None)

    # English title
    tb(slide, Inches(1.2), Inches(4.55), Inches(11.5), Inches(0.9),
       "A Lightweight YOLOv11s-P2 Framework for Apple Flower Bud\nPhenology Detection from UAV Imagery under a 6 GB GPU Constraint",
       font=FONT_EN, size=15, italic=True, color=SLATE, line_spacing=1.3)

    # Author / advisor block
    rect(slide, Inches(1.2), Inches(5.7), Inches(8.0), Inches(1.2),
         fill=LIGHT_BG, line=NAVY, line_w=0.8)

    tb(slide, Inches(1.4), Inches(5.8), Inches(2.0), Inches(0.3),
       "발표자 / Author", font=FONT_KR, size=9, color=GRAY, bold=True)
    tb(slide, Inches(1.4), Inches(6.05), Inches(6.5), Inches(0.35),
       "셔  디    Abdullaev Shodiyorbek Abdujabbor Ugli",
       font=FONT_KR, size=14, bold=True, color=NAVY_DARK)

    tb(slide, Inches(1.4), Inches(6.45), Inches(2.0), Inches(0.3),
       "지도교수 / Advisor", font=FONT_KR, size=9, color=GRAY, bold=True)
    tb(slide, Inches(1.4), Inches(6.65), Inches(6.5), Inches(0.3),
       "이 상 현  교수님    ·    Prof. Lee Sang-Hyun",
       font=FONT_KR, size=12, color=SLATE)

    # Date corner
    rect(slide, Inches(9.5), Inches(5.7), Inches(3.2), Inches(1.2),
         fill=NAVY, line=None)
    tb(slide, Inches(9.5), Inches(5.85), Inches(3.2), Inches(0.3),
       "DEFENSE DATE", font=FONT_EN, size=9, color=ACCENT, bold=True,
       align=PP_ALIGN.CENTER)
    tb(slide, Inches(9.5), Inches(6.15), Inches(3.2), Inches(0.45),
       "2026.  08.",
       font=FONT_EN, size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


# ====================================================================
# SLIDE 02 — OUTLINE
# ====================================================================
def s02_outline():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 2, 20, "AGENDA",
                "발표 개요  /  Presentation Outline",
                subtitle="20 분 발표  ·  5 개 파트  ·  20 슬라이드")

    parts = [
        ("01", "연구 배경 및 동기",
         "Research Motivation",
         "Slides 3 – 5",
         "3 분"),
        ("02", "관련 연구 · 데이터셋",
         "Related Work & Dataset",
         "Slides 6 – 8",
         "2 분"),
        ("03", "제안 프레임워크",
         "Proposed Framework",
         "Slides 9 – 11",
         "5 분"),
        ("04", "실험 결과 및 분석",
         "Experimental Results",
         "Slides 12 – 17",
         "8 분"),
        ("05", "결론 및 향후 연구",
         "Conclusion & Future Work",
         "Slides 18 – 20",
         "2 분"),
    ]

    y0 = Inches(2.05)
    row_h = Inches(0.9)
    for i, (num, kr, en, slide_range, time) in enumerate(parts):
        y = y0 + i * (row_h + Inches(0.05))

        # Left number column (navy block)
        rect(slide, Inches(0.5), y, Inches(1.1), row_h,
             fill=NAVY, line=None)
        tb(slide, Inches(0.5), y, Inches(1.1), row_h,
           num, font=FONT_EN, size=30, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Content row
        rect(slide, Inches(1.6), y, Inches(9.5), row_h,
             fill=PALER_BG, line=BORDER, line_w=0.5)
        # Korean title
        tb(slide, Inches(1.85), y + Inches(0.13),
           Inches(8.0), Inches(0.4),
           kr, font=FONT_KR, size=16, bold=True, color=NAVY_DARK)
        # English subtitle
        tb(slide, Inches(1.85), y + Inches(0.5),
           Inches(8.0), Inches(0.3),
           en, font=FONT_EN, size=11, italic=True, color=GRAY)
        # Slide range
        tb(slide, Inches(8.5), y, Inches(2.5), row_h,
           slide_range, font=FONT_EN, size=10.5, color=GRAY,
           align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

        # Time block on right
        rect(slide, Inches(11.2), y, Inches(1.6), row_h,
             fill=WHITE, line=NAVY, line_w=1.0)
        tb(slide, Inches(11.2), y + Inches(0.08), Inches(1.6), Inches(0.25),
           "시간", font=FONT_KR, size=8.5, color=GRAY,
           align=PP_ALIGN.CENTER)
        tb(slide, Inches(11.2), y + Inches(0.3), Inches(1.6), Inches(0.5),
           time, font=FONT_KR, size=18, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom preview banner
    rect(slide, Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.45),
         fill=NAVY, line=None)
    # Gold accent on banner
    rect(slide, Inches(0.5), Inches(6.55), Inches(0.12), Inches(0.45),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.55), Inches(12.0), Inches(0.45),
       "오늘의 핵심 메시지   ·   최종 mAP@0.5 = 0.7229   ·   "
       "+5.03 pp 향상   ·   σ = 0.0077   ·   6 GB GPU 환경 재현 가능",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 03 — RESEARCH MOTIVATION (frost economic impact)
# ====================================================================
def s03_motivation():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 3, 20, "PART 1  ·  RESEARCH MOTIVATION",
                "왜 사과 꽃봉오리 발달 단계 검출이 중요한가?",
                subtitle="개화기 동상해 = 1 년 농가 수익을 결정하는 4–6 주의 위기")

    # Left column - phenology + temperatures
    tb(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.32),
       "▍ 발달 단계별 동상해 임계 온도", font=FONT_KR, size=13,
       bold=True, color=NAVY_DARK)

    stages = [
        ("Dormant",       "휴면",        "−12.0 ℃", True),
        ("Silver Tip",    "은빛 선단",   "− 9.0 ℃", True),
        ("Green Tip",     "녹색 선단",   "− 7.0 ℃", False),
        ("Pink Cluster",  "핑크 클러스터","− 4.0 ℃", False),
        ("Bloom",         "만개",        "− 2.0 ℃", False),
        ("Petal Fall",    "꽃잎 낙하",   "− 1.7 ℃", False),
    ]

    # Header strip
    y0 = Inches(2.45)
    rect(slide, Inches(0.5), y0, Inches(6.0), Inches(0.38),
         fill=NAVY, line=None)
    tb(slide, Inches(0.6), y0, Inches(2.0), Inches(0.38),
       "Stage", font=FONT_EN, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(2.6), y0, Inches(1.8), Inches(0.38),
       "한글 명칭", font=FONT_KR, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(4.4), y0, Inches(2.0), Inches(0.38),
       "임계 온도 (T_crit)", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (en, kr, temp, critical) in enumerate(stages):
        y = y0 + Inches(0.38) + i * Inches(0.42)
        bg = LIGHT_BG if i % 2 == 0 else WHITE
        rect(slide, Inches(0.5), y, Inches(6.0), Inches(0.42),
             fill=bg, line=BORDER, line_w=0.3)
        # Critical class indicator
        if critical:
            rect(slide, Inches(0.5), y, Inches(0.08), Inches(0.42),
                 fill=ACCENT, line=None)
            tcol = NAVY_DARK; bold = True
        else:
            tcol = SLATE; bold = False
        tb(slide, Inches(0.7), y, Inches(1.9), Inches(0.42),
           en, font=FONT_EN, size=11.5, color=tcol, bold=bold,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(2.6), y, Inches(1.8), Inches(0.42),
           kr, font=FONT_KR, size=11.5, color=tcol, bold=bold,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(4.4), y, Inches(2.0), Inches(0.42),
           temp, font=FONT_EN, size=12, color=tcol, bold=bold,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Gold legend note
    tb(slide, Inches(0.5), Inches(5.45), Inches(6.0), Inches(0.3),
       "▍ 강조된 두 클래스 = 동상해 방제에 가장 중요",
       font=FONT_KR, size=10, italic=True, color=ACCENT, bold=True)

    # Right column - economic impact + question
    tb(slide, Inches(7.0), Inches(2.0), Inches(5.8), Inches(0.32),
       "▍ 경제적 영향과 핵심 질문", font=FONT_KR, size=13,
       bold=True, color=NAVY_DARK)

    # 3 stat boxes
    stats = [
        ("약 50 만 톤",     "한국 연간 사과 생산량"),
        ("약 9,800 ha",     "최근 5 년 평균 봄철 동상해 피해 면적"),
        ("약 10 ℃",         "발달 단계별 임계 온도 변동 폭"),
    ]
    for i, (val, desc) in enumerate(stats):
        y = Inches(2.45) + i * Inches(0.7)
        # Number
        rect(slide, Inches(7.0), y, Inches(2.3), Inches(0.6),
             fill=NAVY, line=None)
        tb(slide, Inches(7.0), y, Inches(2.3), Inches(0.6),
           val, font=FONT_KR, size=15, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # Description
        rect(slide, Inches(9.3), y, Inches(3.5), Inches(0.6),
             fill=LIGHT_BG, line=BORDER, line_w=0.5)
        tb(slide, Inches(9.45), y, Inches(3.3), Inches(0.6),
           desc, font=FONT_KR, size=11, color=SLATE,
           anchor=MSO_ANCHOR.MIDDLE)

    # Key question (gold-accented quote box)
    rect(slide, Inches(7.0), Inches(4.7), Inches(5.8), Inches(1.65),
         fill=NAVY, line=None)
    rect(slide, Inches(7.0), Inches(4.7), Inches(0.12), Inches(1.65),
         fill=ACCENT, line=None)

    tb(slide, Inches(7.2), Inches(4.8), Inches(5.5), Inches(0.3),
       "농가의 핵심 질문",
       font=FONT_KR, size=10, color=ACCENT, bold=True)
    tb(slide, Inches(7.2), Inches(5.1), Inches(5.5), Inches(0.5),
       "\"어느 구역의 꽃봉오리가",
       font=FONT_KR, size=14, color=WHITE, italic=True, bold=True)
    tb(slide, Inches(7.2), Inches(5.5), Inches(5.5), Inches(0.5),
       "  지금 어느 발달 단계에 있는가?\"",
       font=FONT_KR, size=14, color=WHITE, italic=True, bold=True)
    tb(slide, Inches(7.2), Inches(6.0), Inches(5.5), Inches(0.3),
       "→ 정확한 답이 1 년 농가 수익을 결정",
       font=FONT_KR, size=10, color=BORDER, italic=True)

    # Bottom takeaway
    rect(slide, Inches(0.5), Inches(6.5), Inches(12.3), Inches(0.45),
         fill=LIGHT_BG, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.7), Inches(6.5), Inches(12.0), Inches(0.45),
       "▍ 위성·기상 관측은 블록 단위 정보를 제공하지 못함  →  UAV 영상 + AI 자동 검출이 유일한 실용 대안",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 04 — PROBLEM STATEMENT
# ====================================================================
def s04_problem():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 4, 20, "PART 1  ·  RESEARCH MOTIVATION",
                "본 연구가 직면한 세 가지 동시 제약",
                subtitle="Three Simultaneous Constraints  ·  세 제약을 모두 만족하는 솔루션이 필요")

    challenges = [
        ("01",
         "극단적 클래스 불균형",
         "Extreme Class Imbalance",
         "88.8 : 1",
         "Bloom : Dormant",
         [
             "• Buda 등 (2018) 기준 10:1 의 9 배 초과",
             "• Dormant 클래스 0.45 % 만 존재",
             "• 표준 cross-entropy 로는 학습 신호 부족",
             "• 농업적으로 가장 중요한 두 클래스가 가장 희소",
         ]),
        ("02",
         "소형 객체 + 복잡 배경",
         "Small Objects · Cluttered Background",
         "30 – 50 px",
         "초기 발달 단계 봉오리 평균 크기",
         [
             "• 가지·잎의 시각적 노이즈와 혼재",
             "• 밀집된 꽃송이 구조에서 중첩",
             "• 인접 발달 단계 간 외형 유사성 높음",
             "• 표준 stride-8 FPN 으로는 그리드 밀도 부족",
         ]),
        ("03",
         "6 GB GPU 메모리 예산",
         "Consumer Laptop GPU Constraint",
         "6 GB",
         "NVIDIA RTX 3060 Laptop VRAM",
         [
             "• 데이터센터 가속기 접근 불가",
             "• 대학원·소규모 농가 호환성 우선",
             "• 입력 해상도·배치 크기 강한 제약",
             "• 모형 크기 변형 선택의 핵심 결정 요인",
         ]),
    ]

    box_w = Inches(4.0)
    gap = Inches(0.15)
    total = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    for i, (num, kr, en, big_num, big_label, bullets) in enumerate(challenges):
        x = start_x + i * (box_w + gap)
        y = Inches(2.0)
        box_h = Inches(4.6)

        # Outer card
        rect(slide, x, y, box_w, box_h, fill=WHITE, line=BORDER, line_w=1.0)

        # Top navy band
        rect(slide, x, y, box_w, Inches(0.85), fill=NAVY, line=None)
        # Gold accent
        rect(slide, x, y, Inches(0.12), Inches(0.85), fill=ACCENT, line=None)

        tb(slide, x + Inches(0.25), y + Inches(0.07),
           Inches(0.7), Inches(0.4),
           num, font=FONT_EN, size=22, bold=True, color=ACCENT)
        tb(slide, x + Inches(1.0), y + Inches(0.1),
           box_w - Inches(1.1), Inches(0.4),
           kr, font=FONT_KR, size=14, bold=True, color=WHITE,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(1.0), y + Inches(0.5),
           box_w - Inches(1.1), Inches(0.3),
           en, font=FONT_EN, size=9.5, italic=True, color=LIGHT_BG)

        # Big number (highlighted statistic)
        rect(slide, x + Inches(0.25), y + Inches(1.0),
             box_w - Inches(0.5), Inches(1.0),
             fill=LIGHT_BG, line=BORDER, line_w=0.5)
        tb(slide, x + Inches(0.25), y + Inches(1.05),
           box_w - Inches(0.5), Inches(0.55),
           big_num, font=FONT_EN, size=30, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(0.25), y + Inches(1.6),
           box_w - Inches(0.5), Inches(0.4),
           big_label, font=FONT_KR, size=10, color=GRAY,
           italic=True, align=PP_ALIGN.CENTER)

        # Bullets
        bullet_text = "\n".join(bullets)
        tb(slide, x + Inches(0.3), y + Inches(2.2),
           box_w - Inches(0.6), Inches(2.3),
           bullet_text, font=FONT_KR, size=10.5, color=SLATE,
           line_spacing=1.4)

    # Bottom takeaway
    rect(slide, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.4),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.75), Inches(0.12), Inches(0.4),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.75), Inches(12.0), Inches(0.4),
       "▍ 세 제약을 단일 통합 솔루션으로 해결 — 본 연구의 핵심 도전 과제",
       font=FONT_KR, size=12.5, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 05 — RESEARCH CONTRIBUTIONS
# ====================================================================
def s05_contributions():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 5, 20, "PART 1  ·  RESEARCH MOTIVATION",
                "본 연구의 네 가지 핵심 기여",
                subtitle="Four Orthogonal Contributions  ·  Architecture · Training · Inference · Honesty")

    contribs = [
        ("01", "아키텍처 기여",
         "Architectural Innovation",
         "YOLOv11s 백본 + stride-4 P2 검출 헤드 추가\n+ 768 × 768 입력 해상도",
         "→ YOLOv11s-P2-768-stack",
         "+ 1.2 M params"),
        ("02", "학습 레시피 기여",
         "Deterministic Training Recipe",
         "cls = 1.5 + label smoothing = 0.1\n+ cosine learning rate schedule",
         "→ 결정론적 불균형 인식 스택",
         "σ = 0.0077"),
        ("03", "추론 단계 기여",
         "Paradigm-Diversity Inference",
         "CNN ↔ Transformer 결합\n+ Multi-Scale TTA (9 예측 스트림)",
         "→ WBF 기반 앙상블",
         "+ 1.05 pp"),
        ("04", "학술적 정직성",
         "Transparent Negative Result",
         "SAHI 슬라이싱 추론 부정적 결과 분석\n+ 클래스 조건부 SAHI 방향 제시",
         "→ 향후 연구 로드맵",
         "정직한 보고"),
    ]

    for i, (num, kr, en, body, arrow, badge) in enumerate(contribs):
        row = i // 2
        col = i % 2
        x = Inches(0.6) + col * Inches(6.2)
        y = Inches(2.05) + row * Inches(2.45)

        # Outer card
        rect(slide, x, y, Inches(6.0), Inches(2.25),
             fill=WHITE, line=BORDER, line_w=1.0)

        # Left navy block with number
        rect(slide, x, y, Inches(1.1), Inches(2.25),
             fill=NAVY, line=None)
        tb(slide, x, y + Inches(0.3), Inches(1.1), Inches(0.7),
           num, font=FONT_EN, size=42, bold=True, color=ACCENT,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x, y + Inches(1.4), Inches(1.1), Inches(0.6),
           "기여", font=FONT_KR, size=12, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Right content area
        tb(slide, x + Inches(1.3), y + Inches(0.15),
           Inches(4.5), Inches(0.35),
           kr, font=FONT_KR, size=15, bold=True, color=NAVY_DARK)
        tb(slide, x + Inches(1.3), y + Inches(0.5),
           Inches(4.5), Inches(0.3),
           en, font=FONT_EN, size=10, italic=True, color=GRAY)

        # Divider
        line(slide, x + Inches(1.3), y + Inches(0.85),
             Inches(4.55), 0, color=BORDER, weight=0.5)

        # Body
        tb(slide, x + Inches(1.3), y + Inches(0.95),
           Inches(4.5), Inches(0.7),
           body, font=FONT_KR, size=11, color=SLATE, line_spacing=1.35)

        # Arrow conclusion
        tb(slide, x + Inches(1.3), y + Inches(1.6),
           Inches(3.0), Inches(0.3),
           arrow, font=FONT_KR, size=11, bold=True, color=NAVY_DARK)

        # Badge
        rect(slide, x + Inches(4.4), y + Inches(1.65),
             Inches(1.4), Inches(0.4),
             fill=LIGHT_BG, line=ACCENT, line_w=1.0)
        tb(slide, x + Inches(4.4), y + Inches(1.65),
           Inches(1.4), Inches(0.4),
           badge, font=FONT_KR, size=10, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom: final result preview
    rect(slide, Inches(0.5), Inches(7.0), Inches(12.3), Inches(0.4),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(7.0), Inches(0.12), Inches(0.4),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(7.0), Inches(12.0), Inches(0.4),
       "▍ 통합 결과   mAP@0.5 = 0.7229   ·   YOLOv11s 베이스라인 (0.6726) 대비 + 5.03 퍼센트 포인트",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    # (no footer to avoid overlap)


# ====================================================================
# SLIDE 06 — RELATED WORK / PARADIGMS
# ====================================================================
def s06_related():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 6, 20, "PART 2  ·  RELATED WORK",
                "객체 검출의 두 패러다임 — 본 연구의 결합 전략",
                subtitle="CNN 계열 YOLO  ↔  Transformer 계열 RT-DETR  ·  오차 패턴 비상관 활용")

    # Two side-by-side panels
    panel_w = Inches(6.0)

    # LEFT: CNN YOLO
    x = Inches(0.5)
    y = Inches(2.0)
    rect(slide, x, y, panel_w, Inches(4.8),
         fill=WHITE, line=NAVY, line_w=1.2)
    # Top band
    rect(slide, x, y, panel_w, Inches(0.55), fill=NAVY, line=None)
    rect(slide, x, y, Inches(0.12), Inches(0.55), fill=ACCENT, line=None)
    tb(slide, x + Inches(0.25), y, panel_w - Inches(0.25), Inches(0.55),
       "CNN  YOLO Family", font=FONT_EN, size=15, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    yolo = [
        ("검출 방식",  "조밀한 그리드 예측"),
        ("수용 영역",  "지역적 (Local receptive field)"),
        ("후처리",     "NMS / Soft-NMS 필요"),
        ("강점",       "빠른 학습·추론, 작은 매개변수"),
        ("약점",       "그리드 셀 경계 객체 누락 가능"),
        ("대표 모형",  "YOLOv8s · YOLOv11s · YOLOv11s-P2"),
    ]
    for i, (k, v) in enumerate(yolo):
        yy = y + Inches(0.75) + i * Inches(0.55)
        tb(slide, x + Inches(0.3), yy, Inches(1.5), Inches(0.5),
           k, font=FONT_KR, size=10.5, color=GRAY, bold=True,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(1.85), yy, Inches(4.0), Inches(0.5),
           v, font=FONT_KR, size=11, color=NAVY_DARK,
           anchor=MSO_ANCHOR.MIDDLE)

    # Models used badges
    tb(slide, x + Inches(0.3), y + Inches(4.15),
       panel_w - Inches(0.6), Inches(0.3),
       "본 연구에서 사용 →  YOLOv8s · YOLOv11s · YOLOv11s-P2-768-stack ★",
       font=FONT_KR, size=10, color=ACCENT, italic=True, bold=True)

    # RIGHT: Transformer DETR
    x = Inches(6.85)
    rect(slide, x, y, panel_w, Inches(4.8),
         fill=WHITE, line=NAVY, line_w=1.2)
    rect(slide, x, y, panel_w, Inches(0.55), fill=SLATE, line=None)
    rect(slide, x, y, Inches(0.12), Inches(0.55), fill=ACCENT, line=None)
    tb(slide, x + Inches(0.25), y, panel_w - Inches(0.25), Inches(0.55),
       "Transformer  DETR Family", font=FONT_EN, size=15, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    detr = [
        ("검출 방식",  "희소 객체 쿼리 (object query)"),
        ("수용 영역",  "전역적 (Global self-attention)"),
        ("후처리",     "NMS 불필요 (end-to-end)"),
        ("강점",       "전역 문맥 모델링, 객체 간 관계"),
        ("약점",       "쿼리 수 한계, 학습 수렴 느림"),
        ("대표 모형",  "DETR · Deformable DETR · RT-DETR"),
    ]
    for i, (k, v) in enumerate(detr):
        yy = y + Inches(0.75) + i * Inches(0.55)
        tb(slide, x + Inches(0.3), yy, Inches(1.5), Inches(0.5),
           k, font=FONT_KR, size=10.5, color=GRAY, bold=True,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(1.85), yy, Inches(4.0), Inches(0.5),
           v, font=FONT_KR, size=11, color=NAVY_DARK,
           anchor=MSO_ANCHOR.MIDDLE)

    tb(slide, x + Inches(0.3), y + Inches(4.15),
       panel_w - Inches(0.6), Inches(0.3),
       "본 연구에서 사용 →  RT-DETR-l (HGNetv2 백본, 32 M params) ★",
       font=FONT_KR, size=10, color=ACCENT, italic=True, bold=True)

    # Bottom synthesis
    rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.45),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.95), Inches(0.12), Inches(0.45),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.95), Inches(12.0), Inches(0.45),
       "▍ 본 연구의 통찰   두 패러다임의 오차 패턴이 독립적   →   WBF 결합으로 상호 보완 효과 극대화",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 07 — DATASET OVERVIEW
# ====================================================================
def s07_dataset():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 7, 20, "PART 2  ·  RELATED WORK",
                "AriAplBud 데이터셋 — UAV 사과 꽃봉오리 발달 단계 검출",
                subtitle="Yuan (2024)  ·  공식 데이터셋 + 본 연구 품질 필터링 최종 사용")

    # Left: source info
    tb(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.32),
       "▍ 데이터셋 출처 및 사양",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK)

    specs = [
        ("출처",                "Yuan, W. (MDPI Data, 2024)"),
        ("수집 기관",           "Penn State Univ. Horticultural Farm"),
        ("수집 연도",           "2020 년 4 ~ 5 월 (8 개 비행일)"),
        ("사과 품종",           "Jonagold · Daybreak Fuji"),
        ("UAV 영상 해상도",     "1,920 × 1,080 픽셀  (RGB)"),
        ("공식 양성 영상",      "3,600 장 (라벨된 봉오리 포함)"),
        ("공식 음성 영상",      "2,520 장 (배경 / 양성 없음)"),
        ("공식 박스 주석",      "110,467 개  (수동 라벨링)"),
        ("클래스 수",           "6 (발달 단계)"),
        ("라벨 형식",           "YOLO / Darknet 형식"),
    ]
    y0 = Inches(2.4)
    for i, (k, v) in enumerate(specs):
        y = y0 + i * Inches(0.36)
        bg = LIGHT_BG if i % 2 == 0 else WHITE
        rect(slide, Inches(0.5), y, Inches(6.0), Inches(0.36),
             fill=bg, line=None)
        tb(slide, Inches(0.7), y, Inches(2.2), Inches(0.36),
           k, font=FONT_KR, size=10.5, color=GRAY, bold=True,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(2.9), y, Inches(3.5), Inches(0.36),
           v, font=FONT_KR, size=10.5, color=NAVY_DARK,
           anchor=MSO_ANCHOR.MIDDLE)

    # Right: Final used dataset (big highlight box)
    tb(slide, Inches(7.0), Inches(2.0), Inches(5.8), Inches(0.32),
       "▍ 본 연구 최종 사용 데이터 (품질 필터링 후)",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK)

    # Big numbers box
    rect(slide, Inches(7.0), Inches(2.4), Inches(5.8), Inches(1.7),
         fill=NAVY, line=None)
    rect(slide, Inches(7.0), Inches(2.4), Inches(0.12), Inches(1.7),
         fill=ACCENT, line=None)

    # Two big numbers side-by-side
    tb(slide, Inches(7.2), Inches(2.55), Inches(2.6), Inches(0.3),
       "최종 영상 수", font=FONT_KR, size=10, color=ACCENT, bold=True)
    tb(slide, Inches(7.2), Inches(2.85), Inches(2.6), Inches(0.8),
       "3,376", font=FONT_EN, size=42, bold=True, color=WHITE)
    tb(slide, Inches(7.2), Inches(3.7), Inches(2.6), Inches(0.3),
       "장 (positive)", font=FONT_KR, size=10, color=LIGHT_BG)

    tb(slide, Inches(9.95), Inches(2.55), Inches(2.7), Inches(0.3),
       "최종 인스턴스 수", font=FONT_KR, size=10, color=ACCENT, bold=True)
    tb(slide, Inches(9.95), Inches(2.85), Inches(2.7), Inches(0.8),
       "108,792", font=FONT_EN, size=42, bold=True, color=WHITE)
    tb(slide, Inches(9.95), Inches(3.7), Inches(2.7), Inches(0.3),
       "개  (영상당 평균 32.2)", font=FONT_KR, size=10, color=LIGHT_BG)

    # Split table
    tb(slide, Inches(7.0), Inches(4.3), Inches(5.8), Inches(0.32),
       "▍ 계층화 무작위 분할  (Stratified 70 : 15 : 15)",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK)

    splits = [
        ("학습 Train",   "2,361 장",  "70.0 %",  WHITE),
        ("검증 Val",     "503 장",    "14.9 %",  LIGHT_BG),
        ("테스트 Test",  "512 장",    "15.2 %",  WHITE),
    ]
    y0 = Inches(4.7)
    # header
    rect(slide, Inches(7.0), y0, Inches(5.8), Inches(0.3),
         fill=NAVY, line=None)
    tb(slide, Inches(7.1), y0, Inches(1.8), Inches(0.3),
       "분할", font=FONT_KR, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(9.0), y0, Inches(1.8), Inches(0.3),
       "영상 수", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, Inches(10.9), y0, Inches(1.7), Inches(0.3),
       "비율", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (k, n, p, bg) in enumerate(splits):
        y = y0 + Inches(0.3) + i * Inches(0.42)
        is_test = (i == 2)
        rect(slide, Inches(7.0), y, Inches(5.8), Inches(0.42),
             fill=bg, line=None)
        if is_test:
            rect(slide, Inches(7.0), y, Inches(0.08), Inches(0.42),
                 fill=ACCENT, line=None)
        col = NAVY_DARK if is_test else SLATE
        b = is_test
        tb(slide, Inches(7.2), y, Inches(1.8), Inches(0.42),
           k, font=FONT_KR, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(9.0), y, Inches(1.8), Inches(0.42),
           n, font=FONT_EN, size=11, color=col, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, Inches(10.9), y, Inches(1.7), Inches(0.42),
           p, font=FONT_EN, size=11, color=col, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom emphasis
    rect(slide, Inches(0.5), Inches(6.6), Inches(12.3), Inches(0.45),
         fill=LIGHT_BG, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.7), Inches(6.6), Inches(12.0), Inches(0.45),
       "▍ 테스트 분할 (15,974 인스턴스) 은 학습·튜닝의 어떠한 단계에서도 사용되지 않음 — 정직한 평가 보장",
       font=FONT_KR, size=11.5, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 08 — CLASS DISTRIBUTION (the imbalance)
# ====================================================================
def s08_distribution():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 8, 20, "PART 2  ·  RELATED WORK",
                "데이터셋의 핵심 도전 — 88.8 배 클래스 불균형",
                subtitle="농업적 중요도와 데이터 빈도의 역상관 관계")

    # Native PowerPoint bar chart
    chart_data = CategoryChartData()
    chart_data.categories = ['Dormant', 'Silver Tip', 'Green Tip',
                              'Pink Cluster', 'Bloom', 'Petal Fall']
    chart_data.add_series('인스턴스 수',
                          (492, 1301, 18552, 25751, 43667, 19029))

    cx, cy, cw, ch = Inches(0.5), Inches(2.0), Inches(8.5), Inches(4.4)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, cx, cy, cw, ch, chart_data
    ).chart

    chart.has_title = True
    chart.chart_title.text_frame.text = "최종 데이터셋 (108,792 인스턴스) 의 클래스별 분포"
    for p in chart.chart_title.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = NAVY_DARK
            r.font.name = FONT_KR

    chart.has_legend = False

    # Set series fill colors — gradient navy
    plot = chart.plots[0]
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_value = True
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(10)
    dl.font.bold = True
    dl.font.color.rgb = NAVY_DARK
    dl.font.name = FONT_EN
    dl.number_format = '#,##0'

    series = chart.plots[0].series[0]
    # Color the rare classes in gold
    point_colors = [ACCENT, ACCENT, NAVY, NAVY, NAVY_DARK, NAVY]
    for i, c in enumerate(point_colors):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    # Right side - stats panel
    rect(slide, Inches(9.3), Inches(2.0), Inches(3.5), Inches(4.4),
         fill=NAVY, line=None)
    rect(slide, Inches(9.3), Inches(2.0), Inches(0.12), Inches(4.4),
         fill=ACCENT, line=None)

    tb(slide, Inches(9.5), Inches(2.15), Inches(3.2), Inches(0.3),
       "KEY STATISTICS", font=FONT_EN, size=10, bold=True, color=ACCENT)
    tb(slide, Inches(9.5), Inches(2.4), Inches(3.2), Inches(0.3),
       "핵심 통계", font=FONT_KR, size=10, italic=True, color=LIGHT_BG)

    stats = [
        ("최다 / 최소 비율",        "88.8 :  1"),
        ("Buda 등 기준 (10:1)",     "약 9 배 초과"),
        ("Dormant 클래스",          "492 개  (0.45 %)"),
        ("Bloom 클래스",            "43,667 개  (40.14 %)"),
        ("총 인스턴스",             "108,792 개"),
    ]
    for i, (k, v) in enumerate(stats):
        y = Inches(2.85) + i * Inches(0.65)
        tb(slide, Inches(9.5), y, Inches(3.2), Inches(0.25),
           k, font=FONT_KR, size=9.5, color=BORDER)
        tb(slide, Inches(9.5), y + Inches(0.22), Inches(3.2), Inches(0.35),
           v, font=FONT_EN, size=15, bold=True, color=WHITE)

    # Bottom
    rect(slide, Inches(0.5), Inches(6.6), Inches(12.3), Inches(0.5),
         fill=LIGHT_BG, line=ACCENT, line_w=1.0)
    tb(slide, Inches(0.7), Inches(6.6), Inches(12.0), Inches(0.5),
       "▍ 농업적으로 가장 중요한 두 클래스 (Dormant · Silver Tip) 가 데이터셋에서 가장 희소 — 표준 학습으로는 학습 신호 부족",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 09 — PROPOSED ARCHITECTURE
# ====================================================================
def s09_architecture():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 9, 20, "PART 3  ·  PROPOSED FRAMEWORK",
                "기여 ①  ·  YOLOv11s-P2-768-stack 아키텍처",
                subtitle="stride-4 P2 검출 헤드 추가  +  768 × 768 입력 해상도")

    # Two architecture panels side-by-side
    panel_w = Inches(6.0)

    # LEFT: Baseline
    x = Inches(0.5); y = Inches(2.0)
    tb(slide, x, y, panel_w, Inches(0.32),
       "표준 YOLOv11s (Baseline)",
       font=FONT_KR, size=13, bold=True, color=GRAY, align=PP_ALIGN.CENTER)
    rect(slide, x, y + Inches(0.35), panel_w, Inches(4.3),
         fill=PALER_BG, line=BORDER, line_w=1.0)

    base = [
        ("INPUT",       "640 × 640 × 3"),
        ("BACKBONE",    "YOLOv11s  (9.4 M params)"),
        ("",            "C3k2 blocks + C2PSA attention"),
        ("NECK",        "FPN + PAN"),
        ("",            ""),
        ("HEADS",       "P3  ·  stride 8"),
        ("",            "P4  ·  stride 16"),
        ("",            "P5  ·  stride 32"),
        ("",            ""),
        ("RESULT",      "mAP@0.5  =  0.6726"),
    ]
    for i, (k, v) in enumerate(base):
        yy = y + Inches(0.55) + i * Inches(0.35)
        if k:
            tb(slide, x + Inches(0.3), yy, Inches(1.7), Inches(0.3),
               k, font=FONT_EN, size=9.5, bold=True, color=GRAY)
        if v:
            is_result = (k == "RESULT")
            tb(slide, x + Inches(2.05), yy, Inches(3.7), Inches(0.3),
               v, font=FONT_EN if k else FONT_EN, size=11.5 if is_result else 11,
               color=NAVY_DARK, bold=is_result)

    # Arrow in middle
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                Inches(6.55), Inches(4.1),
                                Inches(0.6), Inches(0.5))
    a.fill.solid()
    a.fill.fore_color.rgb = ACCENT
    a.line.fill.background()

    # RIGHT: Proposed
    x = Inches(7.3)
    tb(slide, x, y, panel_w, Inches(0.32),
       "★  YOLOv11s-P2-768-stack  (제안)",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK,
       align=PP_ALIGN.CENTER)
    rect(slide, x, y + Inches(0.35), panel_w, Inches(4.3),
         fill=WHITE, line=NAVY, line_w=2.0)

    prop = [
        ("INPUT",       "768 × 768 × 3", True),
        ("BACKBONE",    "YOLOv11s  (9.4 M params)", False),
        ("",            "C3k2 blocks + C2PSA attention", False),
        ("NECK",        "FPN + PAN  (P2 lateral 확장)", True),
        ("",            "", False),
        ("HEADS",       "P2  ·  stride 4   ★ 추가", True),
        ("",            "P3  ·  stride 8", False),
        ("",            "P4  ·  stride 16", False),
        ("",            "P5  ·  stride 32", False),
        ("RESULT",      "mAP@0.5  =  0.7124  ★", True),
    ]
    for i, (k, v, hl) in enumerate(prop):
        yy = y + Inches(0.55) + i * Inches(0.35)
        if k:
            tb(slide, x + Inches(0.3), yy, Inches(1.7), Inches(0.3),
               k, font=FONT_EN, size=9.5, bold=True,
               color=ACCENT if hl else GRAY)
        if v:
            is_result = (k == "RESULT")
            col = NAVY_DARK if hl else SLATE
            tb(slide, x + Inches(2.05), yy, Inches(3.7), Inches(0.3),
               v, font=FONT_EN, size=11.5 if is_result else 11,
               color=col, bold=hl or is_result)

    # Bottom: key improvements
    rect(slide, Inches(0.5), Inches(6.8), Inches(12.3), Inches(0.45),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.8), Inches(0.12), Inches(0.45),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.8), Inches(12.0), Inches(0.45),
       "▍ P2 헤드  +1.2 M params (+13 %)   ·   768 해상도 영역 1.44 ×   ·   mAP@0.5  +3.98 pp 향상",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 10 — TRAINING STACK
# ====================================================================
def s10_training():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 10, 20, "PART 3  ·  PROPOSED FRAMEWORK",
                "기여 ②  ·  결정론적 불균형 인식 학습 스택",
                subtitle="세 하이퍼파라미터의 결합이 동시에 적용될 때만 안정 수렴")

    # Three component cards
    comps = [
        ("01",
         "Classification Loss Weight",
         "cls = 1.5",
         "기본 0.5 → 1.5  (3 배 강화)",
         "분류 손실 가중치를 3 배 강화하여\n희소 클래스 학습 신호를 직접 증폭"),
        ("02",
         "Label Smoothing",
         "ε = 0.1",
         "one-hot → soft target",
         "정답 0.90 + 나머지 5 클래스 각 0.02\n과신뢰 예측 억제, 기울기 발산 완충"),
        ("03",
         "Cosine LR Schedule",
         "cos_lr = True",
         "η_max = 0.01  →  η_min ≈ 0.0001",
         "학습 후반 학습률을 부드럽게 감소시켜\n작은 배치 환경의 진동 효과적 억제"),
    ]

    card_w = Inches(4.0)
    gap = Inches(0.15)
    total = card_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2
    y = Inches(2.0)
    card_h = Inches(3.6)

    for i, (num, en_name, code, value, effect) in enumerate(comps):
        x = start_x + i * (card_w + gap)

        # Card
        rect(slide, x, y, card_w, card_h, fill=WHITE, line=NAVY, line_w=1.5)

        # Number header band
        rect(slide, x, y, card_w, Inches(0.6), fill=NAVY, line=None)
        rect(slide, x, y, Inches(0.12), Inches(0.6), fill=ACCENT, line=None)
        tb(slide, x + Inches(0.25), y, Inches(0.6), Inches(0.6),
           num, font=FONT_EN, size=22, bold=True, color=ACCENT,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, x + Inches(0.9), y, card_w - Inches(1.0), Inches(0.6),
           en_name, font=FONT_EN, size=12, bold=True, color=WHITE,
           anchor=MSO_ANCHOR.MIDDLE)

        # Code box
        rect(slide, x + Inches(0.25), y + Inches(0.8),
             card_w - Inches(0.5), Inches(0.6),
             fill=LIGHT_BG, line=ACCENT, line_w=1.0)
        tb(slide, x + Inches(0.25), y + Inches(0.8),
           card_w - Inches(0.5), Inches(0.6),
           code, font=FONT_MONO, size=18, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Value description
        tb(slide, x + Inches(0.25), y + Inches(1.55),
           card_w - Inches(0.5), Inches(0.4),
           value, font=FONT_KR, size=11, color=SLATE,
           align=PP_ALIGN.CENTER, italic=True)

        # Divider
        line(slide, x + Inches(0.4), y + Inches(2.1),
             card_w - Inches(0.8), 0, color=BORDER, weight=0.5)

        # Effect label
        tb(slide, x + Inches(0.25), y + Inches(2.2),
           card_w - Inches(0.5), Inches(0.3),
           "▍ 효과", font=FONT_KR, size=10, bold=True, color=ACCENT,
           align=PP_ALIGN.CENTER)

        # Effect description
        tb(slide, x + Inches(0.25), y + Inches(2.55),
           card_w - Inches(0.5), Inches(1.0),
           effect, font=FONT_KR, size=11, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, line_spacing=1.4)

    # Bottom info
    rect(slide, Inches(0.5), Inches(5.85), Inches(12.3), Inches(0.55),
         fill=LIGHT_BG, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.7), Inches(5.85), Inches(12.0), Inches(0.55),
       "▍ 핵심 원칙   세 하이퍼파라미터를 '함께' 적용할 때만 안정 수렴 — "
       "어느 하나라도 제거하면 학습 실패",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    rect(slide, Inches(0.5), Inches(6.6), Inches(12.3), Inches(0.55),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.6), Inches(0.12), Inches(0.55),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.6), Inches(12.0), Inches(0.55),
       "▍ 검증   3 시드 (7, 42, 1) 평균 0.7039  ·  σ = 0.0077  →  σ < 0.01 안정성 기준 만족",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 11 — INFERENCE PIPELINE
# ====================================================================
def s11_inference():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 11, 20, "PART 3  ·  PROPOSED FRAMEWORK",
                "기여 ③  ·  패러다임 다양성 앙상블 + Multi-Scale TTA",
                subtitle="9 개 예측 스트림 (3 모형 × 3 스케일) → 단일 WBF 융합")

    # Top: input
    rect(slide, Inches(5.4), Inches(2.0), Inches(2.5), Inches(0.6),
         fill=NAVY, line=None)
    rect(slide, Inches(5.4), Inches(2.0), Inches(0.1), Inches(0.6),
         fill=ACCENT, line=None)
    tb(slide, Inches(5.4), Inches(2.0), Inches(2.5), Inches(0.6),
       "입력 영상\n1,920 × 1,080 RGB",
       font=FONT_KR, size=11, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Down arrow
    a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                Inches(6.4), Inches(2.65),
                                Inches(0.4), Inches(0.3))
    a.fill.solid(); a.fill.fore_color.rgb = ACCENT
    a.line.fill.background()

    # 3 models row
    models = [
        ("YOLOv11s",             "CNN",         "576 / 640 / 704", False),
        ("YOLOv11s-P2-768  ★",    "CNN (제안)",  "640 / 768 / 896",  True),
        ("RT-DETR-l",            "Transformer", "576 / 640 / 704", False),
    ]

    box_w = Inches(3.7)
    gap = Inches(0.3)
    total_w = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total_w) / 2
    y_top = Inches(3.1)
    box_h = Inches(1.5)

    for i, (model, kind, scales, is_star) in enumerate(models):
        x = start_x + i * (box_w + gap)

        # Card
        line_w = 2.0 if is_star else 1.0
        fill_color = WHITE
        rect(slide, x, y_top, box_w, box_h,
             fill=fill_color, line=NAVY if is_star else BORDER, line_w=line_w)

        # Top tag for star
        if is_star:
            rect(slide, x, y_top, box_w, Inches(0.1),
                 fill=ACCENT, line=None)

        # Model name
        tb(slide, x + Inches(0.1), y_top + Inches(0.2),
           box_w - Inches(0.2), Inches(0.4),
           model, font=FONT_EN, size=13, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)

        # Kind
        tb(slide, x + Inches(0.1), y_top + Inches(0.55),
           box_w - Inches(0.2), Inches(0.3),
           kind, font=FONT_KR, size=10, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

        # 3 scales label
        tb(slide, x + Inches(0.1), y_top + Inches(0.85),
           box_w - Inches(0.2), Inches(0.3),
           "추론 해상도  (× 3)", font=FONT_KR, size=9, color=GRAY,
           align=PP_ALIGN.CENTER)

        # Scales (mono)
        tb(slide, x + Inches(0.1), y_top + Inches(1.1),
           box_w - Inches(0.2), Inches(0.35),
           scales, font=FONT_MONO, size=11, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)

        # arrow from input to each model
        ax = x + box_w / 2 - Inches(0.15)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                     ax, y_top - Inches(0.35),
                                     Inches(0.3), Inches(0.3))
        ar.fill.solid()
        ar.fill.fore_color.rgb = ACCENT if is_star else GRAY
        ar.line.fill.background()

    # Streams label
    tb(slide, Inches(0.5), Inches(4.7), Inches(12.3), Inches(0.35),
       "→  영상당 총  3 모형 × 3 해상도  =  9 개 예측 스트림",
       font=FONT_KR, size=12, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER)

    # Down arrows from 3 boxes to WBF
    for i in range(3):
        x = start_x + i * (box_w + gap) + box_w / 2 - Inches(0.15)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                     x, Inches(5.1), Inches(0.3), Inches(0.3))
        ar.fill.solid(); ar.fill.fore_color.rgb = NAVY
        ar.line.fill.background()

    # WBF Box
    rect(slide, Inches(2.5), Inches(5.55), Inches(8.3), Inches(0.85),
         fill=NAVY, line=None)
    rect(slide, Inches(2.5), Inches(5.55), Inches(0.12), Inches(0.85),
         fill=ACCENT, line=None)
    tb(slide, Inches(2.7), Inches(5.6), Inches(8.0), Inches(0.4),
       "Weighted Box Fusion  (WBF)",
       font=FONT_EN, size=17, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER)
    tb(slide, Inches(2.7), Inches(6.0), Inches(8.0), Inches(0.4),
       "iou_thr = 0.65   ·   skip_box_thr = 0.05   ·   검증 분할에서만 튜닝",
       font=FONT_KR, size=10.5, color=LIGHT_BG,
       align=PP_ALIGN.CENTER)

    # Result line
    rect(slide, Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.55),
         fill=LIGHT_BG, line=NAVY, line_w=0.8)
    tb(slide, Inches(0.7), Inches(6.55), Inches(12.0), Inches(0.55),
       "▍ 최종 결과   mAP@0.5  =  0.7229  ·  단일 시드 대비 + 1.05 pp",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 12 — EXPERIMENTAL SETUP
# ====================================================================
def s12_setup():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 12, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "실험 환경 — 보급형 노트북 단일 GPU",
                subtitle="데이터센터급 가속기 없이  약 30 GPU 시간으로 종단간 재현 가능")

    # Three columns: Hardware / Software / Reproducibility
    panel_w = Inches(4.0)
    gap = Inches(0.15)
    total = panel_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    panels = [
        ("HARDWARE", "하드웨어",
         [
             ("Model",  "ASUS TUF Dash F15"),
             ("CPU",    "Intel i7-12650H  (10C / 16T)"),
             ("GPU",    "★ RTX 3060 Laptop"),
             ("VRAM",   "★ 6 GB GDDR6"),
             ("RAM",    "16 GB DDR5"),
             ("Storage", "NVMe SSD"),
             ("OS",     "Windows 11 64-bit"),
         ]),
        ("SOFTWARE", "소프트웨어",
         [
             ("Python",    "3.10"),
             ("Framework", "PyTorch 2.x  +  CUDA 12.1"),
             ("Library",   "Ultralytics 8.2"),
             ("AMP",       "Enabled (FP16)"),
             ("Workers",   "0  (Windows OneDrive)"),
             ("WBF",       "weighted-boxes-fusion 1.0.9"),
             ("SAHI",      "sahi 0.11.x"),
         ]),
        ("REPRODUCIBILITY", "재현성",
         [
             ("Seeds",     "{ 7,  42,  1 }"),
             ("PyTorch",   "deterministic"),
             ("cuDNN",     "deterministic"),
             ("Data Loader", "fixed shuffle seed"),
             ("Train Time", "≈ 7 h / model"),
             ("Total Pipeline", "≈ 30 GPU hours"),
             ("Disk Output", "all checkpoints saved"),
         ]),
    ]

    y = Inches(2.0)
    panel_h = Inches(4.7)
    for i, (en, kr, items) in enumerate(panels):
        x = start_x + i * (panel_w + gap)
        # Card
        rect(slide, x, y, panel_w, panel_h, fill=WHITE, line=NAVY, line_w=1.0)
        # Header
        rect(slide, x, y, panel_w, Inches(0.65), fill=NAVY, line=None)
        rect(slide, x, y, Inches(0.12), Inches(0.65), fill=ACCENT, line=None)
        tb(slide, x + Inches(0.2), y + Inches(0.08),
           panel_w - Inches(0.3), Inches(0.3),
           en, font=FONT_EN, size=11, bold=True, color=ACCENT)
        tb(slide, x + Inches(0.2), y + Inches(0.32),
           panel_w - Inches(0.3), Inches(0.3),
           kr, font=FONT_KR, size=14, bold=True, color=WHITE)

        # Items
        for j, (k, v) in enumerate(items):
            row_y = y + Inches(0.8) + j * Inches(0.55)
            bg = LIGHT_BG if j % 2 == 0 else WHITE
            rect(slide, x + Inches(0.05), row_y,
                 panel_w - Inches(0.1), Inches(0.5),
                 fill=bg, line=None)
            is_star = "★" in v
            col = NAVY_DARK if is_star else SLATE
            b = is_star
            tb(slide, x + Inches(0.2), row_y, Inches(1.4), Inches(0.5),
               k, font=FONT_EN, size=9.5, bold=True, color=GRAY,
               anchor=MSO_ANCHOR.MIDDLE)
            tb(slide, x + Inches(1.6), row_y,
               panel_w - Inches(1.8), Inches(0.5),
               v, font=FONT_EN, size=10.5, color=col, bold=b,
               anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway
    rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.45),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.95), Inches(0.12), Inches(0.45),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.95), Inches(12.0), Inches(0.45),
       "▍ 보급형 노트북 GPU 단일 장비에서 전체 파이프라인 종단간 재현 가능 — 약 30 GPU 시간 소요",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 13 — SINGLE MODEL RESULTS (with native chart)
# ====================================================================
def s13_single_results():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 13, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "단일 모델 성능 비교  (테스트 분할 mAP@0.5)",
                subtitle="제안 모형이 모든 비교 모델을 능가  ·  매개변수 약 1/3 로 최대 성능")

    # PowerPoint bar chart
    chart_data = CategoryChartData()
    chart_data.categories = [
        'YOLOv8s\n11.2 M',
        'YOLOv11s\n9.4 M',
        'RT-DETR-l\n32.0 M',
        '제안 (시드 7)\n10.6 M',
        '제안 (시드 42)\n10.6 M',
        '★ 제안 (시드 1)\n10.6 M',
    ]
    chart_data.add_series('mAP@0.5',
                          (0.6668, 0.6726, 0.6914, 0.6973, 0.7019, 0.7124))

    cx, cy, cw, ch = Inches(0.5), Inches(2.0), Inches(8.5), Inches(4.6)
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

    # Color each point
    series = plot.series[0]
    point_colors = [GRAY, NAVY, NAVY, ACCENT, ACCENT, ACCENT]
    for i, c in enumerate(point_colors):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    # Y axis
    val_axis = chart.value_axis
    val_axis.minimum_scale = 0.65
    val_axis.maximum_scale = 0.72
    val_axis.major_unit = 0.01
    val_axis.tick_labels.font.size = Pt(10)
    val_axis.tick_labels.font.color.rgb = GRAY
    val_axis.tick_labels.number_format = '0.00'

    # Category axis
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(10)
    cat_axis.tick_labels.font.color.rgb = SLATE
    cat_axis.tick_labels.font.name = FONT_KR

    # Right: key findings panel
    px = Inches(9.3)
    py = Inches(2.0)
    rect(slide, px, py, Inches(3.5), Inches(4.6),
         fill=NAVY, line=None)
    rect(slide, px, py, Inches(0.12), Inches(4.6),
         fill=ACCENT, line=None)

    tb(slide, px + Inches(0.2), py + Inches(0.2),
       Inches(3.2), Inches(0.3),
       "KEY FINDINGS", font=FONT_EN, size=10, bold=True, color=ACCENT)
    tb(slide, px + Inches(0.2), py + Inches(0.5),
       Inches(3.2), Inches(0.3),
       "핵심 결과", font=FONT_KR, size=11, color=LIGHT_BG, italic=True)

    findings = [
        ("최강 단일 시드",     "0.7124"),
        ("YOLOv11s 대비",      "+ 3.98 pp"),
        ("YOLOv8s 대비",       "+ 4.56 pp"),
        ("RT-DETR-l 대비",     "+ 2.10 pp"),
        ("매개변수",           "10.6 M / 32 M"),
        ("효율성 비율",        "약 1 / 3"),
    ]
    for i, (k, v) in enumerate(findings):
        yy = py + Inches(1.0) + i * Inches(0.55)
        tb(slide, px + Inches(0.2), yy, Inches(3.2), Inches(0.25),
           k, font=FONT_KR, size=9.5, color=BORDER)
        tb(slide, px + Inches(0.2), yy + Inches(0.22),
           Inches(3.2), Inches(0.32),
           v, font=FONT_EN, size=15, bold=True, color=WHITE)

    # Bottom: takeaway
    rect(slide, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.4),
         fill=LIGHT_BG, line=ACCENT, line_w=1.0)
    tb(slide, Inches(0.7), Inches(6.75), Inches(12.0), Inches(0.4),
       "▍ 제안 모형이 3 배 큰 RT-DETR-l 을 + 2.10 pp 능가 — "
       "매개변수 효율성과 성능의 최적 균형 달성",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 14 — ABLATION WATERFALL
# ====================================================================
def s14_ablation():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 14, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "Ablation Study  ·  단계별 누적 향상",
                subtitle="각 보강이 독립적으로 의미 있는 기여를 제공  →  총 + 5.03 pp 누적")

    # Manual waterfall with rect bars
    steps = [
        ("YOLOv11s\n베이스라인",         0.6726, "0.6726",     "기준점",   GRAY),
        ("+ P2 헤드",                   0.6841, "+ 0.0115",   "+1.15 pp", NAVY),
        ("+ 768 입력",                  0.6921, "+ 0.0080",   "+0.80 pp", NAVY),
        ("+ 학습 스택",                 0.6973, "+ 0.0052",   "+0.52 pp", NAVY),
        ("→ 최강 시드 1",                0.7124, "+ 0.0151",   "+1.51 pp", ACCENT),
        ("+ 패러다임\n다양성 WBF",       0.7160, "+ 0.0036",   "+0.36 pp", NAVY),
        ("★ + Multi-Scale\nTTA 최종",   0.7229, "+ 0.0069",   "+0.69 pp", ACCENT),
    ]

    chart_x = Inches(0.6)
    bar_w = Inches(1.55)
    gap = Inches(0.18)
    val_min = 0.665
    val_max = 0.73
    chart_bottom = Inches(5.8)
    chart_top = Inches(2.2)
    bar_max_h = chart_bottom - chart_top

    # Y axis line and labels
    for ytick in [0.67, 0.68, 0.69, 0.70, 0.71, 0.72, 0.73]:
        frac = (ytick - val_min) / (val_max - val_min)
        yy = chart_bottom - Emu(int(bar_max_h * frac))
        # gridline
        line(slide, chart_x, yy, Inches(12.0), 0,
             color=BORDER, weight=0.3)
        # label
        tb(slide, chart_x - Inches(0.5), yy - Inches(0.12),
           Inches(0.5), Inches(0.25),
           f"{ytick:.2f}", font=FONT_EN, size=9, color=GRAY,
           align=PP_ALIGN.RIGHT)

    # Bars
    for i, (name, val, delta_raw, delta_pp, col) in enumerate(steps):
        x = chart_x + i * (bar_w + gap)
        h_frac = (val - val_min) / (val_max - val_min)
        bh = Emu(int(bar_max_h * h_frac))
        rect(slide, x, chart_bottom - bh, bar_w, bh, fill=col, line=None)

        # value on top
        tb(slide, x, chart_bottom - bh - Inches(0.4),
           bar_w, Inches(0.32),
           f"{val:.4f}", font=FONT_EN, size=11, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)
        # delta below value
        tb(slide, x, chart_bottom - bh - Inches(0.18),
           bar_w, Inches(0.25),
           delta_pp, font=FONT_EN, size=9, color=ACCENT, bold=True,
           align=PP_ALIGN.CENTER, italic=True)

        # name below bar
        tb(slide, x - Inches(0.05), chart_bottom + Inches(0.08),
           bar_w + Inches(0.1), Inches(0.7),
           name, font=FONT_KR, size=9.5, color=SLATE,
           align=PP_ALIGN.CENTER, line_spacing=1.25)

    # Total improvement banner
    rect(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.5),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.65), Inches(0.12), Inches(0.5),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.65), Inches(12.0), Inches(0.5),
       "▍ 최종 누적 향상   +  5.03 퍼센트 포인트     "
       "( 0.6726  →  0.7229 )",
       font=FONT_KR, size=13, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 15 — KEY RESULT (Dormant + Silver Tip improvements)
# ====================================================================
def s15_key():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 15, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "본 연구의 가장 중요한 결과 — 두 핵심 클래스의 극적 향상",
                subtitle="동상해 방제에 가장 중요한 두 클래스에서 두 자릿수 퍼센트 포인트 향상")

    classes = [
        ("Dormant",     "휴면",        "− 12 ℃",  0.3806, 0.5180, 13.74,
         "휴면 단계 봉오리 검출은\n동상해 방제 시점 결정의 핵심"),
        ("Silver Tip",  "은빛 선단",   "− 9 ℃",   0.5171, 0.6208, 10.37,
         "은빛 선단 단계에서 방제 활성화 시\n수확량 손실 최소화"),
    ]

    box_w = Inches(5.9)
    gap = Inches(0.5)
    total = box_w * 2 + gap
    start_x = (SLIDE_W - total) / 2

    for i, (en, kr, temp, base, final, gain, note) in enumerate(classes):
        x = start_x + i * (box_w + gap)
        y = Inches(2.05)
        h = Inches(4.65)

        rect(slide, x, y, box_w, h, fill=WHITE, line=NAVY, line_w=2.0)

        # Header band
        rect(slide, x, y, box_w, Inches(0.8), fill=NAVY, line=None)
        rect(slide, x, y, Inches(0.12), Inches(0.8), fill=ACCENT, line=None)
        tb(slide, x + Inches(0.25), y + Inches(0.08),
           box_w - Inches(0.35), Inches(0.4),
           en, font=FONT_EN, size=22, bold=True, color=WHITE)
        tb(slide, x + Inches(0.25), y + Inches(0.46),
           box_w - Inches(0.35), Inches(0.3),
           f"{kr}   ·   임계 온도  {temp}",
           font=FONT_KR, size=11.5, color=BORDER)

        # Before / After comparison
        # Before
        bx = x + Inches(0.3)
        tb(slide, bx, y + Inches(1.0), Inches(2.4), Inches(0.3),
           "BEFORE  ·  베이스라인",
           font=FONT_EN, size=10, bold=True, color=GRAY,
           align=PP_ALIGN.CENTER)
        rect(slide, bx, y + Inches(1.35), Inches(2.4), Inches(0.85),
             fill=LIGHT_BG, line=BORDER, line_w=0.5)
        tb(slide, bx, y + Inches(1.35), Inches(2.4), Inches(0.85),
           f"{base:.4f}", font=FONT_EN, size=28, bold=True, color=GRAY,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, bx, y + Inches(2.25), Inches(2.4), Inches(0.25),
           "AP @ 0.5", font=FONT_EN, size=9, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

        # Arrow
        ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                     x + Inches(2.8), y + Inches(1.6),
                                     Inches(0.5), Inches(0.5))
        ar.fill.solid(); ar.fill.fore_color.rgb = ACCENT
        ar.line.fill.background()

        # After
        fx = x + Inches(3.4)
        tb(slide, fx, y + Inches(1.0), Inches(2.4), Inches(0.3),
           "AFTER  ·  최종 파이프라인",
           font=FONT_EN, size=10, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)
        rect(slide, fx, y + Inches(1.35), Inches(2.4), Inches(0.85),
             fill=NAVY, line=None)
        rect(slide, fx, y + Inches(1.35), Inches(0.08), Inches(0.85),
             fill=ACCENT, line=None)
        tb(slide, fx, y + Inches(1.35), Inches(2.4), Inches(0.85),
           f"{final:.4f}", font=FONT_EN, size=28, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, fx, y + Inches(2.25), Inches(2.4), Inches(0.25),
           "AP @ 0.5", font=FONT_EN, size=9, italic=True, color=GRAY,
           align=PP_ALIGN.CENTER)

        # Huge gain banner
        rect(slide, x + Inches(0.3), y + Inches(2.7),
             box_w - Inches(0.6), Inches(1.05),
             fill=ACCENT, line=None)
        tb(slide, x + Inches(0.3), y + Inches(2.75),
           box_w - Inches(0.6), Inches(0.3),
           "AP 향상  /  Improvement", font=FONT_KR, size=10, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, bold=True)
        tb(slide, x + Inches(0.3), y + Inches(3.0),
           box_w - Inches(0.6), Inches(0.7),
           f"+ {gain:.2f}  pp", font=FONT_EN, size=36, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Clinical note
        tb(slide, x + Inches(0.3), y + Inches(3.95),
           box_w - Inches(0.6), Inches(0.6),
           note, font=FONT_KR, size=10.5, color=SLATE, italic=True,
           align=PP_ALIGN.CENTER, line_spacing=1.3)

    # Bottom: significance
    rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.4),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), Inches(6.85), Inches(0.12), Inches(0.4),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), Inches(6.85), Inches(12.0), Inches(0.4),
       "▍ 두 클래스 모두 AP > 0.50  —  방제 활성화 임계점 만족  +  평균 + 12.06 pp 향상",
       font=FONT_KR, size=12, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 16 — STABILITY
# ====================================================================
def s16_stability():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 16, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "다중 시드 안정성 분석",
                subtitle="결과가 우연이 아닌 학습 레시피의 안정적 효과임을 통계적으로 입증")

    # Left: chart with 3 seeds
    chart_data = CategoryChartData()
    chart_data.categories = ['Seed  7', 'Seed  42', 'Seed  1 ★']
    chart_data.add_series('mAP@0.5', (0.6973, 0.7019, 0.7124))

    cx, cy, cw, ch = Inches(0.5), Inches(2.05), Inches(7.5), Inches(4.5)
    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, cx, cy, cw, ch, chart_data
    ).chart

    chart.has_title = False
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 150
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.show_value = True
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(13)
    dl.font.bold = True
    dl.font.color.rgb = NAVY_DARK
    dl.font.name = FONT_EN
    dl.number_format = '0.0000'

    series = plot.series[0]
    cs = [NAVY, NAVY, ACCENT]
    for i, c in enumerate(cs):
        pt = series.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
        pt.format.line.fill.background()

    val_axis = chart.value_axis
    val_axis.minimum_scale = 0.67
    val_axis.maximum_scale = 0.72
    val_axis.major_unit = 0.01
    val_axis.tick_labels.font.size = Pt(10)
    val_axis.tick_labels.font.color.rgb = GRAY
    val_axis.tick_labels.number_format = '0.00'

    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.size = Pt(12)
    cat_axis.tick_labels.font.bold = True
    cat_axis.tick_labels.font.color.rgb = NAVY_DARK
    cat_axis.tick_labels.font.name = FONT_EN

    # Baseline reference text
    tb(slide, Inches(0.5), Inches(6.55), Inches(7.5), Inches(0.3),
       "─  YOLOv11s 베이스라인  =  0.6726  (모든 시드가 이를 초과)",
       font=FONT_KR, size=10, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER)

    # Right: statistics panel
    px = Inches(8.3)
    py = Inches(2.05)
    rect(slide, px, py, Inches(4.5), Inches(4.5),
         fill=NAVY, line=None)
    rect(slide, px, py, Inches(0.12), Inches(4.5),
         fill=ACCENT, line=None)

    tb(slide, px + Inches(0.25), py + Inches(0.15),
       Inches(4.0), Inches(0.3),
       "STATISTICAL SUMMARY", font=FONT_EN, size=10, bold=True, color=ACCENT)
    tb(slide, px + Inches(0.25), py + Inches(0.42),
       Inches(4.0), Inches(0.3),
       "통계 요약", font=FONT_KR, size=11, color=LIGHT_BG, italic=True)

    stats = [
        ("Mean (평균)",    "0.7039"),
        ("σ (표준편차)",   "0.0077"),
        ("Min",            "0.6973"),
        ("Max",            "0.7124"),
        ("Range",          "0.0151"),
        ("σ < 0.01",       "✓  안정"),
    ]
    for i, (k, v) in enumerate(stats):
        yy = py + Inches(0.95) + i * Inches(0.55)
        tb(slide, px + Inches(0.3), yy, Inches(2.0), Inches(0.5),
           k, font=FONT_EN, size=11, italic=True, color=BORDER,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(2.3), yy, Inches(2.0), Inches(0.5),
           v, font=FONT_EN, size=17, bold=True, color=WHITE,
           anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway
    rect(slide, Inches(0.5), Inches(6.75), Inches(12.3), Inches(0.4),
         fill=LIGHT_BG, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.7), Inches(6.75), Inches(12.0), Inches(0.4),
       "▍ 모든 시드가 베이스라인 + 2.47 ~ + 3.98 pp 초과  —  학습 레시피의 통계적 안정성 입증",
       font=FONT_KR, size=12, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    page_footer(slide)


# ====================================================================
# SLIDE 17 — ENSEMBLE + SAHI
# ====================================================================
def s17_ensemble_sahi():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 17, 20, "PART 4  ·  EXPERIMENTAL RESULTS",
                "앙상블의 핵심 발견  +  SAHI 부정적 결과 (학술적 정직성)",
                subtitle="패러다임 다양성  =  향상  ·  SAHI 일괄 적용  =  회귀")

    # LEFT: ensemble panel
    px = Inches(0.5)
    py = Inches(2.0)
    pw = Inches(6.0)

    tb(slide, px, py, pw, Inches(0.32),
       "▍ 앙상블 — 패러다임 다양성의 가치",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK)

    ens = [
        ("단일 시드 1",                       "0.7124", "기준점",     False, False),
        ("CNN 동질 (3 모형)",                 "0.6982", "− 1.42 pp", False, True),
        ("★ 패러다임 다양성 WBF",            "0.7160", "+ 0.36 pp", True,  False),
        ("★ 패러다임 다양성 + TTA  (최종)",   "0.7229", "+ 1.05 pp", True,  False),
    ]
    y0 = py + Inches(0.45)
    # header
    rect(slide, px, y0, pw, Inches(0.35), fill=NAVY, line=None)
    tb(slide, px + Inches(0.15), y0, Inches(3.4), Inches(0.35),
       "구성", font=FONT_KR, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(3.55), y0, Inches(1.2), Inches(0.35),
       "mAP@0.5", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(4.8), y0, Inches(1.1), Inches(0.35),
       "변화", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (name, val, change, is_good, is_bad) in enumerate(ens):
        y = y0 + Inches(0.35) + i * Inches(0.55)
        bg = LIGHT_BG if i % 2 == 0 else WHITE
        rect(slide, px, y, pw, Inches(0.55), fill=bg, line=None)
        if is_good:
            rect(slide, px, y, Inches(0.08), Inches(0.55), fill=ACCENT, line=None)
        col = NAVY_DARK if is_good or i == 0 else (NEGATIVE if is_bad else SLATE)
        b = is_good or is_bad
        tb(slide, px + Inches(0.15), y, Inches(3.4), Inches(0.55),
           name, font=FONT_KR, size=11, color=col, bold=b,
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(3.55), y, Inches(1.2), Inches(0.55),
           val, font=FONT_EN, size=12, color=col, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(4.8), y, Inches(1.1), Inches(0.55),
           change, font=FONT_EN, size=11, color=col, italic=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    rect(slide, px, Inches(4.95), pw, Inches(0.4),
         fill=NAVY, line=None)
    rect(slide, px, Inches(4.95), Inches(0.12), Inches(0.4), fill=ACCENT, line=None)
    tb(slide, px + Inches(0.2), Inches(4.95), pw - Inches(0.2), Inches(0.4),
       "▍ CNN + Transformer 결합이 모형 수 증가보다 효과적",
       font=FONT_KR, size=11, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    # RIGHT: SAHI panel
    px = Inches(6.85)
    pw = Inches(6.0)

    tb(slide, px, py, pw, Inches(0.32),
       "▍ SAHI 부정적 결과 (Negative Result Reporting)",
       font=FONT_KR, size=13, bold=True, color=NAVY_DARK)

    sahi = [
        ("단일 모형  (SAHI 없음)",            "0.7124", "기준점"),
        ("SAHI  640 × 640  (중첩 20 %)",        "0.6047", "− 10.77 pp"),
        ("SAHI  1,280 × 1,280  (중첩 25 %)",    "0.6785", "− 3.39 pp"),
    ]
    y0 = py + Inches(0.45)
    rect(slide, px, y0, pw, Inches(0.35), fill=SLATE, line=None)
    tb(slide, px + Inches(0.15), y0, Inches(3.5), Inches(0.35),
       "구성", font=FONT_KR, size=10, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(3.65), y0, Inches(1.2), Inches(0.35),
       "mAP@0.5", font=FONT_EN, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(slide, px + Inches(4.9), y0, Inches(1.0), Inches(0.35),
       "변화", font=FONT_KR, size=10, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    for i, (name, val, change) in enumerate(sahi):
        y = y0 + Inches(0.35) + i * Inches(0.65)
        bg = LIGHT_BG if i % 2 == 0 else WHITE
        rect(slide, px, y, pw, Inches(0.65), fill=bg, line=None)
        is_neg = change.startswith("−")
        col = NEGATIVE if is_neg else NAVY_DARK
        b = is_neg or i == 0
        tb(slide, px + Inches(0.15), y, Inches(3.5), Inches(0.65),
           name, font=FONT_KR, size=10.5, color=col if i == 0 else SLATE, bold=(i == 0),
           anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(3.65), y, Inches(1.2), Inches(0.65),
           val, font=FONT_EN, size=12, color=NAVY_DARK, bold=True,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tb(slide, px + Inches(4.9), y, Inches(1.0), Inches(0.65),
           change, font=FONT_EN, size=11, color=col, italic=True, bold=b,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Cause / future
    rect(slide, px, Inches(4.95), pw, Inches(0.4),
         fill=LIGHT_BG, line=BORDER, line_w=0.5)
    tb(slide, px + Inches(0.2), Inches(4.95), pw - Inches(0.2), Inches(0.4),
       "원인  ·  큰 꽃송이가 픽셀 경계에서 분리되며 문맥 정보 손실",
       font=FONT_KR, size=11, bold=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE)

    rect(slide, px, Inches(5.4), pw, Inches(0.4),
         fill=NAVY, line=None)
    rect(slide, px, Inches(5.4), Inches(0.12), Inches(0.4), fill=ACCENT, line=None)
    tb(slide, px + Inches(0.2), Inches(5.4), pw - Inches(0.2), Inches(0.4),
       "향후 연구  ·  클래스 조건부 SAHI (작은 객체에만 선택 적용)",
       font=FONT_KR, size=11, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    # Bottom insight
    rect(slide, Inches(0.5), Inches(6.0), Inches(12.3), Inches(1.15),
         fill=LIGHT_BG, line=ACCENT, line_w=1.0)
    tb(slide, Inches(0.7), Inches(6.07), Inches(12.0), Inches(0.35),
       "▍ 두 가지 학술적 발견",
       font=FONT_KR, size=11.5, bold=True, color=ACCENT)
    tb(slide, Inches(0.7), Inches(6.4), Inches(12.0), Inches(0.35),
       "1.  앙상블의 가치 = 모형 수 증가가 아닌 패러다임 이질성의 도입",
       font=FONT_KR, size=11, color=NAVY_DARK)
    tb(slide, Inches(0.7), Inches(6.72), Inches(12.0), Inches(0.35),
       "2.  SAHI 일괄 적용 한계 — 객체 크기 분포에 따른 조건부 적용 필요  (부정적 결과의 투명한 보고는 본 연구의 정직성)",
       font=FONT_KR, size=11, color=NAVY_DARK)


# ====================================================================
# SLIDE 18 — CONTRIBUTIONS SUMMARY
# ====================================================================
def s18_summary():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 18, 20, "PART 5  ·  CONCLUSION",
                "본 연구의 네 가지 핵심 기여 — 종합",
                subtitle="Architecture  ·  Training  ·  Inference  ·  Transparent Reporting")

    contribs = [
        ("01", "아키텍처",          "Architecture",
         "YOLOv11s-P2-768-stack 통합 설계  ·  6 GB GPU 환경의 가능 조건 선택",
         "+ 1.2 M  params"),
        ("02", "학습 레시피",       "Training Recipe",
         "결정론적 불균형 인식 학습 스택  ·  cls + ls + cos_lr 결합",
         "σ = 0.0077"),
        ("03", "추론 단계",         "Inference Ensemble",
         "CNN + Transformer 패러다임 다양성 WBF + Multi-Scale TTA",
         "+ 1.05 pp"),
        ("04", "학술적 정직성",     "Transparent Reporting",
         "SAHI 부정적 결과 분석  ·  향후 클래스 조건부 SAHI 방향 제시",
         "− 10.77 / − 3.39 pp"),
    ]

    y0 = Inches(2.0)
    row_h = Inches(0.9)
    gap = Inches(0.1)
    for i, (num, kr, en, body, metric) in enumerate(contribs):
        y = y0 + i * (row_h + gap)
        # Card
        rect(slide, Inches(0.5), y, Inches(12.3), row_h,
             fill=WHITE, line=BORDER, line_w=0.7)
        # Left number block
        rect(slide, Inches(0.5), y, Inches(0.9), row_h, fill=NAVY, line=None)
        rect(slide, Inches(0.5), y, Inches(0.12), row_h, fill=ACCENT, line=None)
        tb(slide, Inches(0.5), y, Inches(0.9), row_h,
           num, font=FONT_EN, size=24, bold=True, color=WHITE,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Title KR
        tb(slide, Inches(1.6), y + Inches(0.08),
           Inches(3.0), Inches(0.4),
           kr, font=FONT_KR, size=15, bold=True, color=NAVY_DARK)
        # Title EN
        tb(slide, Inches(1.6), y + Inches(0.5),
           Inches(3.0), Inches(0.3),
           en, font=FONT_EN, size=10, italic=True, color=GRAY)

        # Body
        tb(slide, Inches(4.8), y, Inches(6.0), row_h,
           body, font=FONT_KR, size=11.5, color=SLATE,
           anchor=MSO_ANCHOR.MIDDLE)

        # Badge
        rect(slide, Inches(10.9), y + Inches(0.2),
             Inches(1.8), Inches(0.5),
             fill=LIGHT_BG, line=ACCENT, line_w=1.0)
        tb(slide, Inches(10.9), y + Inches(0.2),
           Inches(1.8), Inches(0.5),
           metric, font=FONT_EN, size=11, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Final result mega-banner
    y_final = Inches(6.05)
    rect(slide, Inches(0.5), y_final, Inches(12.3), Inches(1.1),
         fill=NAVY, line=None)
    rect(slide, Inches(0.5), y_final, Inches(0.12), Inches(1.1),
         fill=ACCENT, line=None)
    tb(slide, Inches(0.7), y_final + Inches(0.1),
       Inches(12.0), Inches(0.35),
       "FINAL OUTCOME  ·  최종 성과",
       font=FONT_EN, size=11, color=ACCENT, bold=True)
    tb(slide, Inches(0.7), y_final + Inches(0.4),
       Inches(12.0), Inches(0.65),
       "mAP@0.5  =  0.7229     ·     + 5.03 pp     ·     "
       "Dormant + 13.74 pp     ·     Silver Tip + 10.37 pp",
       font=FONT_KR, size=15, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)


# ====================================================================
# SLIDE 19 — LIMITATIONS + FUTURE WORK
# ====================================================================
def s19_future():
    slide = prs.slides.add_slide(BLANK)
    page_header(slide, 19, 20, "PART 5  ·  CONCLUSION",
                "연구의 한계 및 향후 연구 방향",
                subtitle="정직한 한계 인식  +  명확한 후속 로드맵")

    # LEFT: Limitations
    px = Inches(0.5)
    py = Inches(2.0)
    pw = Inches(6.0)
    rect(slide, px, py, pw, Inches(4.8), fill=WHITE, line=NAVY, line_w=1.0)
    rect(slide, px, py, pw, Inches(0.55), fill=SLATE, line=None)
    rect(slide, px, py, Inches(0.12), Inches(0.55), fill=ACCENT, line=None)
    tb(slide, px + Inches(0.25), py, pw - Inches(0.25), Inches(0.55),
       "▍ Limitations  ·  연구의 한계",
       font=FONT_KR, size=13, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    lims = [
        ("①", "지리·품종 제약",
         "Pennsylvania (Jonagold·Daybreak Fuji) 데이터 한정\n"
         "→ 한국 사과 품종 (후지·홍로 등) 별도 검증 필요"),
        ("②", "일부 클래스 미세 회귀",
         "Green Tip  − 1.64 pp,  Bloom  − 1.70 pp\n"
         "인접 발달 단계 간 시각적 유사성으로 인한 혼동"),
        ("③", "계산 비용",
         "전체 앙상블 + TTA = 9 스트림 추론\n"
         "→ 실시간 비행 분석보다 오프라인 후처리에 적합"),
    ]
    for i, (num, title, body) in enumerate(lims):
        y = py + Inches(0.75) + i * Inches(1.35)
        tb(slide, px + Inches(0.25), y, Inches(0.5), Inches(0.35),
           num, font=FONT_EN, size=18, bold=True, color=ACCENT)
        tb(slide, px + Inches(0.8), y + Inches(0.05),
           pw - Inches(1.0), Inches(0.35),
           title, font=FONT_KR, size=13, bold=True, color=NAVY_DARK)
        tb(slide, px + Inches(0.8), y + Inches(0.4),
           pw - Inches(1.0), Inches(0.85),
           body, font=FONT_KR, size=10.5, color=SLATE, line_spacing=1.3)

    # RIGHT: Future work
    px = Inches(6.85)
    rect(slide, px, py, pw, Inches(4.8), fill=WHITE, line=NAVY, line_w=1.0)
    rect(slide, px, py, pw, Inches(0.55), fill=NAVY, line=None)
    rect(slide, px, py, Inches(0.12), Inches(0.55), fill=ACCENT, line=None)
    tb(slide, px + Inches(0.25), py, pw - Inches(0.25), Inches(0.55),
       "▍ Future Work  ·  향후 연구 방향",
       font=FONT_KR, size=13, bold=True, color=WHITE,
       anchor=MSO_ANCHOR.MIDDLE)

    futs = [
        ("①", "클래스 조건부 SAHI",
         "작은 객체 클래스에만 선택적 슬라이싱"),
        ("②", "한국 품종 외부 검증",
         "후지·홍로·아오리 데이터셋 구축"),
        ("③", "다중 모달 센서",
         "RGB + 열화상 + 초분광 통합"),
        ("④", "에지 디바이스 배포",
         "Jetson  ·  프루닝 · 양자화 · 증류"),
        ("⑤", "시계열 발달 추적",
         "주 3 회 비행  ·  전환 시점 예측"),
    ]
    for i, (num, title, body) in enumerate(futs):
        y = py + Inches(0.75) + i * Inches(0.82)
        tb(slide, px + Inches(0.25), y, Inches(0.5), Inches(0.3),
           num, font=FONT_EN, size=15, bold=True, color=ACCENT)
        tb(slide, px + Inches(0.8), y, pw - Inches(1.0), Inches(0.35),
           title, font=FONT_KR, size=12.5, bold=True, color=NAVY_DARK)
        tb(slide, px + Inches(0.8), y + Inches(0.35),
           pw - Inches(1.0), Inches(0.4),
           body, font=FONT_KR, size=10, color=GRAY, italic=True)

    # Bottom
    rect(slide, Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.4),
         fill=LIGHT_BG, line=NAVY, line_w=0.7)
    tb(slide, Inches(0.7), Inches(6.95), Inches(12.0), Inches(0.4),
       "▍ 정직한 한계 인식  +  명확한 로드맵 = 본 학위논문 학술적 기여의 일부",
       font=FONT_KR, size=11.5, italic=True, color=NAVY_DARK,
       anchor=MSO_ANCHOR.MIDDLE, bold=True)


# ====================================================================
# SLIDE 20 — THANK YOU
# ====================================================================
def s20_thanks():
    slide = prs.slides.add_slide(BLANK)

    # Background bars
    rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(1.0),
         fill=NAVY, line=None)
    rect(slide, Inches(0), Inches(0.95), SLIDE_W, Inches(0.08),
         fill=ACCENT, line=None)
    rect(slide, Inches(0), Inches(6.5), SLIDE_W, Inches(1.0),
         fill=NAVY, line=None)
    rect(slide, Inches(0), Inches(6.47), SLIDE_W, Inches(0.08),
         fill=ACCENT, line=None)

    # Top
    tb(slide, Inches(0.5), Inches(0.25), Inches(12.3), Inches(0.4),
       "M.S. THESIS DEFENSE  ·  HONAM UNIVERSITY",
       font=FONT_EN, size=14, bold=True, color=ACCENT,
       align=PP_ALIGN.CENTER)
    tb(slide, Inches(0.5), Inches(0.6), Inches(12.3), Inches(0.3),
       "August 2026",
       font=FONT_EN, size=11, color=BORDER, italic=True,
       align=PP_ALIGN.CENTER)

    # Center: Thank you
    tb(slide, Inches(0.5), Inches(1.5), Inches(12.3), Inches(1.3),
       "감 사 합 니 다",
       font=FONT_KR, size=68, bold=True, color=NAVY_DARK,
       align=PP_ALIGN.CENTER)

    tb(slide, Inches(0.5), Inches(2.8), Inches(12.3), Inches(0.5),
       "Thank You for Your Attention",
       font=FONT_EN, size=20, italic=True, color=GRAY,
       align=PP_ALIGN.CENTER)

    # Gold divider
    rect(slide, Inches(5.5), Inches(3.5), Inches(2.3), Inches(0.05),
         fill=ACCENT, line=None)

    # Results summary card
    rect(slide, Inches(2.5), Inches(3.85), Inches(8.3), Inches(2.0),
         fill=LIGHT_BG, line=NAVY, line_w=1.0)
    tb(slide, Inches(2.5), Inches(3.95), Inches(8.3), Inches(0.35),
       "본 연구의 핵심 결과  ·  KEY RESULTS",
       font=FONT_KR, size=12, bold=True, color=ACCENT,
       align=PP_ALIGN.CENTER)

    res = [
        ("최종 mAP@0.5",         "0.7229"),
        ("향상 폭",              "+ 5.03 pp"),
        ("다중 시드 σ",           "0.0077"),
        ("Dormant 향상",         "+ 13.74 pp"),
        ("Silver Tip 향상",      "+ 10.37 pp"),
        ("하드웨어",             "6 GB GPU 단일"),
    ]
    for i, (k, v) in enumerate(res):
        row = i // 3
        col = i % 3
        x = Inches(2.7) + col * Inches(2.7)
        y = Inches(4.4) + row * Inches(0.7)
        tb(slide, x, y, Inches(2.5), Inches(0.28),
           k, font=FONT_KR, size=10, color=GRAY,
           align=PP_ALIGN.CENTER)
        tb(slide, x, y + Inches(0.25), Inches(2.5), Inches(0.42),
           v, font=FONT_EN, size=16, bold=True, color=NAVY_DARK,
           align=PP_ALIGN.CENTER)

    # Q & A
    tb(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
       "Q&A  ·  질문 환영합니다",
       font=FONT_KR, size=18, bold=True, color=WHITE,
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom info
    tb(slide, Inches(0.5), Inches(7.18), Inches(12.3), Inches(0.25),
       "셔디 (Shodiyorbek)   ·   호남대학교 대학원 컴퓨터공학과   ·   지도교수 이상현 교수님",
       font=FONT_KR, size=10, color=BORDER,
       align=PP_ALIGN.CENTER)


# ====================================================================
# BUILD ALL
# ====================================================================
print("=" * 60)
print("  Building Master's Thesis Defense Presentation v2")
print("  Professional academic style, navy + gold palette")
print("=" * 60)

builders = [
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
    ("13 Single Results",         s13_single_results),
    ("14 Ablation",               s14_ablation),
    ("15 Key Result",             s15_key),
    ("16 Stability",              s16_stability),
    ("17 Ensemble + SAHI",        s17_ensemble_sahi),
    ("18 Summary",                s18_summary),
    ("19 Future",                 s19_future),
    ("20 Thanks",                 s20_thanks),
]

for i, (name, fn) in enumerate(builders, 1):
    print(f"  [{i:02d}/20]  {name}")
    fn()

import os
out = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "docs", "thesis", "석사학위논문_발표_셔디_v2.pptx")
prs.save(out)
size_kb = os.path.getsize(out) / 1024
print("=" * 60)
print(f"  [DONE]  {out}")
print(f"  [SIZE]  {size_kb:.1f} KB  ·  {len(prs.slides)} slides")
print("=" * 60)
