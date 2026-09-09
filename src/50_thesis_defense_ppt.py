"""
Master's Thesis Defense Presentation Builder
=============================================
Author: Abdullaev Shodiyorbek Abdujabbor Ugli
Title: UAV 영상 기반 사과 꽃봉오리 발달 단계 검출을 위한
       경량 YOLOv11s-P2 프레임워크 연구

Output: 20-slide professional grayscale presentation
Style: Nature/IEEE journal aesthetic — pure grayscale, minimalist
Target: Master's thesis defense before 5 evaluators
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from copy import deepcopy
from lxml import etree

# ====================================================================
# DESIGN SYSTEM (pure grayscale, professional academic)
# ====================================================================
BLACK       = RGBColor(0x00, 0x00, 0x00)
NEAR_BLACK  = RGBColor(0x1A, 0x1A, 0x1A)
DARK_GRAY   = RGBColor(0x3A, 0x3A, 0x3A)
MID_GRAY    = RGBColor(0x6B, 0x6B, 0x6B)
LIGHT_GRAY  = RGBColor(0xB0, 0xB0, 0xB0)
PALE_GRAY   = RGBColor(0xE5, 0xE5, 0xE5)
OFFWHITE    = RGBColor(0xF7, 0xF7, 0xF7)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

# Slide dimensions: 16:9 widescreen
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Fonts
FONT_KR    = "맑은 고딕"
FONT_EN    = "Calibri"
FONT_MONO  = "Consolas"

# ====================================================================
# PRESENTATION SETUP
# ====================================================================
prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H

BLANK = prs.slide_layouts[6]


# ====================================================================
# UTILITY FUNCTIONS
# ====================================================================
def add_textbox(slide, left, top, width, height, text,
                font_name=FONT_KR, font_size=14,
                bold=False, color=NEAR_BLACK,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
                italic=False):
    """Add a text box with consistent formatting."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Cm(0.1)
    tf.margin_right = Cm(0.1)
    tf.margin_top = Cm(0.05)
    tf.margin_bottom = Cm(0.05)

    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb


def add_rect(slide, left, top, width, height, fill=WHITE, line=BLACK, line_w=0.75):
    """Add a rectangle shape."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def add_line(slide, left, top, width, height, color=BLACK, weight=1.0):
    """Add a thin horizontal/vertical line."""
    line = slide.shapes.add_connector(1, left, top, left + width, top + height)
    line.line.color.rgb = color
    line.line.width = Pt(weight)
    return line


def add_slide_header(slide, slide_num, total, section, title, subtitle=""):
    """Standard slide header with section tab + title."""
    # Top section tab (small text)
    add_textbox(slide, Inches(0.5), Inches(0.30), Inches(7.0), Inches(0.30),
                section, font_name=FONT_KR, font_size=11,
                color=MID_GRAY, bold=False)

    # Slide number (top right)
    add_textbox(slide, Inches(11.5), Inches(0.30), Inches(1.5), Inches(0.30),
                f"{slide_num} / {total}", font_name=FONT_EN, font_size=10,
                color=LIGHT_GRAY, align=PP_ALIGN.RIGHT)

    # Title
    add_textbox(slide, Inches(0.5), Inches(0.65), Inches(12.3), Inches(0.7),
                title, font_name=FONT_KR, font_size=26,
                bold=True, color=BLACK)

    # Subtitle (optional)
    if subtitle:
        add_textbox(slide, Inches(0.5), Inches(1.30), Inches(12.3), Inches(0.4),
                    subtitle, font_name=FONT_KR, font_size=13,
                    color=DARK_GRAY, italic=True)

    # Horizontal divider line below header
    add_line(slide, Inches(0.5), Inches(1.78), Inches(12.3), 0, color=BLACK, weight=1.5)


def add_slide_footer(slide):
    """Footer with author name."""
    add_textbox(slide, Inches(0.5), Inches(7.15), Inches(8), Inches(0.25),
                "셔디 (Shodiyorbek)  ·  호남대학교 대학원 컴퓨터공학과  ·  지도교수 이상현",
                font_name=FONT_KR, font_size=9,
                color=LIGHT_GRAY)


# ====================================================================
# SLIDE 1 — TITLE
# ====================================================================
def slide_01_title():
    slide = prs.slides.add_slide(BLANK)
    TOTAL = 20

    # Top decorative bar
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.35),
             fill=BLACK, line=None)

    # Bottom decorative bar
    add_rect(slide, Inches(0), Inches(7.15), SLIDE_W, Inches(0.35),
             fill=BLACK, line=None)

    # School name (top)
    add_textbox(slide, Inches(0.5), Inches(0.7), Inches(12.3), Inches(0.4),
                "호남대학교 대학원  ·  컴퓨터공학과 컴퓨터공학전공",
                font_name=FONT_KR, font_size=14, color=MID_GRAY,
                align=PP_ALIGN.CENTER)

    # Document type
    add_textbox(slide, Inches(0.5), Inches(1.1), Inches(12.3), Inches(0.4),
                "석사학위논문 발표",
                font_name=FONT_KR, font_size=14, color=DARK_GRAY, bold=True,
                align=PP_ALIGN.CENTER)

    # Decorative line
    add_line(slide, Inches(4.5), Inches(1.7), Inches(4.3), 0,
             color=BLACK, weight=1.0)

    # Main Korean title
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(12.3), Inches(1.4),
                "UAV 영상 기반 사과 꽃봉오리\n발달 단계 검출을 위한\n경량 YOLOv11s-P2 프레임워크 연구",
                font_name=FONT_KR, font_size=30, bold=True,
                color=BLACK, align=PP_ALIGN.CENTER)

    # English title
    add_textbox(slide, Inches(0.5), Inches(4.0), Inches(12.3), Inches(0.9),
                "A Lightweight YOLOv11s-P2 Framework for Apple Flower Bud\n"
                "Phenology Detection from UAV Imagery under a 6 GB GPU Constraint",
                font_name=FONT_EN, font_size=14,
                color=MID_GRAY, italic=True, align=PP_ALIGN.CENTER)

    # Author info box
    add_line(slide, Inches(4.5), Inches(5.3), Inches(4.3), 0,
             color=LIGHT_GRAY, weight=0.5)

    add_textbox(slide, Inches(0.5), Inches(5.5), Inches(12.3), Inches(0.45),
                "발 표 자  ·  셔디  (Abdullaev Shodiyorbek Abdujabbor Ugli)",
                font_name=FONT_KR, font_size=15, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.5), Inches(5.95), Inches(12.3), Inches(0.45),
                "지도교수  ·  이 상 현  교수님",
                font_name=FONT_KR, font_size=14, color=DARK_GRAY,
                align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.5), Inches(6.4), Inches(12.3), Inches(0.45),
                "2026 년 8 월",
                font_name=FONT_EN, font_size=13, color=MID_GRAY,
                align=PP_ALIGN.CENTER)


# ====================================================================
# SLIDE 2 — TABLE OF CONTENTS
# ====================================================================
def slide_02_outline():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 2, 20, "OUTLINE", "발표 목차",
                     "총 20 슬라이드  ·  발표 시간 약 20 분")

    sections = [
        ("PART 1",  "연구 배경 및 동기",     "3 분",  "Slides  3 – 5"),
        ("PART 2",  "관련 연구 및 데이터셋", "2 분",  "Slides  6 – 8"),
        ("PART 3",  "제안 프레임워크 설계",  "5 분",  "Slides  9 – 11"),
        ("PART 4",  "실험 결과 및 분석",     "8 분",  "Slides 12 – 17"),
        ("PART 5",  "결론 및 향후 연구",     "2 분",  "Slides 18 – 20"),
    ]

    y = Inches(2.1)
    for part, title, time, slide_range in sections:
        # Part label box
        rect = add_rect(slide, Inches(0.7), y, Inches(1.3), Inches(0.75),
                        fill=BLACK, line=None)
        add_textbox(slide, Inches(0.7), y, Inches(1.3), Inches(0.75),
                    part, font_name=FONT_EN, font_size=14, bold=True,
                    color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Title
        add_textbox(slide, Inches(2.3), y + Inches(0.05),
                    Inches(7.0), Inches(0.4),
                    title, font_name=FONT_KR, font_size=18, bold=True,
                    color=NEAR_BLACK)

        # Slide range
        add_textbox(slide, Inches(2.3), y + Inches(0.42),
                    Inches(7.0), Inches(0.3),
                    slide_range, font_name=FONT_EN, font_size=10,
                    color=MID_GRAY, italic=True)

        # Time
        add_textbox(slide, Inches(10.5), y + Inches(0.15),
                    Inches(2.0), Inches(0.45),
                    time, font_name=FONT_KR, font_size=13,
                    color=DARK_GRAY, align=PP_ALIGN.RIGHT,
                    anchor=MSO_ANCHOR.MIDDLE)

        # Separator
        add_line(slide, Inches(2.3), y + Inches(0.78), Inches(10.4), 0,
                 color=PALE_GRAY, weight=0.5)

        y += Inches(0.93)

    # Key takeaway preview
    add_rect(slide, Inches(0.7), Inches(6.7), Inches(12.0), Inches(0.4),
             fill=OFFWHITE, line=LIGHT_GRAY, line_w=0.5)
    add_textbox(slide, Inches(0.7), Inches(6.7), Inches(12.0), Inches(0.4),
                "핵심 결과:  mAP@0.5 = 0.7229  ·  Dormant + 13.74 pp  ·  Silver Tip + 10.37 pp  ·  σ = 0.0077",
                font_name=FONT_KR, font_size=12, bold=True,
                color=DARK_GRAY, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 3 — RESEARCH BACKGROUND (Frost Critical Temperatures)
# ====================================================================
def slide_03_background():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 3, 20, "PART 1  ·  연구 배경",
                     "사과 꽃봉오리 발달 단계와 동상해 임계 온도",
                     "발달 단계에 따라 동상해 임계온도가 약 10 ℃ 변동")

    # Left side: Phenology stages with critical temperatures
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.35),
                "■  발달 단계별 동상해 임계 온도",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    stages = [
        ("Dormant",       "휴면",       "-12 ℃",  "0.45 %"),
        ("Silver Tip",    "은빛 선단",  "-9 ℃",   "1.20 %"),
        ("Green Tip",     "녹색 선단",  "-7 ℃",   "17.05 %"),
        ("Pink Cluster",  "핑크 클러스터","-4 ℃", "23.67 %"),
        ("Bloom",         "만개",       "-2 ℃",   "40.14 %"),
        ("Petal Fall",    "꽃잎 낙하",  "-1.7 ℃", "17.49 %"),
    ]

    # Header row
    y0 = Inches(2.5)
    add_rect(slide, Inches(0.5), y0, Inches(6.5), Inches(0.4),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.6), y0, Inches(2.2), Inches(0.4),
                "단계 (Stage)", font_name=FONT_KR, font_size=11,
                bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, Inches(2.8), y0, Inches(1.5), Inches(0.4),
                "한글", font_name=FONT_KR, font_size=11,
                bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, Inches(4.3), y0, Inches(1.4), Inches(0.4),
                "임계 온도", font_name=FONT_KR, font_size=11,
                bold=True, color=WHITE, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, Inches(5.7), y0, Inches(1.3), Inches(0.4),
                "데이터 비율", font_name=FONT_KR, font_size=11,
                bold=True, color=WHITE, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)

    # Data rows
    for i, (en, kr, temp, ratio) in enumerate(stages):
        y = y0 + Inches(0.4 + 0.45 * i)
        fill = OFFWHITE if i % 2 == 0 else WHITE
        add_rect(slide, Inches(0.5), y, Inches(6.5), Inches(0.45),
                 fill=fill, line=LIGHT_GRAY, line_w=0.3)
        # Highlight rare classes
        is_rare = i < 2
        col = BLACK if is_rare else DARK_GRAY
        bold = is_rare
        add_textbox(slide, Inches(0.6), y, Inches(2.2), Inches(0.45),
                    en, font_name=FONT_EN, font_size=11,
                    color=col, bold=bold, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, Inches(2.8), y, Inches(1.5), Inches(0.45),
                    kr, font_name=FONT_KR, font_size=11,
                    color=col, bold=bold, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, Inches(4.3), y, Inches(1.4), Inches(0.45),
                    temp, font_name=FONT_EN, font_size=11,
                    color=col, bold=bold, align=PP_ALIGN.CENTER,
                    anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, Inches(5.7), y, Inches(1.3), Inches(0.45),
                    ratio, font_name=FONT_EN, font_size=11,
                    color=col, bold=bold, align=PP_ALIGN.CENTER,
                    anchor=MSO_ANCHOR.MIDDLE)
        # Mark rare with side indicator
        if is_rare:
            add_textbox(slide, Inches(0.15), y, Inches(0.3), Inches(0.45),
                        "▶", font_name=FONT_EN, font_size=11,
                        color=BLACK, bold=True, align=PP_ALIGN.CENTER,
                        anchor=MSO_ANCHOR.MIDDLE)

    # Right side: Key insight
    add_textbox(slide, Inches(7.5), Inches(2.0), Inches(5.3), Inches(0.35),
                "■  핵심 통찰",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    add_rect(slide, Inches(7.5), Inches(2.5), Inches(5.3), Inches(2.6),
             fill=OFFWHITE, line=BLACK, line_w=1.0)
    add_textbox(slide, Inches(7.75), Inches(2.65), Inches(5.0), Inches(2.4),
                "•  봄철 단 1 회의 강한 서리로\n"
                "   농가의 1 년 수확량 손실 가능\n\n"
                "•  발달 단계별 임계 온도 차이\n"
                "   약 10 ℃  (−12 ℃  →  −1.7 ℃)\n\n"
                "•  방제 효과는 \n"
                "   '언제'  ·  '어디서' 에 의존\n\n"
                "•  ▶ 표시 = 데이터셋 내 가장\n"
                "   희소한 두 클래스\n"
                "   (Dormant 0.45 %, Silver Tip 1.20 %)",
                font_name=FONT_KR, font_size=12, color=NEAR_BLACK,
                anchor=MSO_ANCHOR.TOP)

    # Question for audience
    add_rect(slide, Inches(7.5), Inches(5.3), Inches(5.3), Inches(1.4),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(7.65), Inches(5.4), Inches(5.0), Inches(1.2),
                "Q. 농가의 가장 중요한 질문\n\n"
                "    \"어느 구역의 꽃봉오리가\n"
                "    지금 어느 발달 단계에 있는가?\"",
                font_name=FONT_KR, font_size=12, color=WHITE, italic=True,
                anchor=MSO_ANCHOR.MIDDLE, bold=True)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 4 — PROBLEM STATEMENT
# ====================================================================
def slide_04_problem():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 4, 20, "PART 1  ·  연구 배경",
                     "본 연구가 직면한 세 가지 동시 제약",
                     "세 가지 제약을 동시에 만족하는 솔루션이 필요함")

    challenges = [
        ("①",
         "극단적 클래스 불균형",
         "Extreme Class Imbalance",
         "• Bloom : Dormant = 약 88.8 : 1\n"
         "• Buda et al. 기준 10:1의 약 9 배 초과\n"
         "• 동상해 방제에 가장 중요한\n  Dormant·Silver Tip 이 가장 희소"),
        ("②",
         "작은 객체 + 복잡 배경",
         "Small Objects + Cluttered Background",
         "• 초기 단계 봉오리는 작고 밀집\n"
         "• 가지·잎 배경의 시각적 혼란\n"
         "• 인접 발달 단계 간 시각적 유사성\n"
         "  (Pink Cluster ↔ Bloom 등)"),
        ("③",
         "6 GB GPU 메모리 예산",
         "6 GB GPU Memory Budget",
         "• NVIDIA RTX 3060 Laptop 사용\n"
         "• 데이터센터급 가속기 사용 불가\n"
         "• 입력 해상도·배치 크기 제약\n"
         "• 대학원·소규모 농가 호환 우선"),
    ]

    box_w = Inches(4.0)
    box_h = Inches(4.3)
    gap = Inches(0.15)
    total_w = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total_w) / 2

    for i, (num, title_kr, title_en, body) in enumerate(challenges):
        x = start_x + (box_w + gap) * i
        y = Inches(2.1)

        # Outer box
        add_rect(slide, x, y, box_w, box_h, fill=WHITE, line=BLACK, line_w=1.2)

        # Number header
        add_rect(slide, x, y, box_w, Inches(0.85), fill=BLACK, line=None)
        add_textbox(slide, x, y + Inches(0.05), Inches(0.85), Inches(0.75),
                    num, font_name=FONT_EN, font_size=36, bold=True,
                    color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, x + Inches(0.85), y + Inches(0.12),
                    box_w - Inches(0.95), Inches(0.4),
                    title_kr, font_name=FONT_KR, font_size=15, bold=True,
                    color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, x + Inches(0.85), y + Inches(0.50),
                    box_w - Inches(0.95), Inches(0.32),
                    title_en, font_name=FONT_EN, font_size=10, italic=True,
                    color=PALE_GRAY)

        # Body
        add_textbox(slide, x + Inches(0.25), y + Inches(1.05),
                    box_w - Inches(0.5), box_h - Inches(1.15),
                    body, font_name=FONT_KR, font_size=12.5, color=NEAR_BLACK)

    # Bottom: Takeaway
    add_rect(slide, Inches(0.5), Inches(6.6), Inches(12.3), Inches(0.5),
             fill=PALE_GRAY, line=BLACK, line_w=0.5)
    add_textbox(slide, Inches(0.5), Inches(6.6), Inches(12.3), Inches(0.5),
                "▶  세 제약을 동시에 만족하는 통합 솔루션이 본 연구의 도전 과제",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 5 — RESEARCH GOALS / CONTRIBUTIONS
# ====================================================================
def slide_05_goals():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 5, 20, "PART 1  ·  연구 배경",
                     "본 연구의 네 가지 핵심 기여",
                     "Architecture  ·  Training  ·  Inference  ·  Honest Reporting")

    contribs = [
        ("01", "아키텍처 기여",
         "Architecture",
         "stride-4 P2 검출 헤드 추가\n+ 768 × 768 입력 해상도\n→ YOLOv11s-P2-768-stack"),
        ("02", "학습 레시피 기여",
         "Training Recipe",
         "cls = 1.5 + label_smoothing = 0.1\n+ cosine LR schedule\n→ 결정론적 불균형 인식 스택"),
        ("03", "추론 단계 기여",
         "Inference Ensemble",
         "CNN + Transformer 패러다임\n다양성 WBF 앙상블 +\n+ Multi-Scale TTA (9 streams)"),
        ("04", "학술적 정직성",
         "Transparent Reporting",
         "SAHI 부정적 결과 분석\n+ 클래스 조건부 SAHI\n향후 연구 방향 제시"),
    ]

    for i, (num, title_kr, title_en, body) in enumerate(contribs):
        col = i % 2
        row = i // 2
        x = Inches(0.6) + col * Inches(6.25)
        y = Inches(2.1) + row * Inches(2.4)

        # Vertical divider on left
        add_rect(slide, x, y, Inches(0.12), Inches(2.2), fill=BLACK, line=None)

        # Number (large gray)
        add_textbox(slide, x + Inches(0.25), y - Inches(0.05),
                    Inches(1.0), Inches(0.7),
                    num, font_name=FONT_EN, font_size=44, bold=True,
                    color=PALE_GRAY)

        # Title KR
        add_textbox(slide, x + Inches(1.4), y + Inches(0.1),
                    Inches(4.7), Inches(0.45),
                    title_kr, font_name=FONT_KR, font_size=18, bold=True,
                    color=BLACK)

        # Title EN
        add_textbox(slide, x + Inches(1.4), y + Inches(0.55),
                    Inches(4.7), Inches(0.32),
                    title_en, font_name=FONT_EN, font_size=11, italic=True,
                    color=MID_GRAY)

        # Body
        add_textbox(slide, x + Inches(0.3), y + Inches(1.0),
                    Inches(5.8), Inches(1.2),
                    body, font_name=FONT_KR, font_size=12.5, color=DARK_GRAY)

    # Bottom result preview
    add_rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.4),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.4),
                "예상 성과:  mAP@0.5 = 0.7229  ·  YOLOv11s 베이스라인 (0.6726) 대비 + 5.03 pp",
                font_name=FONT_KR, font_size=12.5, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 6 — RELATED WORK (Object Detection Landscape)
# ====================================================================
def slide_06_related():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 6, 20, "PART 2  ·  관련 연구",
                     "객체 검출 분야의 두 패러다임",
                     "CNN 계열 (YOLO)  vs.  Transformer 계열 (DETR / RT-DETR)")

    # Left: YOLO family
    add_rect(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(4.7),
             fill=OFFWHITE, line=BLACK, line_w=1.0)
    add_rect(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.55),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.55),
                "CNN 기반 YOLO 계열",
                font_name=FONT_KR, font_size=16, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    yolo_items = [
        ("• 조밀한 그리드 예측",        "Dense grid prediction"),
        ("• 지역 수용 영역",            "Local receptive field"),
        ("• 빠른 학습·추론",            "Fast train / inference"),
        ("• 그리드 셀 경계에서 약함",   "Weak at cell boundary"),
        ("",                            ""),
        ("본 연구 사용 모형:",          ""),
        ("→ YOLOv8s (11.2 M params)",  "legacy baseline"),
        ("→ YOLOv11s (9.4 M params)",  "modern baseline"),
        ("→ YOLOv11s-P2-768  ★",       "본 연구 제안"),
    ]
    for i, (kr, en) in enumerate(yolo_items):
        y = Inches(2.7) + Inches(0.42 * i)
        if kr.startswith("→"):
            col = BLACK
            b = True
        elif kr.startswith("본"):
            col = NEAR_BLACK
            b = True
        else:
            col = DARK_GRAY
            b = False
        add_textbox(slide, Inches(0.8), y, Inches(3.5), Inches(0.4),
                    kr, font_name=FONT_KR, font_size=12, color=col, bold=b)
        if en:
            add_textbox(slide, Inches(4.3), y, Inches(2.0), Inches(0.4),
                        en, font_name=FONT_EN, font_size=9.5, italic=True,
                        color=MID_GRAY)

    # Right: Transformer family
    add_rect(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(4.7),
             fill=OFFWHITE, line=BLACK, line_w=1.0)
    add_rect(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(0.55),
             fill=DARK_GRAY, line=None)
    add_textbox(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(0.55),
                "Transformer 기반 RT-DETR",
                font_name=FONT_KR, font_size=16, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    detr_items = [
        ("• 희소 객체 쿼리 예측",      "Sparse query prediction"),
        ("• 전역 self-attention",      "Global attention"),
        ("• NMS 불필요 (end-to-end)",  "No NMS needed"),
        ("• 쿼리 수 한계 (예: 300 개)", "Limited query count"),
        ("",                            ""),
        ("본 연구 사용 모형:",          ""),
        ("→ RT-DETR-l (32 M params)", "HGNetv2 backbone"),
        ("",                            ""),
        ("⇒ 두 패러다임의 결합이",     ""),
        ("    본 연구의 핵심 전략",     ""),
    ]
    for i, (kr, en) in enumerate(detr_items[:9]):
        y = Inches(2.7) + Inches(0.42 * i)
        if kr.startswith("→") or kr.startswith("⇒"):
            col = BLACK; b = True
        elif kr.startswith("본"):
            col = NEAR_BLACK; b = True
        else:
            col = DARK_GRAY; b = False
        add_textbox(slide, Inches(7.15), y, Inches(3.5), Inches(0.4),
                    kr, font_name=FONT_KR, font_size=12, color=col, bold=b)
        if en:
            add_textbox(slide, Inches(10.65), y, Inches(2.1), Inches(0.4),
                        en, font_name=FONT_EN, font_size=9.5, italic=True,
                        color=MID_GRAY)
    # last line
    add_textbox(slide, Inches(7.15), Inches(2.7) + Inches(0.42 * 9),
                Inches(5.5), Inches(0.4),
                "    본 연구의 핵심 전략",
                font_name=FONT_KR, font_size=12, color=BLACK, bold=True)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 7 — DATASET OVERVIEW
# ====================================================================
def slide_07_dataset():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 7, 20, "PART 2  ·  관련 연구",
                     "AriAplBud 데이터셋 개요",
                     "Yuan (2024)  ·  UAV RGB 영상 + 6 단계 발달 단계 라벨")

    # Left: Source & dataset specs
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.4),
                "■  공식 데이터셋 사양",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    specs = [
        ("출처",                  "Yuan, W. (MDPI Data, 2024)"),
        ("종류",                  "UAV 기반 RGB 영상 객체 검출"),
        ("공식 영상 수",          "6,120 장 (양성 3,600 + 음성 2,520)"),
        ("공식 박스 주석 수",     "110,467 개"),
        ("해상도",                "1,920 × 1,080 픽셀"),
        ("수집 일자",             "8 일 (04/19 ~ 05/21, 2020)"),
        ("라벨 형식",             "YOLO / Darknet 형식"),
        ("클래스 수",             "6 (발달 단계)"),
    ]
    for i, (k, v) in enumerate(specs):
        y = Inches(2.5) + Inches(0.36 * i)
        add_textbox(slide, Inches(0.7), y, Inches(2.0), Inches(0.35),
                    "•  " + k, font_name=FONT_KR, font_size=12,
                    color=DARK_GRAY)
        add_textbox(slide, Inches(2.8), y, Inches(3.7), Inches(0.35),
                    v, font_name=FONT_KR, font_size=12, color=BLACK, bold=True)

    # Right: Filtered subset (used in this study)
    add_textbox(slide, Inches(7.0), Inches(2.0), Inches(5.8), Inches(0.4),
                "■  본 연구 최종 사용 데이터",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    # Highlight box for final dataset
    add_rect(slide, Inches(7.0), Inches(2.5), Inches(5.8), Inches(2.0),
             fill=BLACK, line=None)

    add_textbox(slide, Inches(7.2), Inches(2.6), Inches(5.5), Inches(0.4),
                "품질 필터링 후 최종 데이터",
                font_name=FONT_KR, font_size=11, color=PALE_GRAY)

    add_textbox(slide, Inches(7.2), Inches(2.95), Inches(5.5), Inches(0.6),
                "3,376 장 영상",
                font_name=FONT_KR, font_size=24, bold=True, color=WHITE)
    add_textbox(slide, Inches(7.2), Inches(3.45), Inches(5.5), Inches(0.6),
                "108,792 개 인스턴스",
                font_name=FONT_KR, font_size=24, bold=True, color=WHITE)
    add_textbox(slide, Inches(7.2), Inches(4.05), Inches(5.5), Inches(0.4),
                "→  영상당 평균 약 32.2 개의 봉오리 인스턴스",
                font_name=FONT_KR, font_size=11.5, color=LIGHT_GRAY, italic=True)

    # Split table
    add_textbox(slide, Inches(7.0), Inches(4.7), Inches(5.8), Inches(0.35),
                "■  계층화 무작위 70 : 15 : 15 분할",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    split_data = [
        ("학습 Train", "2,361 장", "74,138 인스턴스 (약 70 %)"),
        ("검증 Val",   "503 장",   "15,818 인스턴스 (약 15 %)"),
        ("테스트 Test", "512 장",  "15,974 인스턴스 (약 15 %)"),
    ]
    y0 = Inches(5.15)
    for i, (split, imgs, instances) in enumerate(split_data):
        y = y0 + Inches(0.38 * i)
        is_test = (i == 2)
        col = BLACK if is_test else DARK_GRAY
        b = is_test
        add_textbox(slide, Inches(7.1), y, Inches(1.6), Inches(0.35),
                    split, font_name=FONT_KR, font_size=12, color=col, bold=b)
        add_textbox(slide, Inches(8.6), y, Inches(1.3), Inches(0.35),
                    imgs, font_name=FONT_EN, font_size=12, color=col, bold=b)
        add_textbox(slide, Inches(9.9), y, Inches(2.9), Inches(0.35),
                    instances, font_name=FONT_KR, font_size=11, color=col)

    # Bottom emphasis
    add_rect(slide, Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.5),
             fill=OFFWHITE, line=BLACK, line_w=0.5)
    add_textbox(slide, Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.5),
                "▶  테스트 분할은 학습·튜닝의 어떠한 단계에서도 사용되지 않음 (정직한 평가 보장)",
                font_name=FONT_KR, font_size=12.5, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 8 — CLASS DISTRIBUTION CHART (the imbalance)
# ====================================================================
def slide_08_class_dist():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 8, 20, "PART 2  ·  관련 연구",
                     "데이터셋의 핵심 도전 — 88.8 배 클래스 불균형",
                     "동상해 방제에 가장 중요한 두 클래스가 데이터에서 가장 희소")

    # Build inline bar chart manually using shapes (grayscale)
    classes = [
        ("Dormant",      492,   0.45),
        ("Silver Tip",   1301,  1.20),
        ("Green Tip",    18552, 17.05),
        ("Pink Cluster", 25751, 23.67),
        ("Bloom",        43667, 40.14),
        ("Petal Fall",   19029, 17.49),
    ]

    chart_left = Inches(0.8)
    chart_top = Inches(2.2)
    bar_h = Inches(0.55)
    gap = Inches(0.13)
    label_w = Inches(2.0)
    bar_max_w = Inches(7.5)
    max_count = max(c[1] for c in classes)

    # Title
    add_textbox(slide, chart_left, chart_top - Inches(0.4),
                Inches(11.0), Inches(0.4),
                "■  최종 데이터셋 (108,792 인스턴스) 의 클래스별 분포",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    for i, (cls, count, pct) in enumerate(classes):
        y = chart_top + i * (bar_h + gap)

        # Use log-like scale via square root for visual balance
        w_frac = (count / max_count) ** 0.5
        bar_w = Emu(int(bar_max_w * w_frac))

        # Class label
        is_rare = i < 2
        col = BLACK if is_rare else DARK_GRAY
        b = is_rare
        add_textbox(slide, chart_left, y, label_w, bar_h,
                    cls, font_name=FONT_EN, font_size=13, bold=b,
                    color=col, align=PP_ALIGN.RIGHT,
                    anchor=MSO_ANCHOR.MIDDLE)

        # Bar
        fill_color = BLACK if is_rare else DARK_GRAY if i < 4 else MID_GRAY
        add_rect(slide, chart_left + label_w + Inches(0.15), y,
                 bar_w, bar_h, fill=fill_color, line=None)

        # Value label
        val_text = f"{count:,}  ({pct:.2f} %)"
        add_textbox(slide, chart_left + label_w + Inches(0.15) + bar_w + Inches(0.1),
                    y, Inches(2.5), bar_h,
                    val_text, font_name=FONT_EN, font_size=12,
                    color=NEAR_BLACK, bold=b,
                    anchor=MSO_ANCHOR.MIDDLE)

        # Mark rare with arrow
        if is_rare:
            add_textbox(slide, chart_left - Inches(0.45), y,
                        Inches(0.3), bar_h, "▶",
                        font_name=FONT_EN, font_size=11, color=BLACK, bold=True,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Right side: key statistics box
    stats_x = Inches(10.5)
    stats_y = Inches(2.2)
    add_rect(slide, stats_x, stats_y, Inches(2.4), Inches(4.2),
             fill=BLACK, line=None)

    add_textbox(slide, stats_x, stats_y + Inches(0.2),
                Inches(2.4), Inches(0.3),
                "핵심 통계", font_name=FONT_KR, font_size=11,
                color=LIGHT_GRAY, align=PP_ALIGN.CENTER, bold=True)

    stats = [
        ("최대 / 최소", "88.8 : 1"),
        ("Buda 기준",  "10 : 1"),
        ("초과 배수",   "약 9 배"),
        ("Dormant",    "492 개"),
        ("Bloom",      "43,667 개"),
        ("총계",       "108,792 개"),
    ]
    for i, (k, v) in enumerate(stats):
        y = stats_y + Inches(0.65) + i * Inches(0.55)
        add_textbox(slide, stats_x + Inches(0.15), y, Inches(2.1), Inches(0.25),
                    k, font_name=FONT_KR, font_size=10, color=PALE_GRAY)
        add_textbox(slide, stats_x + Inches(0.15), y + Inches(0.2),
                    Inches(2.1), Inches(0.3),
                    v, font_name=FONT_EN, font_size=14, color=WHITE, bold=True)

    # Bottom takeaway
    add_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
             fill=OFFWHITE, line=BLACK, line_w=0.5)
    add_textbox(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
                "▶  희소 클래스 (Dormant·Silver Tip) 가 농업적으로 가장 중요  →  표준 학습으로는 학습 신호 부족",
                font_name=FONT_KR, font_size=12.5, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 9 — PROPOSED ARCHITECTURE
# ====================================================================
def slide_09_architecture():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 9, 20, "PART 3  ·  제안 프레임워크",
                     "YOLOv11s-P2-768-stack 아키텍처",
                     "기여 ① — stride-4 P2 검출 헤드 + 768 × 768 입력 해상도")

    # Left: Standard YOLOv11s
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.4),
                "표준 YOLOv11s (Baseline)",
                font_name=FONT_KR, font_size=14, bold=True, color=MID_GRAY,
                align=PP_ALIGN.CENTER)

    # Box for baseline
    add_rect(slide, Inches(0.5), Inches(2.5), Inches(6.0), Inches(4.0),
             fill=OFFWHITE, line=LIGHT_GRAY, line_w=1.0)

    # Architecture flow text
    items_base = [
        ("입력",         "640 × 640 × 3"),
        ("백본",         "YOLOv11s (9.4 M)"),
        ("",             "C3k2 + C2PSA"),
        ("넥",           "FPN + PAN"),
        ("",             ""),
        ("검출 헤드",    "  P3  (stride 8)"),
        ("",             "  P4  (stride 16)"),
        ("",             "  P5  (stride 32)"),
        ("",             ""),
        ("성능 (베이스라인)", "mAP@0.5  =  0.6726"),
    ]
    for i, (k, v) in enumerate(items_base):
        y = Inches(2.7) + Inches(0.35 * i)
        if k:
            add_textbox(slide, Inches(0.8), y, Inches(2.0), Inches(0.32),
                        k, font_name=FONT_KR, font_size=11,
                        color=DARK_GRAY, bold=True)
        if v:
            add_textbox(slide, Inches(2.8), y, Inches(3.5), Inches(0.32),
                        v, font_name=FONT_EN, font_size=11.5,
                        color=NEAR_BLACK)

    # Arrow in middle
    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                   Inches(6.6), Inches(4.0),
                                   Inches(0.7), Inches(0.5))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = BLACK
    arrow.line.fill.background()

    # Right: Proposed YOLOv11s-P2-768
    add_textbox(slide, Inches(7.4), Inches(2.0), Inches(5.5), Inches(0.4),
                "★ 제안 YOLOv11s-P2-768-stack",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER)

    # Box for proposed (thicker border)
    add_rect(slide, Inches(7.4), Inches(2.5), Inches(5.5), Inches(4.0),
             fill=WHITE, line=BLACK, line_w=2.0)

    items_prop = [
        ("입력",         "768 × 768 × 3   ★"),
        ("백본",         "YOLOv11s (9.4 M)"),
        ("",             "C3k2 + C2PSA"),
        ("넥",           "FPN + PAN (P2 확장)"),
        ("",             ""),
        ("검출 헤드",    "  P2  (stride 4)  ★ 추가"),
        ("",             "  P3  (stride 8)"),
        ("",             "  P4  (stride 16)"),
        ("",             "  P5  (stride 32)"),
        ("성능 (제안)",  "mAP@0.5  =  0.7124  ★"),
    ]
    for i, (k, v) in enumerate(items_prop):
        y = Inches(2.7) + Inches(0.35 * i)
        has_star = "★" in v
        if k:
            add_textbox(slide, Inches(7.7), y, Inches(2.0), Inches(0.32),
                        k, font_name=FONT_KR, font_size=11,
                        color=DARK_GRAY, bold=True)
        if v:
            add_textbox(slide, Inches(9.7), y, Inches(3.2), Inches(0.32),
                        v, font_name=FONT_EN, font_size=11.5,
                        color=BLACK if has_star else NEAR_BLACK,
                        bold=has_star)

    # Bottom: improvements
    add_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
                "▶  P2 헤드  +1.2 M params (+ 13 %)   ·   "
                "768 영역 1.44 ×   ·   mAP@0.5  + 3.98 pp 향상",
                font_name=FONT_KR, font_size=12.5, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 10 — TRAINING STACK
# ====================================================================
def slide_10_training():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 10, 20, "PART 3  ·  제안 프레임워크",
                     "결정론적 불균형 인식 학습 스택",
                     "기여 ② — 세 하이퍼파라미터의 결합으로 희소 클래스 학습 강화")

    # Three components in horizontal cards
    comps = [
        ("①", "cls = 1.5",
         "분류 손실 가중치",
         "표준 0.5 → 1.5\n(약 3 배 강화)",
         "희소 클래스 학습\n신호 직접 증폭"),
        ("②", "label_smoothing = 0.1",
         "Label Smoothing",
         "one-hot → soft target\n(0.90 / 0.02 × 5)",
         "과신뢰 예측 억제\n기울기 발산 완충"),
        ("③", "cos_lr = True",
         "Cosine LR Schedule",
         "lr0 = 0.01\nlrf = 0.01",
         "후반부 진동 제거\n작은 배치 안정화"),
    ]

    card_w = Inches(4.0)
    card_h = Inches(3.7)
    gap = Inches(0.13)
    total = card_w * 3 + gap * 2
    start_x = (SLIDE_W - total) / 2

    for i, (num, code, kr, val, effect) in enumerate(comps):
        x = start_x + (card_w + gap) * i
        y = Inches(2.0)

        # Card
        add_rect(slide, x, y, card_w, card_h, fill=WHITE, line=BLACK, line_w=1.0)

        # Top number band
        add_rect(slide, x, y, card_w, Inches(0.5), fill=BLACK, line=None)
        add_textbox(slide, x, y, card_w, Inches(0.5),
                    f"{num}  {kr}",
                    font_name=FONT_KR, font_size=14, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Code (monospace)
        add_rect(slide, x + Inches(0.25), y + Inches(0.7),
                 card_w - Inches(0.5), Inches(0.5),
                 fill=PALE_GRAY, line=None)
        add_textbox(slide, x + Inches(0.25), y + Inches(0.7),
                    card_w - Inches(0.5), Inches(0.5),
                    code, font_name=FONT_MONO, font_size=14, bold=True,
                    color=BLACK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Value
        add_textbox(slide, x + Inches(0.25), y + Inches(1.35),
                    card_w - Inches(0.5), Inches(0.7),
                    val, font_name=FONT_KR, font_size=11.5,
                    color=DARK_GRAY, align=PP_ALIGN.CENTER)

        # Divider
        add_line(slide, x + Inches(0.4), y + Inches(2.1),
                 card_w - Inches(0.8), 0, color=LIGHT_GRAY, weight=0.5)

        # Effect
        add_textbox(slide, x + Inches(0.25), y + Inches(2.25),
                    card_w - Inches(0.5), Inches(0.4),
                    "효과", font_name=FONT_KR, font_size=10,
                    color=MID_GRAY, align=PP_ALIGN.CENTER, italic=True)
        add_textbox(slide, x + Inches(0.25), y + Inches(2.6),
                    card_w - Inches(0.5), Inches(1.0),
                    effect, font_name=FONT_KR, font_size=12,
                    color=NEAR_BLACK, bold=True, align=PP_ALIGN.CENTER)

    # Bottom: key principle
    add_rect(slide, Inches(0.5), Inches(6.0), Inches(12.3), Inches(0.55),
             fill=OFFWHITE, line=BLACK, line_w=0.7)
    add_textbox(slide, Inches(0.5), Inches(6.0), Inches(12.3), Inches(0.55),
                "▶  핵심 원칙: 세 요소는  '결합 적용' 시에만 안정 수렴 — 합성 데이터·오버샘플링 미사용",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.5),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.5),
                "▶  통계 검증: 3 시드(7, 42, 1) 평균 mAP@0.5 = 0.7039 ,  σ = 0.0077  (안정성 기준 σ < 0.01 만족)",
                font_name=FONT_KR, font_size=12.5, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 11 — INFERENCE PIPELINE (WBF + TTA)
# ====================================================================
def slide_11_inference():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 11, 20, "PART 3  ·  제안 프레임워크",
                     "패러다임 다양성 앙상블 + Multi-Scale TTA",
                     "기여 ③ — 9 스트림 (3 모형 × 3 스케일) → 단일 WBF 융합")

    # Top: input
    add_rect(slide, Inches(5.5), Inches(2.0), Inches(2.3), Inches(0.55),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(5.5), Inches(2.0), Inches(2.3), Inches(0.55),
                "입력 영상\n1,920 × 1,080",
                font_name=FONT_KR, font_size=11, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Three model paths (vertical)
    models = [
        ("YOLOv11s",        "CNN",         "576 / 640 / 704"),
        ("YOLOv11s-P2-768★","CNN (제안)",  "640 / 768 / 896"),
        ("RT-DETR-l",       "Transformer", "576 / 640 / 704"),
    ]
    box_w = Inches(3.7)
    gap = Inches(0.3)
    total_w = box_w * 3 + gap * 2
    start_x = (SLIDE_W - total_w) / 2
    y_top = Inches(2.9)

    for i, (model, kind, scales) in enumerate(models):
        x = start_x + i * (box_w + gap)
        is_star = "★" in model
        # Model box
        border_w = 2.0 if is_star else 1.0
        add_rect(slide, x, y_top, box_w, Inches(1.6),
                 fill=WHITE if not is_star else OFFWHITE,
                 line=BLACK, line_w=border_w)

        # Model name
        add_textbox(slide, x, y_top + Inches(0.1), box_w, Inches(0.4),
                    model, font_name=FONT_EN, font_size=13, bold=True,
                    color=BLACK, align=PP_ALIGN.CENTER)

        # Kind label
        kind_text = f"({kind})"
        add_textbox(slide, x, y_top + Inches(0.45), box_w, Inches(0.3),
                    kind_text, font_name=FONT_KR, font_size=10,
                    color=MID_GRAY, italic=True, align=PP_ALIGN.CENTER)

        # 3 scales
        add_textbox(slide, x, y_top + Inches(0.8), box_w, Inches(0.3),
                    "3 추론 해상도 (px)", font_name=FONT_KR, font_size=10,
                    color=DARK_GRAY, align=PP_ALIGN.CENTER)
        add_textbox(slide, x, y_top + Inches(1.1), box_w, Inches(0.45),
                    scales, font_name=FONT_MONO, font_size=12, bold=True,
                    color=BLACK, align=PP_ALIGN.CENTER)

        # Arrow down (input → model)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                    x + box_w/2 - Inches(0.15),
                                    Inches(2.55), Inches(0.3), Inches(0.3))
        ar.fill.solid(); ar.fill.fore_color.rgb = BLACK
        ar.line.fill.background()

    # 9 streams label
    add_textbox(slide, Inches(0.5), Inches(4.65), Inches(12.3), Inches(0.4),
                "→  영상당 총 3 모형 × 3 스케일 = 9 개 예측 스트림",
                font_name=FONT_KR, font_size=13, italic=True, color=DARK_GRAY,
                align=PP_ALIGN.CENTER)

    # Down arrows from each box to WBF
    for i in range(3):
        x = start_x + i * (box_w + gap) + box_w/2 - Inches(0.15)
        ar = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                    x, Inches(5.1), Inches(0.3), Inches(0.3))
        ar.fill.solid(); ar.fill.fore_color.rgb = BLACK
        ar.line.fill.background()

    # WBF box
    add_rect(slide, Inches(2.5), Inches(5.55), Inches(8.3), Inches(0.8),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(2.5), Inches(5.55), Inches(8.3), Inches(0.4),
                "Weighted Box Fusion (WBF)",
                font_name=FONT_EN, font_size=16, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(2.5), Inches(5.92), Inches(8.3), Inches(0.4),
                "iou_thr = 0.65  ·  skip_box_thr = 0.05  ·  검증 분할에서만 튜닝",
                font_name=FONT_KR, font_size=11, color=LIGHT_GRAY,
                align=PP_ALIGN.CENTER)

    # Final result
    add_textbox(slide, Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.55),
                "최종 검출 결과   →   mAP@0.5  =  0.7229   (단일 시드 대비 + 1.05 pp)",
                font_name=FONT_KR, font_size=15, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 12 — EXPERIMENTAL SETUP
# ====================================================================
def slide_12_setup():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 12, 20, "PART 4  ·  실험 결과",
                     "실험 환경 — 보급형 노트북 단일 GPU",
                     "데이터센터급 가속기 없이 약 30 GPU 시간으로 종단간 재현 가능")

    # Left: Hardware
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.4),
                "■  하드웨어 (Hardware)",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    hw_items = [
        ("Model",          "ASUS TUF Dash F15"),
        ("CPU",            "Intel Core i7-12650H  (10C / 16T)"),
        ("GPU",            "★  NVIDIA RTX 3060 Laptop"),
        ("VRAM",           "★  6 GB GDDR6  (핵심 제약)"),
        ("System RAM",     "16 GB DDR5"),
        ("Storage",        "NVMe SSD"),
        ("OS",             "Windows 11"),
    ]
    for i, (k, v) in enumerate(hw_items):
        y = Inches(2.5) + Inches(0.4 * i)
        is_star = "★" in v
        col = BLACK if is_star else DARK_GRAY
        b = is_star
        add_textbox(slide, Inches(0.7), y, Inches(1.8), Inches(0.35),
                    "•  " + k, font_name=FONT_KR, font_size=12, color=DARK_GRAY)
        add_textbox(slide, Inches(2.5), y, Inches(4.0), Inches(0.35),
                    v, font_name=FONT_EN, font_size=12, color=col, bold=b)

    # Right: Software
    add_textbox(slide, Inches(7.0), Inches(2.0), Inches(5.8), Inches(0.4),
                "■  소프트웨어 (Software)",
                font_name=FONT_KR, font_size=14, bold=True, color=BLACK)

    sw_items = [
        ("Language",       "Python 3.10"),
        ("Framework",      "PyTorch 2.x  (CUDA 12.1)"),
        ("Library",        "Ultralytics 8.2"),
        ("Mixed Precision","AMP (FP16) 활성화"),
        ("DataLoader",     "workers = 0  (Windows OneDrive)"),
        ("WBF",            "weighted-boxes-fusion 1.0.9"),
        ("SAHI",           "sahi 0.11.x"),
    ]
    for i, (k, v) in enumerate(sw_items):
        y = Inches(2.5) + Inches(0.4 * i)
        add_textbox(slide, Inches(7.2), y, Inches(1.8), Inches(0.35),
                    "•  " + k, font_name=FONT_KR, font_size=12, color=DARK_GRAY)
        add_textbox(slide, Inches(9.0), y, Inches(3.8), Inches(0.35),
                    v, font_name=FONT_EN, font_size=12, color=NEAR_BLACK)

    # Bottom: seeds
    add_rect(slide, Inches(0.5), Inches(6.0), Inches(12.3), Inches(0.5),
             fill=PALE_GRAY, line=BLACK, line_w=0.5)
    add_textbox(slide, Inches(0.5), Inches(6.0), Inches(12.3), Inches(0.5),
                "재현성 보장:  PyTorch + NumPy + Python  3 위치 시드 고정  ·  실험 시드 = {7, 42, 1}",
                font_name=FONT_KR, font_size=12.5, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.5),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(6.65), Inches(12.3), Inches(0.5),
                "▶  전체 파이프라인 (4 모형 학습 + 앙상블 + TTA + SAHI 평가)  ≈  약 30 GPU 시간",
                font_name=FONT_KR, font_size=12.5, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 13 — SINGLE MODEL COMPARISON (key results slide)
# ====================================================================
def slide_13_results():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 13, 20, "PART 4  ·  실험 결과",
                     "단일 모델 성능 비교 (테스트 분할 mAP@0.5)",
                     "제안 모형이 모든 비교 모델을 능가  ·  약 1/3 매개변수로 최대 성능")

    # Bar chart manually
    models = [
        ("YOLOv8s",                          0.6668, "11.2 M params",  False, False),
        ("YOLOv11s (베이스라인)",            0.6726, "9.4 M params",   False, True),
        ("RT-DETR-l",                        0.6914, "32.0 M params",  False, False),
        ("YOLOv11s-P2-768 (시드 7)",         0.6973, "10.6 M params",  True,  False),
        ("YOLOv11s-P2-768 (시드 42)",        0.7019, "10.6 M params",  True,  False),
        ("YOLOv11s-P2-768 (시드 1)  ★최강",  0.7124, "10.6 M params",  True,  False),
    ]

    chart_x = Inches(0.6)
    chart_y = Inches(2.1)
    bar_h = Inches(0.55)
    gap = Inches(0.13)
    label_w = Inches(4.5)
    bar_max_w = Inches(5.5)
    val_min = 0.65
    val_max = 0.72

    # Title
    add_textbox(slide, chart_x, chart_y - Inches(0.4),
                Inches(11.0), Inches(0.4),
                "■  네 단일 모델의 테스트 mAP@0.5 비교",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    for i, (name, val, params, is_proposed, is_baseline) in enumerate(models):
        y = chart_y + i * (bar_h + gap)

        # Name
        if is_proposed:
            col = BLACK; b = True
        elif is_baseline:
            col = NEAR_BLACK; b = True
        else:
            col = DARK_GRAY; b = False
        add_textbox(slide, chart_x, y, label_w, bar_h,
                    name, font_name=FONT_KR, font_size=12, bold=b, color=col,
                    align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

        # Bar
        w_frac = (val - val_min) / (val_max - val_min)
        bar_w = Emu(int(bar_max_w * w_frac))
        fill = BLACK if is_proposed else (NEAR_BLACK if is_baseline else MID_GRAY)
        add_rect(slide, chart_x + label_w + Inches(0.15), y, bar_w, bar_h,
                 fill=fill, line=None)

        # Value label inside or outside bar
        val_text = f"{val:.4f}"
        add_textbox(slide,
                    chart_x + label_w + Inches(0.15) + bar_w + Inches(0.1),
                    y, Inches(1.5), bar_h,
                    val_text, font_name=FONT_EN, font_size=13, bold=b,
                    color=BLACK, anchor=MSO_ANCHOR.MIDDLE)

        # Params (far right)
        add_textbox(slide, Inches(11.7), y, Inches(1.4), bar_h,
                    params, font_name=FONT_EN, font_size=10,
                    color=MID_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE,
                    align=PP_ALIGN.RIGHT)

        # Star marker for best
        if is_proposed and "최강" in name:
            add_textbox(slide, Inches(0.15), y, Inches(0.4), bar_h, "★",
                        font_name=FONT_EN, font_size=16, color=BLACK, bold=True,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom: improvement summary
    y_summary = Inches(6.45)
    add_rect(slide, Inches(0.5), y_summary, Inches(12.3), Inches(0.7),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), y_summary, Inches(12.3), Inches(0.4),
                "▶  YOLOv11s 베이스라인 (0.6726) → 제안 최강 시드 1 (0.7124)",
                font_name=FONT_KR, font_size=13, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, Inches(0.5), y_summary + Inches(0.35),
                Inches(12.3), Inches(0.35),
                "+ 3.98 퍼센트 포인트   ·   매개변수는 RT-DETR-l 의 약 1/3 수준 (10.6 M vs 32 M)",
                font_name=FONT_KR, font_size=12, color=LIGHT_GRAY, italic=True,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 14 — ABLATION STUDY (waterfall chart)
# ====================================================================
def slide_14_ablation():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 14, 20, "PART 4  ·  실험 결과",
                     "Ablation Study — 누적 향상 분석",
                     "각 보강이 독립적으로 의미 있는 기여를 제공  ·  총 + 5.03 pp 향상")

    # Waterfall data
    steps = [
        ("YOLOv11s 베이스라인",          0.6726, "기준점",       False),
        ("+ P2 헤드 추가",               0.6841, "+1.15 pp",     False),
        ("+ 768 × 768 입력 해상도",       0.6921, "+0.80 pp",     False),
        ("+ 결정론적 학습 스택",          0.6973, "+0.52 pp",     False),
        ("(최강 시드 1)",                0.7124, "+1.51 pp",     False),
        ("+ 패러다임 다양성 WBF",        0.7160, "+0.36 pp",     False),
        ("+ Multi-Scale TTA  (최종)",    0.7229, "+0.69 pp",     True),
    ]

    chart_x = Inches(0.6)
    chart_y = Inches(2.1)
    bar_w = Inches(1.45)
    gap = Inches(0.15)
    label_h = Inches(0.6)
    val_min = 0.66
    val_max = 0.73
    bar_max_h = Inches(3.5)

    # Title
    add_textbox(slide, chart_x, chart_y - Inches(0.4),
                Inches(11.0), Inches(0.4),
                "■  베이스라인 → 최종 파이프라인의 단계별 누적 향상 (Waterfall)",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    for i, (name, val, change, is_final) in enumerate(steps):
        x = chart_x + i * (bar_w + gap)

        # Bar height proportional
        h_frac = (val - val_min) / (val_max - val_min)
        bar_h = Emu(int(bar_max_h * h_frac))

        # Bar from bottom
        bar_bottom = chart_y + bar_max_h + Inches(0.2)
        bar_top = bar_bottom - bar_h

        fill = BLACK if is_final else (DARK_GRAY if i in [0,4] else MID_GRAY)
        add_rect(slide, x, bar_top, bar_w, bar_h, fill=fill, line=None)

        # Value on top
        add_textbox(slide, x, bar_top - Inches(0.45), bar_w, Inches(0.4),
                    f"{val:.4f}", font_name=FONT_EN, font_size=12, bold=True,
                    color=BLACK, align=PP_ALIGN.CENTER)

        # Change below value
        if change != "기준점":
            add_textbox(slide, x, bar_top - Inches(0.2), bar_w, Inches(0.3),
                        change, font_name=FONT_EN, font_size=10,
                        color=MID_GRAY, align=PP_ALIGN.CENTER, italic=True)

        # Name below bar
        add_textbox(slide, x - Inches(0.1), bar_bottom + Inches(0.05),
                    bar_w + Inches(0.2), Inches(0.85),
                    name, font_name=FONT_KR, font_size=10,
                    color=BLACK if is_final else DARK_GRAY,
                    bold=is_final, align=PP_ALIGN.CENTER)

    # Bottom takeaway
    y_summary = Inches(6.55)
    add_rect(slide, Inches(0.5), y_summary, Inches(12.3), Inches(0.55),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), y_summary, Inches(12.3), Inches(0.55),
                "▶  최종 누적 향상  =  + 5.03 퍼센트 포인트  "
                "(0.6726  →  0.7229)",
                font_name=FONT_KR, font_size=14, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 15 — KEY RESULT: Dormant + Silver Tip improvement
# ====================================================================
def slide_15_key_result():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 15, 20, "PART 4  ·  실험 결과",
                     "본 연구의 가장 중요한 결과",
                     "동상해 방제에 가장 중요한 두 클래스의 극적 향상")

    # Two big improvement boxes side by side
    classes = [
        ("Dormant",     "휴면",       "-12 ℃",  0.3806, 0.5180, 13.74),
        ("Silver Tip",  "은빛 선단",  "-9 ℃",   0.5171, 0.6208, 10.37),
    ]

    box_w = Inches(5.8)
    gap = Inches(0.4)
    total = box_w * 2 + gap
    start_x = (SLIDE_W - total) / 2

    for i, (cls_en, cls_kr, temp, base, final, gain) in enumerate(classes):
        x = start_x + i * (box_w + gap)
        y = Inches(2.05)

        # Outer card
        add_rect(slide, x, y, box_w, Inches(4.5),
                 fill=WHITE, line=BLACK, line_w=2.0)

        # Header band
        add_rect(slide, x, y, box_w, Inches(0.8), fill=BLACK, line=None)
        add_textbox(slide, x, y + Inches(0.05), box_w, Inches(0.4),
                    cls_en, font_name=FONT_EN, font_size=22, bold=True,
                    color=WHITE, align=PP_ALIGN.CENTER)
        add_textbox(slide, x, y + Inches(0.45), box_w, Inches(0.3),
                    f"{cls_kr}   ·   임계 온도 {temp}",
                    font_name=FONT_KR, font_size=12, color=PALE_GRAY,
                    align=PP_ALIGN.CENTER)

        # Before / After comparison
        # Baseline
        add_textbox(slide, x + Inches(0.3), y + Inches(1.0),
                    Inches(2.4), Inches(0.3),
                    "베이스라인 AP@0.5",
                    font_name=FONT_KR, font_size=11, color=MID_GRAY,
                    align=PP_ALIGN.CENTER)
        add_textbox(slide, x + Inches(0.3), y + Inches(1.35),
                    Inches(2.4), Inches(0.7),
                    f"{base:.4f}",
                    font_name=FONT_EN, font_size=32, color=MID_GRAY, bold=True,
                    align=PP_ALIGN.CENTER)

        # Arrow
        ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                    x + Inches(2.75), y + Inches(1.55),
                                    Inches(0.4), Inches(0.4))
        ar.fill.solid(); ar.fill.fore_color.rgb = BLACK
        ar.line.fill.background()

        # Final
        add_textbox(slide, x + Inches(3.1), y + Inches(1.0),
                    Inches(2.4), Inches(0.3),
                    "최종 파이프라인 AP@0.5",
                    font_name=FONT_KR, font_size=11, color=BLACK,
                    align=PP_ALIGN.CENTER, bold=True)
        add_textbox(slide, x + Inches(3.1), y + Inches(1.35),
                    Inches(2.4), Inches(0.7),
                    f"{final:.4f}",
                    font_name=FONT_EN, font_size=32, color=BLACK, bold=True,
                    align=PP_ALIGN.CENTER)

        # Big improvement label
        add_rect(slide, x + Inches(0.3), y + Inches(2.4),
                 box_w - Inches(0.6), Inches(1.2),
                 fill=BLACK, line=None)
        add_textbox(slide, x + Inches(0.3), y + Inches(2.45),
                    box_w - Inches(0.6), Inches(0.4),
                    "AP@0.5 향상",
                    font_name=FONT_KR, font_size=12, color=PALE_GRAY,
                    align=PP_ALIGN.CENTER)
        add_textbox(slide, x + Inches(0.3), y + Inches(2.75),
                    box_w - Inches(0.6), Inches(0.8),
                    f"+ {gain:.2f}  pp",
                    font_name=FONT_EN, font_size=38, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER)

        # Clinical importance note
        add_textbox(slide, x + Inches(0.3), y + Inches(3.75),
                    box_w - Inches(0.6), Inches(0.7),
                    "→  동상해 방제 활성화\n     의사 결정에 가장 중요",
                    font_name=FONT_KR, font_size=11.5, color=NEAR_BLACK,
                    align=PP_ALIGN.CENTER, italic=True)

    # Bottom emphasis
    add_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
             fill=OFFWHITE, line=BLACK, line_w=0.7)
    add_textbox(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
                "▶  두 희소 클래스 모두 AP > 0.50  →  방제 활성화 임계점 만족",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 16 — MULTI-SEED STABILITY
# ====================================================================
def slide_16_stability():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 16, 20, "PART 4  ·  실험 결과",
                     "다중 시드 안정성 분석",
                     "본 결과가 우연한 시드 운이 아닌  학습 레시피의 안정적 효과임을 입증")

    # Left: 3 seed bars
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.5), Inches(0.4),
                "■  세 독립 시드의 테스트 mAP@0.5",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    seeds = [
        ("Seed  7",  0.6973, "+ 2.47 pp"),
        ("Seed 42",  0.7019, "+ 2.93 pp"),
        ("Seed  1",  0.7124, "+ 3.98 pp"),
    ]
    chart_x = Inches(0.6)
    chart_y = Inches(2.6)
    bar_h = Inches(0.7)
    gap = Inches(0.2)
    label_w = Inches(1.6)
    bar_max_w = Inches(3.5)
    val_min = 0.67
    val_max = 0.72

    for i, (seed, val, gain) in enumerate(seeds):
        y = chart_y + i * (bar_h + gap)
        is_max = (i == 2)

        add_textbox(slide, chart_x, y, label_w, bar_h,
                    seed, font_name=FONT_EN, font_size=14, bold=True,
                    color=BLACK, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

        w_frac = (val - val_min) / (val_max - val_min)
        bar_w = Emu(int(bar_max_w * w_frac))
        fill = BLACK if is_max else DARK_GRAY
        add_rect(slide, chart_x + label_w + Inches(0.15), y,
                 bar_w, bar_h, fill=fill, line=None)

        add_textbox(slide,
                    chart_x + label_w + Inches(0.15) + bar_w + Inches(0.1),
                    y, Inches(2.0), bar_h,
                    f"{val:.4f}", font_name=FONT_EN, font_size=15,
                    color=BLACK, bold=True, anchor=MSO_ANCHOR.MIDDLE)

        add_textbox(slide, Inches(6.0), y, Inches(1.5), bar_h,
                    f"({gain})", font_name=FONT_EN, font_size=12,
                    color=MID_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE)

    # Baseline reference line
    base_x = chart_x + label_w + Inches(0.15) + Emu(int(bar_max_w * (0.6726 - val_min) / (val_max - val_min)))
    add_line(slide, base_x, chart_y, 0,
             Inches(bar_h.inches * 3 + gap.inches * 2 + 0.1),
             color=BLACK, weight=1.5)
    add_textbox(slide, base_x - Inches(0.7), chart_y - Inches(0.3),
                Inches(1.4), Inches(0.3),
                "↑  YOLOv11s\nbaseline 0.6726",
                font_name=FONT_KR, font_size=9.5, italic=True,
                color=DARK_GRAY, align=PP_ALIGN.CENTER)

    # Right: statistics summary
    stats_x = Inches(8.3)
    add_rect(slide, stats_x, Inches(2.0), Inches(4.5), Inches(4.6),
             fill=BLACK, line=None)

    add_textbox(slide, stats_x, Inches(2.2), Inches(4.5), Inches(0.35),
                "통계 요약 (Statistics)",
                font_name=FONT_KR, font_size=12, color=LIGHT_GRAY,
                align=PP_ALIGN.CENTER, bold=True, italic=True)

    stat_items = [
        ("mean",    "0.7039"),
        ("σ",       "0.0077"),
        ("min",     "0.6973"),
        ("max",     "0.7124"),
        ("range",   "0.0151"),
        ("σ < 0.01", "✓  안정"),
    ]
    for i, (k, v) in enumerate(stat_items):
        y = Inches(2.7) + i * Inches(0.55)
        add_textbox(slide, stats_x + Inches(0.4), y, Inches(1.4), Inches(0.45),
                    k, font_name=FONT_EN, font_size=15,
                    color=PALE_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, stats_x + Inches(1.9), y, Inches(2.4), Inches(0.45),
                    v, font_name=FONT_EN, font_size=18,
                    color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE,
                    align=PP_ALIGN.LEFT)

    # Bottom
    add_rect(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
             fill=PALE_GRAY, line=BLACK, line_w=0.7)
    add_textbox(slide, Inches(0.5), Inches(6.7), Inches(12.3), Inches(0.45),
                "▶  모든 시드가 베이스라인을 초과  ·  σ = 0.0077  <  0.01 (안정 기준 충족)",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 17 — ENSEMBLE + SAHI NEGATIVE
# ====================================================================
def slide_17_ensemble_sahi():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 17, 20, "PART 4  ·  실험 결과",
                     "앙상블의 핵심 발견  +  SAHI 부정적 결과",
                     "패러다임 다양성 = 향상  ·  SAHI 일괄 적용 = 회귀")

    # Left: Ensemble finding
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.4),
                "■  앙상블 — 패러다임 다양성의 가치",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    ens = [
        ("단일 시드 1",                       0.7124, "기준점",   False),
        ("CNN 동질 앙상블 (3 모형)",          0.6982, "− 1.42 pp", False),
        ("패러다임 다양성 WBF",                0.7160, "+ 0.36 pp", True),
        ("패러다임 다양성 + TTA",              0.7229, "+ 1.05 pp", True),
    ]
    y0 = Inches(2.55)
    for i, (name, val, change, positive) in enumerate(ens):
        y = y0 + i * Inches(0.55)
        add_textbox(slide, Inches(0.6), y, Inches(3.4), Inches(0.5),
                    name, font_name=FONT_KR, font_size=12,
                    color=BLACK if positive else DARK_GRAY,
                    bold=positive, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, Inches(4.0), y, Inches(1.3), Inches(0.5),
                    f"{val:.4f}", font_name=FONT_EN, font_size=13,
                    color=BLACK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        symbol = "✓" if positive else ("✗" if change.startswith("−") else "·")
        add_textbox(slide, Inches(5.3), y, Inches(0.4), Inches(0.5),
                    symbol, font_name=FONT_EN, font_size=14,
                    color=BLACK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
                    align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(5.6), y, Inches(1.4), Inches(0.5),
                    change, font_name=FONT_EN, font_size=11,
                    color=NEAR_BLACK if positive else MID_GRAY,
                    italic=True, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, Inches(0.5), Inches(5.0), Inches(6.2), Inches(0.4),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), Inches(5.0), Inches(6.2), Inches(0.4),
                "▶  CNN+Transformer 결합이 모형 수 증가보다 효과적",
                font_name=FONT_KR, font_size=11, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Right: SAHI negative results
    add_textbox(slide, Inches(7.0), Inches(2.0), Inches(5.8), Inches(0.4),
                "■  SAHI 부정적 결과 (학술적 정직성)",
                font_name=FONT_KR, font_size=13, bold=True, color=BLACK)

    sahi = [
        ("단일 모형 (SAHI 없음)",            0.7124,  "기준점"),
        ("SAHI  640 × 640  (중첩 20 %)",       0.6047,  "− 10.77 pp"),
        ("SAHI  1280 × 1280  (중첩 25 %)",     0.6785,  "− 3.39 pp"),
    ]
    y0 = Inches(2.55)
    for i, (name, val, change) in enumerate(sahi):
        y = y0 + i * Inches(0.7)
        is_neg = change.startswith("−")
        add_textbox(slide, Inches(7.1), y, Inches(3.7), Inches(0.6),
                    name, font_name=FONT_KR, font_size=11,
                    color=BLACK if i == 0 else DARK_GRAY,
                    bold=(i == 0), anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, Inches(10.8), y, Inches(1.0), Inches(0.6),
                    f"{val:.4f}", font_name=FONT_EN, font_size=13,
                    color=BLACK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
                    align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(11.8), y, Inches(1.0), Inches(0.6),
                    change, font_name=FONT_EN, font_size=11,
                    color=BLACK if is_neg else MID_GRAY, bold=is_neg,
                    italic=True, anchor=MSO_ANCHOR.MIDDLE)

    # Cause of regression
    add_rect(slide, Inches(7.0), Inches(4.7), Inches(5.8), Inches(0.4),
             fill=PALE_GRAY, line=LIGHT_GRAY, line_w=0.5)
    add_textbox(slide, Inches(7.0), Inches(4.7), Inches(5.8), Inches(0.4),
                "원인:  큰 꽃송이가 픽셀 경계에서 분리",
                font_name=FONT_KR, font_size=11, bold=True, color=DARK_GRAY,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, Inches(7.0), Inches(5.1), Inches(5.8), Inches(0.4),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(7.0), Inches(5.1), Inches(5.8), Inches(0.4),
                "향후 연구:  클래스 조건부 SAHI",
                font_name=FONT_KR, font_size=11, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom takeaway
    add_rect(slide, Inches(0.5), Inches(5.95), Inches(12.3), Inches(1.2),
             fill=OFFWHITE, line=BLACK, line_w=0.7)
    add_textbox(slide, Inches(0.7), Inches(6.05), Inches(12.0), Inches(0.4),
                "▶  핵심 발견 1:  앙상블 = 단순 모형 수 증가 ✗  /  패러다임 이질성 도입 ✓",
                font_name=FONT_KR, font_size=12.5, bold=True, color=BLACK)
    add_textbox(slide, Inches(0.7), Inches(6.45), Inches(12.0), Inches(0.4),
                "▶  핵심 발견 2:  SAHI 일괄 적용은 본 데이터셋에서 회귀  →  객체 크기 분포 고려한 조건부 적용 필요",
                font_name=FONT_KR, font_size=12.5, bold=True, color=BLACK)
    add_textbox(slide, Inches(0.7), Inches(6.85), Inches(12.0), Inches(0.3),
                "    부정적 결과 투명한 보고는 본 연구의 학술적 정직성",
                font_name=FONT_KR, font_size=11, color=MID_GRAY, italic=True)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 18 — CONTRIBUTIONS SUMMARY
# ====================================================================
def slide_18_contributions():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 18, 20, "PART 5  ·  결론",
                     "본 연구의 네 가지 기여 — 종합",
                     "아키텍처  ·  학습  ·  추론  ·  정직성")

    contribs = [
        ("①", "아키텍처",          "Architecture",
         "YOLOv11s-P2-768-stack 통합 설계  ·  6 GB GPU 환경의 가능 조건 선택",
         "+ 1.2 M params (+ 13 %)"),
        ("②", "학습 레시피",       "Training Recipe",
         "결정론적 불균형 인식 학습 스택  ·  cls + ls + cos_lr 결합",
         "σ = 0.0077  (통계 안정)"),
        ("③", "추론 단계",         "Inference Ensemble",
         "CNN + Transformer 패러다임 다양성 WBF + Multi-Scale TTA",
         "+ 1.05 pp  추가 향상"),
        ("④", "학술적 정직성",     "Transparent Reporting",
         "SAHI 부정적 결과 분석  ·  향후 클래스 조건부 SAHI 방향 제시",
         "− 10.77 / − 3.39 pp 보고"),
    ]

    for i, (num, title_kr, title_en, body, metric) in enumerate(contribs):
        y = Inches(2.0) + i * Inches(0.95)
        # Number band on left
        add_rect(slide, Inches(0.5), y, Inches(0.8), Inches(0.85),
                 fill=BLACK, line=None)
        add_textbox(slide, Inches(0.5), y, Inches(0.8), Inches(0.85),
                    num, font_name=FONT_EN, font_size=28, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # Title KR
        add_textbox(slide, Inches(1.5), y + Inches(0.05),
                    Inches(4.0), Inches(0.4),
                    title_kr, font_name=FONT_KR, font_size=16, bold=True,
                    color=BLACK)
        # Title EN
        add_textbox(slide, Inches(1.5), y + Inches(0.45),
                    Inches(4.0), Inches(0.35),
                    title_en, font_name=FONT_EN, font_size=11, italic=True,
                    color=MID_GRAY)

        # Body
        add_textbox(slide, Inches(5.6), y + Inches(0.1),
                    Inches(5.5), Inches(0.7),
                    body, font_name=FONT_KR, font_size=12, color=NEAR_BLACK,
                    anchor=MSO_ANCHOR.MIDDLE)

        # Metric badge
        add_rect(slide, Inches(11.1), y + Inches(0.2),
                 Inches(1.7), Inches(0.45),
                 fill=PALE_GRAY, line=BLACK, line_w=0.5)
        add_textbox(slide, Inches(11.1), y + Inches(0.2),
                    Inches(1.7), Inches(0.45),
                    metric, font_name=FONT_EN, font_size=10, bold=True,
                    color=BLACK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Final big number
    y_final = Inches(5.95)
    add_rect(slide, Inches(0.5), y_final, Inches(12.3), Inches(1.2),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(0.5), y_final + Inches(0.15),
                Inches(12.3), Inches(0.45),
                "최종 성과",
                font_name=FONT_KR, font_size=14, color=LIGHT_GRAY,
                align=PP_ALIGN.CENTER, italic=True)
    add_textbox(slide, Inches(0.5), y_final + Inches(0.5),
                Inches(12.3), Inches(0.7),
                "mAP@0.5  =  0.7229   ·   + 5.03 pp   ·   Dormant + 13.74 pp   ·   Silver Tip + 10.37 pp",
                font_name=FONT_KR, font_size=18, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 19 — LIMITATIONS & FUTURE WORK
# ====================================================================
def slide_19_future():
    slide = prs.slides.add_slide(BLANK)
    add_slide_header(slide, 19, 20, "PART 5  ·  결론",
                     "연구의 한계 및 향후 연구 방향",
                     "정직한 한계 인식  +  명확한 후속 연구 로드맵")

    # Left: Limitations
    add_rect(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(4.7),
             fill=WHITE, line=BLACK, line_w=1.0)
    add_rect(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.5),
             fill=DARK_GRAY, line=None)
    add_textbox(slide, Inches(0.5), Inches(2.0), Inches(6.0), Inches(0.5),
                "■  연구의 한계 (Limitations)",
                font_name=FONT_KR, font_size=14, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    lims = [
        ("①", "지리·품종 제약",
         "미국 펜실베이니아 데이터 한정\n→ 한국 사과 품종 (후지·홍로 등)\n   별도 검증 필요"),
        ("②", "일부 클래스 미세 회귀",
         "Green Tip  −1.64 pp\nBloom       −1.70 pp\n인접 발달 단계 시각적 유사성"),
        ("③", "계산 비용",
         "전체 앙상블 + TTA = 9 스트림\n→ 실시간 비행 분석 어려움\n→ 오프라인 후처리에 적합"),
    ]

    for i, (num, title, body) in enumerate(lims):
        y = Inches(2.6) + i * Inches(1.4)
        add_textbox(slide, Inches(0.7), y, Inches(0.4), Inches(0.3),
                    num, font_name=FONT_EN, font_size=16, bold=True,
                    color=BLACK)
        add_textbox(slide, Inches(1.1), y, Inches(5.2), Inches(0.3),
                    title, font_name=FONT_KR, font_size=13, bold=True,
                    color=BLACK)
        add_textbox(slide, Inches(1.1), y + Inches(0.35), Inches(5.2), Inches(1.0),
                    body, font_name=FONT_KR, font_size=11,
                    color=DARK_GRAY)

    # Right: Future research
    add_rect(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(4.7),
             fill=WHITE, line=BLACK, line_w=1.0)
    add_rect(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(0.5),
             fill=BLACK, line=None)
    add_textbox(slide, Inches(6.85), Inches(2.0), Inches(6.0), Inches(0.5),
                "■  향후 연구 방향 (Future Work)",
                font_name=FONT_KR, font_size=14, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    futs = [
        ("①", "클래스 조건부 SAHI",
         "작은 객체 클래스에만 선택적 슬라이싱 적용"),
        ("②", "한국 사과 품종 외부 검증",
         "후지·홍로·아오리 데이터셋 구축 + 전이 학습"),
        ("③", "다중 모달 센서 통합",
         "RGB + 열화상 + 초분광 영상 결합"),
        ("④", "에지 디바이스 배포",
         "Jetson·Raspberry Pi 용 프루닝·양자화·증류"),
        ("⑤", "시계열 발달 단계 추적",
         "주 3 회 비행 시계열 결합  ·  방제 시점 예측"),
    ]
    for i, (num, title, body) in enumerate(futs):
        y = Inches(2.65) + i * Inches(0.82)
        add_textbox(slide, Inches(7.05), y, Inches(0.4), Inches(0.3),
                    num, font_name=FONT_EN, font_size=14, bold=True,
                    color=BLACK)
        add_textbox(slide, Inches(7.45), y, Inches(5.3), Inches(0.3),
                    title, font_name=FONT_KR, font_size=12.5, bold=True,
                    color=BLACK)
        add_textbox(slide, Inches(7.45), y + Inches(0.35),
                    Inches(5.3), Inches(0.45),
                    body, font_name=FONT_KR, font_size=10.5,
                    color=DARK_GRAY)

    # Bottom
    add_rect(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.3),
             fill=OFFWHITE, line=LIGHT_GRAY, line_w=0.5)
    add_textbox(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.3),
                "정직한 한계 인식과 명확한 후속 연구 방향은  본 학위논문의 학술적 기여의 일부",
                font_name=FONT_KR, font_size=11, italic=True, color=DARK_GRAY,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(slide)


# ====================================================================
# SLIDE 20 — THANK YOU + Q&A
# ====================================================================
def slide_20_thanks():
    slide = prs.slides.add_slide(BLANK)

    # Top black bar
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.35),
             fill=BLACK, line=None)
    # Bottom black bar
    add_rect(slide, Inches(0), Inches(7.15), SLIDE_W, Inches(0.35),
             fill=BLACK, line=None)

    # Center "Thank You"
    add_textbox(slide, Inches(0.5), Inches(1.4), Inches(12.3), Inches(1.2),
                "감 사 합 니 다",
                font_name=FONT_KR, font_size=56, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER)

    add_textbox(slide, Inches(0.5), Inches(2.6), Inches(12.3), Inches(0.5),
                "Thank you for your attention",
                font_name=FONT_EN, font_size=20, italic=True, color=MID_GRAY,
                align=PP_ALIGN.CENTER)

    # Decorative line
    add_line(slide, Inches(4.5), Inches(3.4), Inches(4.3), 0,
             color=BLACK, weight=1.5)

    # Summary box
    add_rect(slide, Inches(2.5), Inches(3.7), Inches(8.3), Inches(2.4),
             fill=OFFWHITE, line=BLACK, line_w=1.0)

    add_textbox(slide, Inches(2.5), Inches(3.85), Inches(8.3), Inches(0.4),
                "본 연구의 핵심 결과",
                font_name=FONT_KR, font_size=14, italic=True, color=MID_GRAY,
                align=PP_ALIGN.CENTER)

    summary = [
        ("최종 mAP@0.5",       "0.7229"),
        ("향상 폭",             "+ 5.03 pp"),
        ("다중 시드 σ",         "0.0077"),
        ("Dormant 향상",        "+ 13.74 pp"),
        ("Silver Tip 향상",     "+ 10.37 pp"),
        ("하드웨어",            "6 GB GPU 단일"),
    ]
    for i, (k, v) in enumerate(summary):
        row = i // 2
        col = i % 2
        x = Inches(2.7) + col * Inches(4.05)
        y = Inches(4.35) + row * Inches(0.55)
        add_textbox(slide, x, y, Inches(2.0), Inches(0.5),
                    k, font_name=FONT_KR, font_size=12, color=DARK_GRAY,
                    anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
        add_textbox(slide, x + Inches(2.1), y, Inches(1.8), Inches(0.5),
                    v, font_name=FONT_EN, font_size=14, bold=True, color=BLACK,
                    anchor=MSO_ANCHOR.MIDDLE)

    # Q & A line
    add_textbox(slide, Inches(0.5), Inches(6.3), Inches(12.3), Inches(0.5),
                "질문 환영합니다  ·  Questions Welcome",
                font_name=FONT_KR, font_size=18, bold=True, color=BLACK,
                align=PP_ALIGN.CENTER)

    # Author info
    add_textbox(slide, Inches(0.5), Inches(6.85), Inches(12.3), Inches(0.25),
                "셔디 (Shodiyorbek)  ·  호남대학교 대학원 컴퓨터공학과  ·  지도교수 이상현",
                font_name=FONT_KR, font_size=11, color=MID_GRAY,
                align=PP_ALIGN.CENTER)


# ====================================================================
# BUILD ALL SLIDES
# ====================================================================
print("Building Master's Thesis Defense Presentation...")
print("=" * 60)

builders = [
    ("01 Title",                  slide_01_title),
    ("02 Outline",                slide_02_outline),
    ("03 Background",             slide_03_background),
    ("04 Problem Statement",      slide_04_problem),
    ("05 Research Goals",         slide_05_goals),
    ("06 Related Work",           slide_06_related),
    ("07 Dataset Overview",       slide_07_dataset),
    ("08 Class Distribution",     slide_08_class_dist),
    ("09 Proposed Architecture",  slide_09_architecture),
    ("10 Training Stack",         slide_10_training),
    ("11 Inference Pipeline",     slide_11_inference),
    ("12 Experimental Setup",     slide_12_setup),
    ("13 Single Model Results",   slide_13_results),
    ("14 Ablation Study",         slide_14_ablation),
    ("15 Key Result",             slide_15_key_result),
    ("16 Multi-Seed Stability",   slide_16_stability),
    ("17 Ensemble + SAHI",        slide_17_ensemble_sahi),
    ("18 Contributions Summary",  slide_18_contributions),
    ("19 Future Work",            slide_19_future),
    ("20 Thank You",              slide_20_thanks),
]

for i, (name, func) in enumerate(builders, 1):
    print(f"  [{i:02d}/20]  {name}")
    func()

# ====================================================================
# SAVE
# ====================================================================
import os
output_path = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")), "docs", "thesis", "석사학위논문_발표_셔디.pptx")
prs.save(output_path)

size_mb = os.path.getsize(output_path) / 1024 / 1024
print("=" * 60)
print(f"[OK]  Saved: {output_path}")
print(f"[OK]  Size: {size_mb:.2f} MB  ·  {len(prs.slides)} slides")
print("=" * 60)
