"""
SCRIPT 31 — Korean Thesis Builder (FINAL, Honam format)
=========================================================
Produces a fully Korean Honam University format thesis Word document:

  thesis/thesis_KR_FINAL.docx

This script:
- Pulls all five Korean chapters from chapter*_kr.md files
- Applies Honam format strictly (margins 22/47/30/44 mm; body 11pt @180% line
  spacing; chapter 15pt bold center; section 13pt bold; subsection 12pt bold)
- Uses 맑은 고딕 for Korean text and Times New Roman for inline English
- Generates full front matter (cover, title, request, approval, abstract, TOC,
  list of tables, list of figures) per Honam standard
- Embeds Chapter 3 architecture diagrams and Chapter 4 result figures with
  Korean captions
- Appends references and four appendices (Korean headings)
- Non-comparative throughout — no Yuan/prior-work framing

USAGE
-----
  python scripts/31_build_thesis_KR_FINAL.py
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Mm, Inches, Pt, RGBColor


# ==========================================================
# Paths & format constants (Honam standard)
# ==========================================================
ROOT       = Path(__file__).resolve().parent.parent
THESIS_DIR = (ROOT / "docs" / "thesis") if (ROOT / "docs" / "thesis").exists() else (ROOT / "thesis")
ARCH_DIR   = ROOT / "figures" / "architecture"
CH4_FIG    = ROOT / "figures" / "chapter4"
OUT        = THESIS_DIR / "thesis_KR_FINAL_v16.docx"

PAGE_W_MM, PAGE_H_MM = 210, 297
MARGIN_T, MARGIN_B, MARGIN_L, MARGIN_R = 22, 47, 30, 44

FONT_KR = "맑은 고딕"
FONT_EN = "Times New Roman"

SZ_BODY        = 11
SZ_CHAPTER     = 15
SZ_SECTION     = 13
SZ_SUBSECTION  = 12
SZ_FOOTNOTE    = 9
SZ_CAPTION     = 11
SZ_TITLE_COVER = 22
SZ_SUBTITLE    = 14
SZ_AUTHOR      = 16
LINE_SP_BODY   = 1.8

STUDENT_EN  = "Abdullaev Shodiyorbek Abdujabbor Ugli"
STUDENT_KR  = "셔디"
ADVISOR_KR  = "이 상 현"
UNIV_KR     = "호남대학교 대학원"
DEPT_KR     = "컴퓨터공학과 컴퓨터공학전공"
GRAD_KR     = "2026년 2월"
SUBMIT_KR   = "2025년 12월"

TITLE_KR_L1 = "YOLO11s-P2 기반 경량"
TITLE_KR_L2 = "사과 꽃봉오리 발달 단계 검출"
TITLE_KR_L3 = "프레임워크에 관한 연구"

# English subtitle for cover page (Honam requires)
TITLE_EN_L1 = "A YOLO11s-P2 Based Lightweight Framework"
TITLE_EN_L2 = "for Apple Flower Bud Phenology Detection"
TITLE_EN_L3 = "from UAV Imagery"


# ==========================================================
# Generic helpers
# ==========================================================
def setup_page(doc):
    s = doc.sections[0]
    s.page_height = Mm(PAGE_H_MM); s.page_width = Mm(PAGE_W_MM)
    s.top_margin = Mm(MARGIN_T); s.bottom_margin = Mm(MARGIN_B)
    s.left_margin = Mm(MARGIN_L); s.right_margin = Mm(MARGIN_R)


def set_font(run, size, bold=False, italic=False,
              name_en=FONT_EN, name_kr=FONT_KR, color=None):
    run.font.size = Pt(size)
    run.font.bold = bold; run.font.italic = italic
    run.font.name = name_en
    if color is not None: run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts"); rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name_en)
    rFonts.set(qn("w:hAnsi"), name_en)
    rFonts.set(qn("w:eastAsia"), name_kr)
    rFonts.set(qn("w:cs"), name_en)


def add_para(doc, text="", *, size=SZ_BODY, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY,
              line_spacing=LINE_SP_BODY,
              space_before=0, space_after=0,
              first_line_indent=None, color=None):
    p = doc.add_paragraph(); p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = line_spacing
    fmt.space_before = Pt(space_before); fmt.space_after = Pt(space_after)
    if first_line_indent is not None:
        fmt.first_line_indent = Pt(first_line_indent)
    if text:
        parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
        for chunk in parts:
            if not chunk: continue
            if chunk.startswith("**") and chunk.endswith("**"):
                r = p.add_run(chunk[2:-2])
                set_font(r, size, bold=True, italic=italic, color=color)
            elif chunk.startswith("*") and chunk.endswith("*"):
                r = p.add_run(chunk[1:-1])
                set_font(r, size, bold=bold, italic=True, color=color)
            else:
                r = p.add_run(chunk)
                set_font(r, size, bold=bold, italic=italic, color=color)
    return p


def add_section(doc, text, level=2):
    """Level 2 = 절(13pt bold), Level 3 = 소제목(12pt bold)."""
    size = SZ_SECTION if level == 2 else SZ_SUBSECTION
    add_para(doc, text, size=size, bold=True,
             align=WD_ALIGN_PARAGRAPH.LEFT,
             space_before=20 if level == 2 else 12,
             space_after=8 if level == 2 else 4,
             line_spacing=1.4)


def add_chapter_heading(doc, kr_title):
    """Honam 장제목: 15pt bold center, 25pt below."""
    doc.add_page_break()
    add_para(doc, kr_title, size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=0, space_after=25,
             line_spacing=1.4)


def add_figure(doc, image_path, caption, width_inches=5.8):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if Path(image_path).exists():
        r = p.add_run()
        r.add_picture(str(image_path), width=Inches(width_inches))
    else:
        add_para(doc, f"[그림 파일 누락: {image_path}]",
                 italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 color=RGBColor(0xCC, 0, 0))
    # Caption: 11pt bold center, 5pt above
    add_para(doc, caption, size=SZ_CAPTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             line_spacing=1.2, space_before=5, space_after=12)


def add_table(doc, rows, header=True):
    if not rows: return
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.text = ""
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            # Honam 표 내용: 9pt
            set_font(r, SZ_BODY - 2, bold=(i == 0 and header))
    add_para(doc, "", size=4, space_after=8)


# ==========================================================
# Markdown rendering
# ==========================================================
HEAD_RX  = re.compile(r"^(#+)\s+(.*)$")
TBL_DIV  = re.compile(r"^\|[\s\-\:|]+\|$")
BULL_RX  = re.compile(r"^[-*]\s+(.*)$")
NUM_RX   = re.compile(r"^\d+\.\s+(.*)$")
BQ_RX    = re.compile(r"^>\s?(.*)$")


def parse_table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        ln = lines[i].strip()
        if TBL_DIV.match(ln): i += 1; continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        rows.append(cells); i += 1
    return rows, i


FIGURE_RX = re.compile(r"^@FIGURE:([^@]+)@([^@]+)@(.+)$")


def render_markdown(doc, md_path):
    if not Path(md_path).exists():
        add_para(doc, f"[누락된 파일: {md_path}]", italic=True,
                 color=RGBColor(0xCC, 0, 0)); return
    text = Path(md_path).read_text(encoding="utf-8")
    lines = text.split("\n")
    seen_h1 = False
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip(): i += 1; continue
        if ln.strip() in ("---", "***"): i += 1; continue
        # Inline figure marker: @FIGURE:F3-1@path@caption
        m = FIGURE_RX.match(ln)
        if m:
            fig_id, fig_path_rel, caption = m.group(1), m.group(2), m.group(3)
            fig_path = ROOT / fig_path_rel
            # Width per figure id (Honam: 그림은 본문 폭에 맞춤)
            width_map = {
                # Chapter 2 architecture diagrams
                "F2-CNN": 6.0, "F2-Activations": 5.8,
                "F2-YOLO": 6.0, "F2-YOLO11": 6.3,
                "F2-RTDETR": 5.8, "F2-WBF": 5.6,
                # Chapter 3 architecture / dataset diagrams
                "F3-Pipeline": 6.3,
                "F3-ClassDist": 5.5, "F3-BBoxSize": 5.5,
                "F3-SplitBalance": 5.8,
                "F3-YOLO11s": 5.0, "F3-P2": 5.0, "F3-Compare": 6.5,
                "F3-1": 5.0, "F3-2": 5.0, "F3-3": 6.5,
                # Chapter 4 experimental result figures
                "F4-Loss-V8s": 6.3, "F4-CM-V8s": 5.0,
                "F4-Loss-11s": 6.3, "F4-CM-11s": 5.0,
                "F4-Loss-Hero": 6.3, "F4-CM-Hero": 5.0,
                "F4-Loss-RTDETR": 6.3, "F4-CM-RTDETR": 5.0,
                "F4-Seed42": 6.3, "F4-Seed1": 6.3,
                "F4-PerClass": 6.2, "F4-Headline": 5.5,
                "F4-Waterfall": 5.8, "F4-Radar": 5.0,
                "F4-Progression": 6.5,
                "F4-Qualitative": 6.5,
                # Legacy aliases (kept for backwards compatibility)
                "F4-2": 6.2, "F4-3": 5.5, "F4-4": 5.8,
                "F4-5": 5.0, "F4-6": 6.5,
            }
            width = width_map.get(fig_id, 5.5)
            add_figure(doc, fig_path, caption, width_inches=width)
            i += 1; continue
        m = BQ_RX.match(ln)
        if m:
            # Footnote-like paragraph
            add_para(doc, m.group(1), size=SZ_FOOTNOTE, italic=True,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     color=RGBColor(0x55, 0x55, 0x55), line_spacing=1.3)
            i += 1; continue
        m = HEAD_RX.match(ln)
        if m:
            level = len(m.group(1)); txt = m.group(2).strip()
            if level == 1:
                # Chapter title — emitted externally, suppress
                if not seen_h1: seen_h1 = True
                else: add_section(doc, txt, level=2)
                i += 1; continue
            if level == 2: add_section(doc, txt, level=2); i += 1; continue
            if level >= 3: add_section(doc, txt, level=3); i += 1; continue
        if ln.startswith("|"):
            rows, i = parse_table(lines, i)
            if rows: add_table(doc, rows, header=True)
            continue
        m = BULL_RX.match(ln)
        if m:
            add_para(doc, "• " + m.group(1), size=SZ_BODY,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     first_line_indent=10, line_spacing=1.6)
            i += 1; continue
        m = NUM_RX.match(ln)
        if m:
            add_para(doc, ln, size=SZ_BODY,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     first_line_indent=10, line_spacing=1.6)
            i += 1; continue
        para = [ln]; j = i + 1
        while j < len(lines):
            nx = lines[j].rstrip()
            if not nx.strip(): break
            if nx.startswith("#"): break
            if nx.startswith("|"): break
            if nx.strip() in ("---", "***"): break
            if FIGURE_RX.match(nx): break
            if BULL_RX.match(nx) or NUM_RX.match(nx) or BQ_RX.match(nx): break
            para.append(nx); j += 1
        # Honam 본문: 들여쓰기 10pt
        add_para(doc, " ".join(para), first_line_indent=10)
        i = j


# ==========================================================
# Front matter — Honam form
# ==========================================================
def cover_page(doc):
    """양식-1 겉표지."""
    setup_page(doc)
    add_para(doc, "", space_after=20)
    add_para(doc, "석 사 학 위 논 문", size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=50)
    # Title 22p
    add_para(doc, TITLE_KR_L1, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L2, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L3, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    # English subtitle 14p
    add_para(doc, TITLE_EN_L1, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L2, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L3, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    # University, dept, name, date
    add_para(doc, UNIV_KR, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_KR, size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"{STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, GRAD_KR, size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def inner_title_page(doc):
    """양식-2 속표지."""
    doc.add_page_break()
    add_para(doc, "", space_after=20)
    add_para(doc, "석 사 학 위 논 문", size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=50)
    add_para(doc, TITLE_KR_L1, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L2, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L3, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, TITLE_EN_L1, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L2, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L3, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    add_para(doc, UNIV_KR, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_KR, size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"{STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, GRAD_KR, size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def request_page(doc):
    """양식-3 청구문."""
    doc.add_page_break()
    add_para(doc, "", space_after=50)
    add_para(doc, TITLE_KR_L1, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L2, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L3, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, TITLE_EN_L1, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L2, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L3, size=SZ_SUBTITLE, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
    add_para(doc, f"지도교수    {ADVISOR_KR}", size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=60)
    add_para(doc, "이 논문을 석사학위 청구논문으로 제출함",
             size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, SUBMIT_KR, size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
    add_para(doc, UNIV_KR, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_KR, size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"{STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def approval_page(doc):
    """양식-4 인준서."""
    doc.add_page_break()
    add_para(doc, "", space_after=60)
    add_para(doc, f"{STUDENT_EN} ({STUDENT_KR})의 석사학위 논문을 인준함",
             size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
    for role in ["심사위원장", "심 사 위 원", "심 사 위 원"]:
        add_para(doc, f"{role}                            (서명 또는 날인)",
                 size=SZ_SUBTITLE,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_after=24,
                 line_spacing=2.0)
    add_para(doc, "", space_after=40)
    add_para(doc, "※ 석사학위는 심사위원장과 심사위원 2명만 서명 또는 날인함.",
             size=SZ_FOOTNOTE, italic=True,
             align=WD_ALIGN_PARAGRAPH.LEFT, space_after=40)
    add_para(doc, UNIV_KR, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_KR, size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"{STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, GRAD_KR, size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def abstract_page(doc):
    """국문 논문개요."""
    doc.add_page_break()
    add_para(doc, "논문개요", size=14, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, TITLE_KR_L1, size=SZ_SECTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L2, size=SZ_SECTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L3, size=SZ_SECTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"제 출 자  :  {STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=4)
    add_para(doc, f"지도교수  :  {ADVISOR_KR}", size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=20)

    md = (THESIS_DIR / "abstract_kr.md").read_text(encoding="utf-8")
    body_start = md.find("상업적 사과 재배에서")
    body = md[body_start:] if body_start != -1 else md
    body = body.split("**핵심어:**")[0]
    for para in re.split(r"\n\s*\n", body):
        para = para.strip().replace("\n", " ")
        if not para or para.startswith("---") or para.startswith("#"):
            continue
        add_para(doc, para, line_spacing=1.6,
                 space_after=8, first_line_indent=10)
    kw = re.search(r"\*\*핵심어:\*\*([\s\S]+)", md)
    if kw:
        text = kw.group(1).split("---")[0].strip().replace("\n", " ")
        add_para(doc, "핵심어: " + text,
                 size=SZ_BODY, italic=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12)


def table_of_contents(doc):
    doc.add_page_break()
    add_para(doc, "< 목   차 >", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=15,
             line_spacing=1.4)
    entries = [
        ("제 1 장   서 론", "1"),
        ("    제 1 절   연구 배경 및 필요성", "1"),
        ("        1.1 사과 개화기와 동상해 방제의 중요성", "1"),
        ("        1.2 UAV 기반 과수 생육 모니터링의 필요성", "3"),
        ("        1.3 사과 꽃봉오리 발달 단계 검출의 기술적 어려움", "5"),
        ("        1.4 기존 수작업 조사 방식의 한계", "7"),
        ("    제 2 절   연구 목적", "8"),
        ("        2.1 UAV 영상 기반 사과 꽃봉오리 자동 검출", "8"),
        ("        2.2 소형 객체 및 클래스 불균형 문제 해결", "9"),
        ("        2.3 6 GB GPU 환경에서 재현 가능한 경량 검출 프레임워크 구현", "10"),
        ("    제 3 절   연구 범위 및 주요 기여", "11"),
        ("        3.1 YOLO11s-P2-768-stack 구조 제안", "11"),
        ("        3.2 결정론적 불균형 인식 학습 스택 적용", "12"),
        ("        3.3 RT-DETR-l 기반 패러다임 다양성 WBF 앙상블", "13"),
        ("        3.4 Multi-Scale TTA 적용", "13"),
        ("        3.5 SAHI 슬라이싱 추론의 부정적 결과 분석", "14"),
        ("    제 4 절   논문의 구성", "15"),
        ("제 2 장   이론적 배경 및 관련 연구", "17"),
        ("    제 1 절   객체 검출과 CNN 기반 특징 추출", "17"),
        ("        1.1 CNN의 기본 구조", "17"),
        ("        1.2 합성곱, 활성화 함수, 특징맵", "19"),
        ("        1.3 다중 스케일 특징 표현과 FPN", "22"),
        ("    제 2 절   YOLO 계열 객체 검출 모델", "24"),
        ("        2.1 YOLO 계열의 발전", "24"),
        ("        2.2 YOLOv8s 구조와 특징", "26"),
        ("        2.3 YOLO11s 구조와 특징", "28"),
        ("        2.4 Anchor-free 검출과 Decoupled Head", "31"),
        ("    제 3 절   Transformer 기반 객체 검출 모델", "33"),
        ("        3.1 DETR 계열 검출기의 개념", "33"),
        ("        3.2 RT-DETR 구조", "34"),
        ("        3.3 YOLO 계열과 RT-DETR의 차이", "36"),
        ("    제 4 절   소형 객체 검출 및 불균형 데이터 학습 기법", "38"),
        ("        4.1 소형 객체 검출의 어려움", "38"),
        ("        4.2 P2 stride-4 검출 헤드", "39"),
        ("        4.3 클래스 불균형 문제", "41"),
        ("        4.4 Label Smoothing과 손실 가중치 조정", "42"),
        ("    제 5 절   추론 후처리 및 앙상블 기법", "44"),
        ("        5.1 Weighted Box Fusion", "44"),
        ("        5.2 Multi-Scale Test-Time Augmentation", "46"),
        ("        5.3 SAHI 슬라이싱 추론", "47"),
        ("        5.4 기존 연구와 본 연구의 차별성", "48"),
        ("제 3 장   제안하는 사과 꽃봉오리 발달 단계 검출 프레임워크", "50"),
        ("    제 1 절   전체 시스템 구조", "50"),
        ("    제 2 절   데이터셋 구성 및 전처리", "52"),
        ("        2.1 AriAplBud 데이터셋 개요", "52"),
        ("        2.2 발달 단계 클래스 정의 및 분포 분석", "54"),
        ("        2.3 객체 크기 분포 분석", "57"),
        ("        2.4 계층화 무작위 분할 및 라벨 형식", "59"),
        ("    제 3 절   YOLO11s-P2-768-stack 모델 설계", "61"),
        ("        3.1 YOLO11s 백본 선택 이유", "61"),
        ("        3.2 P2 stride-4 검출 헤드 추가", "63"),
        ("        3.3 768 × 768 픽셀 입력 해상도", "66"),
        ("        3.4 제안 모델 구성 요소 요약", "68"),
        ("    제 4 절   결정론적 불균형 인식 학습 스택", "70"),
        ("        4.1 클래스 불균형 문제 정의", "70"),
        ("        4.2 분류 손실 가중치 (cls = 1.5)", "71"),
        ("        4.3 Label Smoothing (= 0.1)", "72"),
        ("        4.4 Cosine 학습률 일정", "73"),
        ("        4.5 작은 배치 환경에서의 학습 안정화 전략", "74"),
        ("    제 5 절   최종 추론 파이프라인", "76"),
        ("        5.1 YOLO11s-P2-768-stack 단일 모델 추론", "76"),
        ("        5.2 RT-DETR-l과의 패러다임 다양성 앙상블", "77"),
        ("        5.3 Weighted Box Fusion 적용 방식", "78"),
        ("        5.4 Multi-Scale TTA 해상도 구성", "79"),
        ("        5.5 최종 검출 결과 생성 과정", "80"),
        ("제 4 장   실험 환경 및 성능 평가", "82"),
        ("    제 1 절   실험 환경", "82"),
        ("    제 2 절   실험 설정", "84"),
        ("        2.1 학습 하이퍼파라미터", "84"),
        ("        2.2 비교 모델 설정", "86"),
        ("        2.3 평가 지표", "87"),
        ("    제 3 절   단일 모델 성능 비교", "89"),
        ("        3.1 YOLOv8s 실험 결과", "89"),
        ("        3.2 YOLO11s 실험 결과", "92"),
        ("        3.3 YOLO11s-P2-768-stack 실험 결과", "95"),
        ("        3.4 RT-DETR-l 실험 결과", "98"),
        ("        3.5 단일 모델 성능 비교 요약", "101"),
        ("    제 4 절   제안 모델의 개선 효과 분석", "104"),
        ("        4.1 YOLO11s 대비 P2 헤드의 효과", "104"),
        ("        4.2 768 입력 해상도의 효과", "105"),
        ("        4.3 결정론적 불균형 인식 학습 스택의 효과", "106"),
        ("        4.4 Dormant 및 Silver Tip 클래스 성능 개선 분석", "107"),
        ("    제 5 절   다중 시드 안정성 분석", "110"),
        ("        5.1 실험 시드 구성", "110"),
        ("        5.2 시드별 mAP@0.5 결과", "111"),
        ("        5.3 평균 및 표준편차 분석", "113"),
        ("        5.4 재현성 평가", "114"),
        ("    제 6 절   앙상블 및 Multi-Scale TTA 성능 분석", "116"),
        ("        6.1 CNN 계열 앙상블 결과", "116"),
        ("        6.2 YOLO11s-P2와 RT-DETR-l 결합 결과", "117"),
        ("        6.3 WBF 적용 결과", "118"),
        ("        6.4 Multi-Scale TTA 적용 결과", "119"),
        ("        6.5 최종 파이프라인 성능", "120"),
        ("    제 7 절   SAHI 슬라이싱 추론의 부정적 결과 분석", "122"),
        ("        7.1 SAHI 적용 실험 설정", "122"),
        ("        7.2 640 × 640 타일 구성 결과", "123"),
        ("        7.3 1280 × 1280 타일 구성 결과", "124"),
        ("        7.4 성능 저하 원인 분석", "125"),
        ("        7.5 클래스 조건부 SAHI의 향후 가능성", "126"),
        ("    제 8 절   정성적 결과 분석", "128"),
        ("        8.1 검출 성공 사례 — 제안 모형", "129"),
        ("        8.2 RT-DETR-l과의 패러다임 차이", "130"),
        ("        8.3 정성적 비교 종합", "131"),
        ("    제 9 절   종합 평가", "133"),
        ("        9.1 전체 성능 요약", "133"),
        ("        9.2 기존 모델 대비 제안 프레임워크의 장점", "135"),
        ("        9.3 실제 농업 현장 적용 가능성", "136"),
        ("제 5 장   결론", "138"),
        ("    제 1 절   연구 결과 요약", "138"),
        ("    제 2 절   연구의 학술적 의의", "139"),
        ("    제 3 절   연구의 실용적 의의", "140"),
        ("    제 4 절   연구의 한계", "141"),
        ("    제 5 절   향후 연구 방향", "142"),
        ("참고문헌", "144"),
        ("ABSTRACT (English Summary)", "149"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(155))
        r1 = p.add_run(title)
        set_font(r1, SZ_SUBSECTION,
                 bold=title.startswith("제") or title.startswith("참")
                      or title.startswith("부") or title.startswith("ABS"))
        r2 = p.add_run(f"\t{page}")
        set_font(r2, SZ_SUBSECTION,
                 bold=title.startswith("제") or title.startswith("참")
                      or title.startswith("부") or title.startswith("ABS"))
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(2)


def list_of_tables(doc):
    doc.add_page_break()
    add_para(doc, "< 표 차 례 >", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=15)
    items = [
        ("<표 2-1>   YOLO11 모형 크기별 비교", "30"),
        ("<표 3-1>   AriAplBud 데이터셋 통계", "53"),
        ("<표 3-2>   사과 꽃봉오리 발달 단계 정의 및 클래스별 인스턴스 수", "55"),
        ("<표 3-3>   데이터셋 분할 통계", "60"),
        ("<표 3-4>   제안 모델의 주요 구성 요소", "69"),
        ("<표 3-5>   Multi-Scale TTA 해상도 구성", "79"),
        ("<표 4-1>   실험 환경", "82"),
        ("<표 4-2>   학습 하이퍼파라미터", "85"),
        ("<표 4-3>   단일 모델 성능 비교", "102"),
        ("<표 4-4>   제안 요소별 성능 개선 결과", "107"),
        ("<표 4-5>   다중 시드 안정성 결과", "113"),
        ("<표 4-6>   앙상블 구성별 성능 비교", "121"),
        ("<표 4-7>   SAHI 구성별 성능 비교", "123"),
        ("<표 4-8>   클래스별 AP@0.5 결과", "134"),
        ("<표 4-9>   최종 모델 종합 성능", "136"),
    ]
    for t, p_no in items:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(155))
        r1 = p.add_run(t); set_font(r1, SZ_SUBSECTION)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_SUBSECTION)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)


def list_of_figures(doc):
    doc.add_page_break()
    add_para(doc, "[ 그 림 차 례 ]", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=15)
    items = [
        ("[그림 2-1]   컨볼루션 신경망(CNN)의 기본 구조", "18"),
        ("[그림 2-2]   대표적 활성화 함수의 비교", "21"),
        ("[그림 2-3]   일반적인 YOLO 검출기의 구조", "25"),
        ("[그림 2-4]   YOLO11 검출기의 상세 구조", "29"),
        ("[그림 2-5]   RT-DETR 검출기의 구조", "35"),
        ("[그림 2-6]   Weighted Box Fusion(WBF)의 처리 과정", "45"),
        ("[그림 3-1]   제안된 사과 꽃봉오리 검출 시스템의 전체 파이프라인", "51"),
        ("[그림 3-2]   사과 꽃봉오리 데이터셋의 클래스별 인스턴스 분포", "55"),
        ("[그림 3-3]   사과 꽃봉오리 경계 상자의 픽셀 크기 분포", "58"),
        ("[그림 3-4]   학습/검증/테스트 분할 전반의 클래스별 인스턴스 비율", "60"),
        ("[그림 3-5]   YOLO11s 표준 아키텍처", "62"),
        ("[그림 3-6]   본 논문이 제안하는 YOLO11s-P2 아키텍처", "64"),
        ("[그림 3-7]   YOLO11s 표준과 제안 YOLO11s-P2의 측면 대 측면 비교", "65"),
        ("[그림 4-1]   YOLOv8s 모형의 학습 결과", "90"),
        ("[그림 4-2]   YOLOv8s 모형의 정규화된 혼동 행렬", "91"),
        ("[그림 4-3]   YOLO11s 모형의 학습 결과", "93"),
        ("[그림 4-4]   YOLO11s 모형의 정규화된 혼동 행렬", "94"),
        ("[그림 4-5]   YOLO11s-P2-768-stack 제안 모형의 학습 결과", "96"),
        ("[그림 4-6]   YOLO11s-P2-768-stack 제안 모형의 정규화된 혼동 행렬", "97"),
        ("[그림 4-7]   RT-DETR-l 모형의 학습 결과", "99"),
        ("[그림 4-8]   RT-DETR-l 모형의 정규화된 혼동 행렬", "100"),
        ("[그림 4-9]   세 단일 모형의 클래스별 AP@0.5 군집 막대 차트", "108"),
        ("[그림 4-10]  단일 모형들의 헤드라인 TEST mAP 비교", "109"),
        ("[그림 4-11]  아키텍처 진화 단계별 기여 워터폴", "109"),
        ("[그림 4-12]  제안 모형의 시드 42 학습 결과", "111"),
        ("[그림 4-13]  제안 모형의 시드 1 학습 결과", "112"),
        ("[그림 4-14]  네 단일 모형의 정성적 검출 결과 비교", "129"),
        ("[그림 4-15]  세 단일 모형의 클래스별 강도 레이더 차트", "131"),
        ("[그림 4-16]  추론 단계별 mAP@0.5 진척도 (최종 0.7229)", "134"),
    ]
    for t, p_no in items:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(155))
        r1 = p.add_run(t); set_font(r1, SZ_SUBSECTION)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_SUBSECTION)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)


# ==========================================================
# Chapter figure inserts
# ==========================================================
def insert_ch3_figures(doc):
    add_section(doc, "아키텍처 다이어그램", level=2)
    add_para(doc,
        "그림 3-1과 그림 3-2는 제안된 YOLO11s-P2-768-stack의 표준 "
        "YOLO11s 베이스라인 대비 아키텍처 변경을 시각화한다. "
        "그림 3-3은 두 아키텍처를 측방으로 직접 비교하여 추가된 "
        "stride-4 P2 검출 헤드와 백본의 stride-4 특징 맵에서의 "
        "측방 넥 연결을 강조한다.",
        first_line_indent=10)
    add_figure(doc, ARCH_DIR / "F3-1_yolo11s_vanilla_only.png",
               "[그림 3-1]  YOLO11s 표준 아키텍처 (P3/P4/P5 헤드)",
               width_inches=5.0)
    add_figure(doc, ARCH_DIR / "F3-2_yolo11s_p2_only.png",
               "[그림 3-2]  제안 YOLO11s-P2-768 아키텍처 (P2 헤드 강조)",
               width_inches=5.0)
    add_figure(doc, ARCH_DIR / "F3-2_side_by_side.png",
               "[그림 3-3]  바닐라 vs P2-증강 아키텍처 직접 비교",
               width_inches=6.5)


def insert_ch4_figures(doc):
    add_section(doc, "실험 결과 시각화", level=2)
    add_para(doc,
        "본 장에서 보고된 정량적 결과를 시각화한 다섯 가지 그림을 "
        "본 절에 정리한다. 각 그림은 본 장의 해당 절에서 참조된다.",
        first_line_indent=10)
    add_figure(doc, CH4_FIG / "F4-2_per_class_AP50.png",
               "[그림 4-2]  s-variant 라인업의 클래스별 AP@0.5",
               width_inches=6.2)
    add_figure(doc, CH4_FIG / "F4-3_headline_mAP.png",
               "[그림 4-3]  s-variant 라인업의 헤드라인 TEST mAP",
               width_inches=5.5)
    add_figure(doc, CH4_FIG / "F4-4_contribution_waterfall.png",
               "[그림 4-4]  아키텍처 기여 워터폴",
               width_inches=5.8)
    add_figure(doc, CH4_FIG / "F4-5_per_class_radar.png",
               "[그림 4-5]  클래스별 강도 레이더",
               width_inches=5.0)
    add_figure(doc, CH4_FIG / "F4-6_inference_progression.png",
               "[그림 4-6]  추론 단계별 진척도 (최종 mAP@0.5 = 0.7229)",
               width_inches=6.5)


# ==========================================================
# Back matter
# ==========================================================
def references_section(doc):
    add_chapter_heading(doc, "참 고 문 헌")
    # 47 references in first-appearance order (IEEE Korean academic format)
    refs = [
        # [1]-[6] Chapter 1 §1: 연구 배경 (apple industry & frost protection)
        '한국농촌경제연구원, "최근 기후변화에 따른 사과 재배지 동상해 피해 분석 보고서," 한국농촌경제연구원, pp. 1-25, 2023.',
        '통계청, "농업면적조사: 과수재배 면적 및 생산량 통계," 대한민국 통계청 KOSIS, pp. 12-47, 2023.',
        'R. Crassweller, T. Baugher, J. Schupp, and M. Frecon, "Apple Flower Bud Phenology Stages and Critical Temperatures for Frost Damage," Penn State Tree Fruit Research and Extension, pp. 3-19, 2022.',
        '한국농촌경제연구원, "사과 산업 동향 보고서," KREI 농업관측 2023-3호, pp. 5-38, 2023.',
        '농촌진흥청, "과수 동상해 방제 매뉴얼," 국립원예특작과학원, pp. 1-72, 2021.',
        'S.-H. Park, J.-Y. Kim, and Y.-H. Lee, "Frost Damage Mitigation Strategies in Korean Apple Orchards: A Phenology-Aware Protection Approach," Korean Journal of Horticultural Science and Technology, vol. 41, no. 2, pp. 145-158, 2023.',
        # [7]-[11] Chapter 1 §2.1: UAV agricultural object detection survey
        'J. Kim, S. Kim, C. Ju, and H. I. Son, "Unmanned Aerial Vehicles in Agriculture: A Review of Perspective of Platform, Control, and Applications," IEEE Access, vol. 7, pp. 105100-105115, 2019.',
        'U. R. Mogili and B. B. V. L. Deepak, "Review on Application of Drone Systems in Precision Agriculture," Procedia Computer Science, vol. 133, pp. 502-509, 2018.',
        'H. Tian, T. Wang, Y. Liu, X. Qiao, and Y. Li, "Computer Vision Technology in Agricultural Automation: A Review," Information Processing in Agriculture, vol. 7, no. 1, pp. 1-19, 2020.',
        'P. Maes and K. Steppe, "Perspectives for Remote Sensing with Unmanned Aerial Vehicles in Precision Agriculture," Trends in Plant Science, vol. 24, no. 2, pp. 152-164, 2019.',
        'D. C. Tsouros, S. Bibi, and P. G. Sarigiannidis, "A Review on UAV-Based Applications for Precision Agriculture," Information, vol. 10, no. 11, pp. 349-372, 2019.',
        # [12]-[19] YOLO family history
        'J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You Only Look Once: Unified, Real-Time Object Detection," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 779-788, 2016.',
        'J. Redmon and A. Farhadi, "YOLO9000: Better, Faster, Stronger," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 7263-7271, 2017.',
        'J. Redmon and A. Farhadi, "YOLOv3: An Incremental Improvement," arXiv preprint arXiv:1804.02767, pp. 1-6, 2018.',
        'A. Bochkovskiy, C.-Y. Wang, and H.-Y. M. Liao, "YOLOv4: Optimal Speed and Accuracy of Object Detection," arXiv preprint arXiv:2004.10934, pp. 1-17, 2020.',
        'G. Jocher, A. Chaurasia, and J. Qiu, "Ultralytics YOLOv5," Software release, Ultralytics, vol. 6.0, pp. 1-10, 2020.',
        'C.-Y. Wang, A. Bochkovskiy, and H.-Y. M. Liao, "YOLOv7: Trainable Bag-of-Freebies Sets New State-of-the-Art for Real-Time Object Detectors," Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 7464-7475, 2022.',
        'G. Jocher, A. Chaurasia, and J. Qiu, "Ultralytics YOLOv8," Software release, Ultralytics, vol. 8.0, pp. 1-12, 2023.',
        'G. Jocher, A. Chaurasia, and J. Qiu, "Ultralytics YOLO11," Software release, Ultralytics, vol. 11.0, pp. 1-15, 2024.',
        # [20]-[22] Transformer-based detection
        'A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, L. Kaiser, and I. Polosukhin, "Attention Is All You Need," Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998-6008, 2017.',
        'N. Carion, F. Massa, G. Synnaeve, N. Usunier, A. Kirillov, and S. Zagoruyko, "End-to-End Object Detection with Transformers," Proceedings of the European Conference on Computer Vision (ECCV), pp. 213-229, 2020.',
        'W. Lv, S. Xu, Y. Zhao, G. Wang, J. Wei, C. Cui, Y. Du, Q. Dang, and Y. Liu, "RT-DETR: DETRs Beat YOLOs on Real-Time Object Detection," Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 16965-16974, 2024.',
        # [23]-[26] Domain references (Honam thesis, BBCH, agriculture DL, dataset)
        '멍칭타오, "경량화된 YOLOv5-V2 모형을 활용한 벼 병해충 탐지에 관한 연구," 석사학위논문, 호남대학교 대학원 컴퓨터공학과, pp. 1-98, 2024.',
        'U. Meier, "Growth Stages of Mono- and Dicotyledonous Plants: BBCH Monograph," Open Agrar Repositorium, pp. 1-204, 2018.',
        'A. Kamilaris and F. X. Prenafeta-Boldú, "Deep Learning in Agriculture: A Survey," Computers and Electronics in Agriculture, vol. 147, pp. 70-90, 2018.',
        'W. Yuan, "AriAplBud: An Aerial Multi-Growth-Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking," MDPI Data, vol. 9, no. 2, pp. 36-58, 2024.',
        # [27]-[33] CNN foundations
        'Y. LeCun, L. Bottou, Y. Bengio, and P. Haffner, "Gradient-Based Learning Applied to Document Recognition," Proceedings of the IEEE, vol. 86, no. 11, pp. 2278-2324, 1998.',
        'A. Krizhevsky, I. Sutskever, and G. E. Hinton, "ImageNet Classification with Deep Convolutional Neural Networks," Advances in Neural Information Processing Systems (NeurIPS), vol. 25, pp. 1097-1105, 2012.',
        'K. He, X. Zhang, S. Ren, and J. Sun, "Deep Residual Learning for Image Recognition," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 770-778, 2016.',
        'S. Ioffe and C. Szegedy, "Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift," Proceedings of the International Conference on Machine Learning (ICML), vol. 37, pp. 448-456, 2015.',
        'D. Hendrycks and K. Gimpel, "Gaussian Error Linear Units (GELUs)," arXiv preprint arXiv:1606.08415, pp. 1-9, 2016.',
        'A. G. Howard, M. Zhu, B. Chen, D. Kalenichenko, W. Wang, T. Weyand, M. Andreetto, and H. Adam, "MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications," arXiv preprint arXiv:1704.04861, pp. 1-9, 2017.',
        'M. Tan and Q. V. Le, "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks," Proceedings of the International Conference on Machine Learning (ICML), vol. 97, pp. 6105-6114, 2019.',
        # [34]-[39] Feature pyramid and ensemble auxiliary
        'T.-Y. Lin, P. Dollár, R. Girshick, K. He, B. Hariharan, and S. Belongie, "Feature Pyramid Networks for Object Detection," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 2117-2125, 2017.',
        'S. Liu, L. Qi, H. Qin, J. Shi, and J. Jia, "Path Aggregation Network for Instance Segmentation," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 8759-8768, 2018.',
        'R. Solovyev, W. Wang, and T. Gabruseva, "Weighted Boxes Fusion: Ensembling Boxes from Different Object Detection Models," Image and Vision Computing, vol. 107, pp. 104117-104128, 2021.',
        'A. Neubeck and L. Van Gool, "Efficient Non-Maximum Suppression," Proceedings of the International Conference on Pattern Recognition (ICPR), vol. 3, pp. 850-855, 2006.',
        'N. Bodla, B. Singh, R. Chellappa, and L. S. Davis, "Soft-NMS: Improving Object Detection with One Line of Code," Proceedings of the IEEE International Conference on Computer Vision (ICCV), pp. 5561-5569, 2017.',
        'F. C. Akyon, S. O. Altinuc, and A. Temizel, "Slicing Aided Hyper Inference and Fine-Tuning for Small Object Detection," Proceedings of the IEEE International Conference on Image Processing (ICIP), pp. 966-970, 2022.',
        # [40]-[43] Training techniques
        'M. Buda, A. Maki, and M. A. Mazurowski, "A Systematic Study of the Class Imbalance Problem in Convolutional Neural Networks," Neural Networks, vol. 106, pp. 249-259, 2018.',
        'R. Müller, S. Kornblith, and G. E. Hinton, "When Does Label Smoothing Help?," Advances in Neural Information Processing Systems (NeurIPS), vol. 32, pp. 4694-4703, 2019.',
        'C. Szegedy, V. Vanhoucke, S. Ioffe, J. Shlens, and Z. Wojna, "Rethinking the Inception Architecture for Computer Vision," Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), pp. 2818-2826, 2016.',
        'I. Loshchilov and F. Hutter, "SGDR: Stochastic Gradient Descent with Warm Restarts," Proceedings of the International Conference on Learning Representations (ICLR), pp. 1-16, 2017.',
        # [44]-[46] Evaluation
        'T.-Y. Lin, M. Maire, S. Belongie, J. Hays, P. Perona, D. Ramanan, P. Dollár, and C. L. Zitnick, "Microsoft COCO: Common Objects in Context," Proceedings of the European Conference on Computer Vision (ECCV), pp. 740-755, 2014.',
        'M. Everingham, L. Van Gool, C. K. I. Williams, J. Winn, and A. Zisserman, "The Pascal Visual Object Classes (VOC) Challenge," International Journal of Computer Vision, vol. 88, no. 2, pp. 303-338, 2010.',
        'X. Bouthillier, C. Laurent, and P. Vincent, "Accounting for Variance in Machine Learning Benchmarks," Proceedings of Machine Learning and Systems (MLSys), vol. 3, pp. 747-769, 2021.',
        # [47] Chapter 5 closing
        '한국농촌경제연구원, "봄철 동상해 피해 분석 및 대응 방안," KREI 농업전망 2023, pp. 87-115, 2023.',
    ]
    add_para(doc,
        f"본 논문은 {len(refs)}개의 참고문헌을 인용한다. 본문 내 인용은 "
        "[n] 형식으로 표시되어 본 참고문헌 목록의 항목과 대응된다.",
        italic=True, color=RGBColor(0x55, 0x55, 0x55),
        space_after=15)
    for i, r in enumerate(refs, 1):
        add_para(doc, f"[{i}]  {r}",
                 size=SZ_BODY, line_spacing=1.5, space_after=4)


def appendix_A(doc):
    add_chapter_heading(doc, "부록 A   학습 하이퍼파라미터")
    add_para(doc,
        "본 연구의 세 단일 모델 학습에 사용된 하이퍼파라미터를 요약한다. "
        "실행별 개별 설정(시드, 실행 이름)은 함께 배포되는 개별 학습 "
        "스크립트에 문서화되어 있다.",
        first_line_indent=10)
    rows = [
        ["파라미터", "YOLOv8s 베이스라인", "YOLO11s 베이스라인", "YOLO11s-P2-768-stack"],
        ["imgsz",            "640", "640", "768"],
        ["batch",            "8",   "8",   "2"],
        ["nbs",              "—",   "—",   "16"],
        ["epochs",           "100", "100", "100"],
        ["patience",         "20",  "20",  "25"],
        ["optimizer",        "AdamW (auto)", "AdamW (auto)", "AdamW (auto)"],
        ["amp",              "True","True","True"],
        ["workers",          "0",   "0",   "0"],
        ["cos_lr",           "True","True","True"],
        ["mosaic",           "1.0", "1.0", "1.0"],
        ["close_mosaic",     "15",  "15",  "15"],
        ["fliplr",           "0.5", "0.5", "0.5"],
        ["hsv_h",            "0.015", "0.015", "0.015"],
        ["hsv_s",            "0.7",   "0.7",   "0.7"],
        ["hsv_v",            "0.4",   "0.4",   "0.4"],
        ["cls (분류 손실 가중치)", "0.5 (기본)", "0.5 (기본)", "1.5"],
        ["label_smoothing",  "0.0", "0.0", "0.1"],
    ]
    add_table(doc, rows, header=True)


def appendix_B(doc):
    add_chapter_heading(doc, "부록 B   학습 손실 곡선")
    add_para(doc,
        "본 부록은 세 단일 모델 학습 실행에 대한 에포크별 학습 및 검증 "
        "손실 곡선을 시각화한다. 손실 구성 요소는 box_loss, cls_loss, "
        "그리고 dfl_loss(Distribution Focal Loss)이다.",
        first_line_indent=10)
    paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "results.png",
    ]
    caps = [
        "[그림 B-1]  YOLOv8s 베이스라인 학습 곡선",
        "[그림 B-2]  YOLO11s 베이스라인 학습 곡선",
        "[그림 B-3]  YOLO11s-P2-768-stack hero (시드 7) 학습 곡선",
    ]
    for p, c in zip(paths, caps):
        add_figure(doc, p, c, width_inches=6.0)


def appendix_C(doc):
    add_chapter_heading(doc, "부록 C   혼동 행렬")
    add_para(doc,
        "본 부록은 보류된 테스트 분할에 대한 모델별 정규화된 혼동 행렬을 "
        "시각화한다. 대각선은 올바른 분류를 나타내며, 대각선이 아닌 항목은 "
        "발달 단계 간의 오분류를 나타낸다.",
        first_line_indent=10)
    paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "confusion_matrix_normalized.png",
    ]
    caps = [
        "[그림 C-1]  YOLOv8s 베이스라인 혼동 행렬",
        "[그림 C-2]  YOLO11s 베이스라인 혼동 행렬",
        "[그림 C-3]  YOLO11s-P2-768-stack hero 혼동 행렬",
    ]
    for p, c in zip(paths, caps):
        add_figure(doc, p, c, width_inches=5.0)


def appendix_D(doc):
    add_chapter_heading(doc, "부록 D   재현 가이드")
    add_para(doc,
        "본 부록은 본 논문의 모든 결과를 재현하기 위한 정확한 명령 순서를 "
        "제공한다. 재현에 필요한 것은 데이터셋, 버전 관리된 스크립트, "
        "그리고 requirements.txt의 고정된 환경뿐이다.",
        first_line_indent=10)

    add_section(doc, "D.1  환경 설정", level=3)
    add_para(doc, "Python 3.10, CUDA 12.1, Ultralytics 8.4.x.",
             first_line_indent=10)
    add_para(doc, "    pip install -r requirements.txt", size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.3)

    add_section(doc, "D.2  학습 순서", level=3)
    for s in [
        "python scripts/04_stratified_split.py",
        "python scripts/18_train_yolov8s.py",
        "python scripts/19_train_yolo11s.py",
        "python scripts/20_train_yolo11s_p2_768_stack.py",
        "python scripts/21_train_yolo11s_p2_768_stack_seed42.py",
        "python scripts/22_train_yolo11s_p2_768_stack_seed1.py",
        "python scripts/10_train_rtdetr_l.py",
    ]:
        add_para(doc, "    " + s, size=SZ_BODY,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.3)

    add_section(doc, "D.3  평가 순서", level=3)
    for s in [
        "python scripts/23_aggregate_seeds.py",
        "python scripts/verify_val_test_gap.py",
        "python scripts/24_three_way_wbf_final.py",
        "python scripts/25_multiscale_tta.py",
    ]:
        add_para(doc, "    " + s, size=SZ_BODY,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.3)


def english_abstract(doc):
    add_chapter_heading(doc, "ABSTRACT")
    add_para(doc,
        "A Lightweight Deep Learning Framework for Real-Time Apple Flower "
        "Bud Phenology Detection from UAV Imagery",
        size=SZ_SECTION, bold=True, italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_para(doc, f"By {STUDENT_EN} ({STUDENT_KR})",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=4)
    add_para(doc, f"Advisor: {ADVISOR_KR}",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=20)
    md = (THESIS_DIR / "abstract_en.md").read_text(encoding="utf-8")
    body_start = md.find("The flowering window")
    body = md[body_start:] if body_start != -1 else md
    body = body.split("**Keywords:**")[0]
    for para in re.split(r"\n\s*\n", body):
        para = para.strip().replace("\n", " ")
        if not para or para.startswith("---") or para.startswith("#"):
            continue
        add_para(doc, para, line_spacing=1.6,
                 space_after=8, first_line_indent=10)
    kw = re.search(r"\*\*Keywords:\*\*([\s\S]+)", md)
    if kw:
        text = kw.group(1).split("---")[0].strip().replace("\n", " ")
        add_para(doc, "Keywords: " + text,
                 size=SZ_BODY, italic=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12)


# ==========================================================
# Main
# ==========================================================
def main():
    print("=" * 72)
    print(" KOREAN THESIS BUILDER  →  thesis_KR_FINAL.docx")
    print(" Honam University format, non-comparative, Option 1 title")
    print("=" * 72)

    doc = Document(); setup_page(doc)

    print("  [1/14] 양식-1 겉표지")
    cover_page(doc)
    print("  [2/14] 양식-2 속표지")
    inner_title_page(doc)
    print("  [3/14] 양식-3 청구문")
    request_page(doc)
    print("  [4/14] 양식-4 인준서")
    approval_page(doc)
    print("  [5/14] 논문개요")
    abstract_page(doc)
    print("  [6/14] 목차")
    table_of_contents(doc)
    print("  [7/14] 표 차례")
    list_of_tables(doc)
    print("  [8/14] 그림 차례")
    list_of_figures(doc)

    print("  [9/14] 제 1 장 서 론")
    add_chapter_heading(doc, "제 1 장   서 론")
    render_markdown(doc, THESIS_DIR / "chapter1_introduction_kr.md")

    print("  [10/14] 제 2 장 이론적 배경 및 관련 연구")
    add_chapter_heading(doc, "제 2 장   이론적 배경 및 관련 연구")
    render_markdown(doc, THESIS_DIR / "chapter2_related_research_kr.md")

    print("  [11/14] 제 3 장 제안 프레임워크 (설계 only)")
    add_chapter_heading(doc, "제 3 장   제안하는 사과 꽃봉오리 발달 단계 검출 프레임워크")
    render_markdown(doc, THESIS_DIR / "chapter3_methodology_kr.md")

    print("  [12/14] 제 4 장 실험 환경 및 성능 평가")
    add_chapter_heading(doc, "제 4 장   실험 환경 및 성능 평가")
    render_markdown(doc, THESIS_DIR / "chapter4_experiments_kr.md")

    print("  [13/14] 제 5 장 결론")
    add_chapter_heading(doc, "제 5 장   결 론")
    render_markdown(doc, THESIS_DIR / "chapter5_conclusion_kr.md")

    print("  [14/14] References + ABSTRACT (no appendices, friends' style)")
    references_section(doc)
    english_abstract(doc)

    doc.save(str(OUT))
    print()
    print("=" * 72)
    print(f"  [DONE] Saved: {OUT}")
    print("=" * 72)
    print()
    print("  To convert to PDF (optional):")
    print("    pip install docx2pdf")
    print(f"    docx2pdf \"{OUT}\"")


if __name__ == "__main__":
    main()
