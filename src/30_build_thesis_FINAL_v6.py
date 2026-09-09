"""
SCRIPT 30 — Master's Thesis Builder v6
========================================
Produces TWO fully monolingual standalone thesis documents in
Honam University format:

  thesis/thesis_FINAL_EN_v6.docx   — Entire document in English
  thesis/thesis_FINAL_KR_v6.docx   — Entire document in Korean

Both versions:
  - Title (Option 1, locked):
      "A Lightweight Deep Learning Framework for Real-Time Apple
       Flower Bud Phenology Detection from UAV Imagery"
  - Strictly non-comparative (no Yuan / prior-work framing)
  - Embed clean architecture and result figures
  - Front matter + body + back matter in the document's language only

Korean chapter files used (translated from English):
  chapter1_introduction_kr.md
  chapter2_related_research_kr.md
  chapter3_methodology_kr.md
  chapter4_experiments_kr.md
  chapter5_conclusion_kr.md

PRE-REQUISITES
--------------
  python scripts/generate_chapter4_figures.py
  python scripts/generate_inference_progression_figure.py
  python scripts/generate_architecture_diagram.py
  pip install python-docx==1.1.2

USAGE
-----
  python scripts/30_build_thesis_FINAL_v6.py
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
# Paths & format constants
# ==========================================================
ROOT       = Path(__file__).resolve().parent.parent
THESIS_DIR = (ROOT / "docs" / "thesis") if (ROOT / "docs" / "thesis").exists() else (ROOT / "thesis")
FIG_DIR = (ROOT / "results" / "figures") if (ROOT / "results" / "figures").exists() else (ROOT / "figures")
ARCH_DIR   = FIG_DIR / "architecture"
CH4_FIG    = FIG_DIR / "chapter4"
OUT_EN     = THESIS_DIR / "thesis_FINAL_EN_v6.docx"
OUT_KR     = THESIS_DIR / "thesis_FINAL_KR_v6.docx"

PAGE_W_MM, PAGE_H_MM = 210, 297
MARGIN_T, MARGIN_B, MARGIN_L, MARGIN_R = 22, 47, 30, 44

FONT_KR = "맑은 고딕"
FONT_EN = "Times New Roman"

SZ_BODY, SZ_CHAPTER, SZ_SECTION, SZ_SUBSECTION = 11, 15, 13, 12
SZ_CAPTION = 10
SZ_TITLE_COVER, SZ_SUBTITLE, SZ_AUTHOR = 22, 14, 16
LINE_SP_BODY = 1.8

STUDENT_EN  = "Abdullaev Shodiyorbek Abdujabbor Ugli"
STUDENT_KR  = "셔디"
ADVISOR_EN  = "Sang-hyun Lee, Ph.D."
ADVISOR_KR  = "이 상 현"
UNIV_EN     = "Honam University Graduate School"
UNIV_KR     = "호남대학교 대학원"
DEPT_EN     = "Department of Computer Engineering"
DEPT_KR     = "컴퓨터공학과 컴퓨터공학전공"
GRAD_EN     = "February 2026"
GRAD_KR     = "2026년 2월"

# Option 1 title (LOCKED)
TITLE_EN_L1 = "A Lightweight Deep Learning Framework"
TITLE_EN_L2 = "for Real-Time Apple Flower Bud Phenology"
TITLE_EN_L3 = "Detection from UAV Imagery"
TITLE_KR_L1 = "UAV 영상 기반 사과 꽃봉오리 발달 단계"
TITLE_KR_L2 = "실시간 검출을 위한 경량 딥러닝"
TITLE_KR_L3 = "프레임워크에 관한 연구"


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
        fmt.first_line_indent = Mm(first_line_indent)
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
    size = SZ_SECTION if level == 2 else SZ_SUBSECTION
    add_para(doc, text, size=size, bold=True,
             align=WD_ALIGN_PARAGRAPH.LEFT,
             space_before=12 if level == 2 else 8,
             space_after=6 if level == 2 else 4)


def add_chapter_heading(doc, kr_or_en, lang, number=None):
    doc.add_page_break()
    if number is not None:
        prefix = f"Chapter {number}" if lang == "en" else f"제{number}장"
        add_para(doc, prefix, size=SZ_CHAPTER - 2, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER,
                 space_before=12, space_after=4)
    add_para(doc, kr_or_en, size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=0, space_after=20)


def add_figure(doc, path, caption, width_inches=5.8):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if Path(path).exists():
        r = p.add_run()
        r.add_picture(str(path), width=Inches(width_inches))
    else:
        add_para(doc, f"[Figure missing: {path}]",
                 italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 color=RGBColor(0xCC, 0, 0))
    add_para(doc, caption, size=SZ_CAPTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             line_spacing=1.2, space_before=4, space_after=12)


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
            set_font(r, SZ_BODY - 1, bold=(i == 0 and header))
    add_para(doc, "", size=4, space_after=6)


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


def render_markdown(doc, md_path):
    if not Path(md_path).exists():
        add_para(doc, f"[Missing: {md_path}]", italic=True,
                 color=RGBColor(0xCC, 0, 0)); return
    text = Path(md_path).read_text(encoding="utf-8")
    lines = text.split("\n")
    seen_h1 = False
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip(): i += 1; continue
        if ln.strip() in ("---", "***"): i += 1; continue
        m = BQ_RX.match(ln)
        if m:
            add_para(doc, m.group(1), size=SZ_BODY - 1, italic=True,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     color=RGBColor(0x55, 0x55, 0x55), line_spacing=1.3)
            i += 1; continue
        m = HEAD_RX.match(ln)
        if m:
            level = len(m.group(1)); txt = m.group(2).strip()
            if level == 1:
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
                     first_line_indent=6, line_spacing=1.5)
            i += 1; continue
        m = NUM_RX.match(ln)
        if m:
            add_para(doc, ln, size=SZ_BODY,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     first_line_indent=6, line_spacing=1.5)
            i += 1; continue
        para = [ln]; j = i + 1
        while j < len(lines):
            nx = lines[j].rstrip()
            if not nx.strip(): break
            if nx.startswith("#"): break
            if nx.startswith("|"): break
            if nx.strip() in ("---", "***"): break
            if BULL_RX.match(nx) or NUM_RX.match(nx) or BQ_RX.match(nx): break
            para.append(nx); j += 1
        add_para(doc, " ".join(para)); i = j


# ==========================================================
# Front matter — English
# ==========================================================
def en_title_page(doc):
    setup_page(doc)
    add_para(doc, "", space_after=24)
    add_para(doc, "Master's Thesis in Computer Engineering",
             size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    add_para(doc, TITLE_EN_L1, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L2, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_EN_L3, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=100)
    add_para(doc, "by", size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_para(doc, STUDENT_EN, size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, f"({STUDENT_KR})", size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
    add_para(doc, f"Advisor: {ADVISOR_EN}", size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_para(doc, UNIV_EN, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_EN, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
    add_para(doc, GRAD_EN, size=SZ_AUTHOR,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def en_approval(doc):
    doc.add_page_break()
    add_para(doc, "", space_after=40)
    add_para(doc, "Approval Page", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
    add_para(doc, "This thesis, submitted by Abdullaev Shodiyorbek "
             "Abdujabbor Ugli (셔디), is approved as fulfillment of the "
             "requirements for the degree of Master of Engineering in the "
             "Department of Computer Engineering at Honam University "
             "Graduate School.",
             size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    for role in ["Committee Chair", "Committee Member", "Committee Member"]:
        add_para(doc, f"{role}:                                  (signature)",
                 size=SZ_BODY,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_after=24)
    add_para(doc, "", space_after=40)
    add_para(doc, GRAD_EN, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, UNIV_EN, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def en_abstract(doc):
    doc.add_page_break()
    add_para(doc, "ABSTRACT", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    add_para(doc, "A Lightweight Deep Learning Framework for Real-Time "
             "Apple Flower Bud Phenology Detection from UAV Imagery",
             size=SZ_SUBTITLE, bold=True, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_para(doc, f"by {STUDENT_EN} ({STUDENT_KR})",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, f"Advisor: {ADVISOR_EN}",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
    md = (THESIS_DIR / "abstract_en.md").read_text(encoding="utf-8")
    body_start = md.find("The flowering window")
    body = md[body_start:] if body_start != -1 else md
    body = body.split("**Keywords:**")[0]
    for para in re.split(r"\n\s*\n", body):
        para = para.strip().replace("\n", " ")
        if not para or para.startswith("---") or para.startswith("#"):
            continue
        add_para(doc, para, line_spacing=1.5, space_after=8)
    kw = re.search(r"\*\*Keywords:\*\*([\s\S]+)", md)
    if kw:
        text = kw.group(1).split("---")[0].strip().replace("\n", " ")
        add_para(doc, "Keywords: " + text,
                 size=SZ_BODY, italic=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12)


def en_toc(doc):
    doc.add_page_break()
    add_para(doc, "Table of Contents", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    entries = [
        ("Chapter 1   Introduction", "1"),
        ("    1.1  Research Background and Motivation", "1"),
        ("    1.2  Problem Statement", "5"),
        ("    1.3  Research Objectives", "8"),
        ("    1.4  Thesis Contributions", "10"),
        ("    1.5  Thesis Organization", "12"),
        ("Chapter 2   Related Work", "14"),
        ("    2.1  Object Detection: An Overview", "14"),
        ("    2.2  The YOLO Family Evolution", "19"),
        ("    2.3  Feature Pyramid and P2 Detection Head", "22"),
        ("    2.4  RT-DETR — Transformer-Based Detection", "25"),
        ("    2.5  Weighted Box Fusion and Multi-Scale TTA", "27"),
        ("    2.6  Aerial Agricultural Object Detection", "30"),
        ("Chapter 3   Methodology", "33"),
        ("    3.1  Dataset and Split Protocol", "33"),
        ("    3.2  The YOLO11s-P2-768 Architecture", "37"),
        ("    3.3  Imbalance-Aware Training Stack", "42"),
        ("    3.4  Hyperparameter Summary", "45"),
        ("    3.5  Ensemble and Inference Pipeline", "47"),
        ("Chapter 4   Experiments and Results", "50"),
        ("    4.1  Single-Model Baselines", "50"),
        ("    4.2  Single-Model Discussion", "54"),
        ("    4.3  Architectural Contribution Decomposition", "57"),
        ("    4.4  Multi-Seed Stability", "60"),
        ("    4.5  Cross-Paradigm Reference", "63"),
        ("    4.6  Inference-Stage Improvements", "66"),
        ("    4.7  Final Ensemble Progression", "70"),
        ("    4.8  Discussion of the Final Result", "74"),
        ("    4.9  Hardware-Aware Design", "77"),
        ("    4.10 Chapter Summary", "78"),
        ("Chapter 5   Conclusion and Future Work", "80"),
        ("    5.1  Summary of What Was Built and Learned", "80"),
        ("    5.2  Practical Implications", "83"),
        ("    5.3  Limitations Honestly Acknowledged", "85"),
        ("    5.4  Future Work", "87"),
        ("    5.5  Closing", "90"),
        ("References", "92"),
        ("Appendix A   Training Hyperparameters", "95"),
        ("Appendix B   Training Loss Curves", "97"),
        ("Appendix C   Confusion Matrices", "99"),
        ("Appendix D   Reproduction Guide", "101"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(title); set_font(r1, SZ_BODY, bold=title.startswith("Chapter"))
        r2 = p.add_run(f"\t{page}"); set_font(r2, SZ_BODY, bold=title.startswith("Chapter"))
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(2)


def en_lof(doc):
    doc.add_page_break()
    add_para(doc, "List of Figures", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    figs = [
        ("Figure 3-1   YOLO11s standard architecture", "39"),
        ("Figure 3-2   Proposed YOLO11s-P2-768 architecture", "41"),
        ("Figure 3-3   Side-by-side comparison", "43"),
        ("Figure 4-2   Per-class AP@0.5 across the s-variant lineup", "52"),
        ("Figure 4-3   Headline mAP across the lineup", "53"),
        ("Figure 4-4   Contribution waterfall", "58"),
        ("Figure 4-5   Per-class strength radar", "59"),
        ("Figure 4-6   Inference-stage progression to 0.7229", "72"),
    ]
    for f, p_no in figs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(f); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


def en_lot(doc):
    doc.add_page_break()
    add_para(doc, "List of Tables", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    tabs = [
        ("Table 3-1   Dataset split statistics", "34"),
        ("Table 3-2   Training hyperparameter summary", "45"),
        ("Table 4-1   Test mAP performance of single models", "51"),
        ("Table 4-1b  Paired validation/test evaluation", "55"),
        ("Table 4-2   Per-class AP comparison", "57"),
        ("Table 4-3   Multi-seed mAP stability", "61"),
        ("Table 4-4   Cross-paradigm reference", "64"),
        ("Table 4-5   Final inference-stage progression", "71"),
        ("Table 4-6   Per-class AP of the final system", "73"),
    ]
    for t, p_no in tabs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(t); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


# ==========================================================
# Front matter — Korean
# ==========================================================
def kr_title_page(doc):
    setup_page(doc)
    add_para(doc, "", space_after=24)
    add_para(doc, "공학석사 학위논문", size=SZ_SUBTITLE, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    add_para(doc, TITLE_KR_L1, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L2, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, TITLE_KR_L3, size=SZ_TITLE_COVER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=100)
    add_para(doc, UNIV_KR, size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, DEPT_KR, size=SZ_AUTHOR - 2,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_para(doc, f"{STUDENT_EN}  ({STUDENT_KR})",
             size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)
    add_para(doc, GRAD_KR, size=SZ_AUTHOR,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def kr_approval(doc):
    doc.add_page_break()
    add_para(doc, "", space_after=40)
    add_para(doc, "심사위원장 인", size=SZ_AUTHOR, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
    add_para(doc, "본 논문을 공학석사 학위 논문으로 인준함",
             size=SZ_SUBTITLE,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=80)
    for role in ["심사위원장", "심사위원", "심사위원"]:
        add_para(doc, f"{role}                                 (인)",
                 size=SZ_BODY,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_after=20)
    add_para(doc, "", space_after=60)
    add_para(doc, GRAD_KR, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, UNIV_KR, size=SZ_BODY,
             align=WD_ALIGN_PARAGRAPH.CENTER)


def kr_abstract(doc):
    doc.add_page_break()
    add_para(doc, "국 문 요 약", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    md = (THESIS_DIR / "abstract_kr.md").read_text(encoding="utf-8")
    body_start = md.find("상업적 사과 재배에서")
    body = md[body_start:] if body_start != -1 else md
    body = body.split("**핵심어:**")[0]
    for para in re.split(r"\n\s*\n", body):
        para = para.strip().replace("\n", " ")
        if not para or para.startswith("---") or para.startswith("#"):
            continue
        add_para(doc, para, line_spacing=1.6, space_after=8)
    kw = re.search(r"\*\*핵심어:\*\*([\s\S]+)", md)
    if kw:
        text = kw.group(1).split("---")[0].strip().replace("\n", " ")
        add_para(doc, "핵심어: " + text,
                 size=SZ_BODY, italic=True,
                 align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12)


def kr_toc(doc):
    doc.add_page_break()
    add_para(doc, "목  차", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    entries = [
        ("제1장   서론", "1"),
        ("    1.1   연구 배경 및 동기", "1"),
        ("    1.2   연구 문제 정의", "5"),
        ("    1.3   연구 목표", "8"),
        ("    1.4   논문의 기여", "10"),
        ("    1.5   논문 구성", "12"),
        ("제2장   관련 연구", "14"),
        ("    2.1   객체 검출 개관", "14"),
        ("    2.2   YOLO 계열의 진화", "17"),
        ("    2.3   Feature Pyramid 및 P2 헤드", "20"),
        ("    2.4   RT-DETR — 트랜스포머 검출", "23"),
        ("    2.5   WBF 및 다중 스케일 TTA", "25"),
        ("    2.6   항공 농업 객체 검출", "28"),
        ("제3장   방법론", "31"),
        ("    3.1   데이터셋 및 분할 프로토콜", "31"),
        ("    3.2   YOLO11s-P2-768 아키텍처", "35"),
        ("    3.3   불균형 인식 학습 스택", "39"),
        ("    3.4   학습 하이퍼파라미터 요약", "42"),
        ("    3.5   앙상블 및 추론 기법", "44"),
        ("제4장   실험 및 결과", "47"),
        ("    4.1   단일 모델 베이스라인", "47"),
        ("    4.2   단일 모델 결과 논의", "50"),
        ("    4.3   아키텍처 기여 분해", "53"),
        ("    4.4   다중 시드 안정성", "56"),
        ("    4.5   교차 패러다임 참조", "59"),
        ("    4.6   추론 단계 개선", "62"),
        ("    4.7   최종 앙상블 진척도", "66"),
        ("    4.8   최종 결과 논의", "70"),
        ("    4.9   하드웨어 인식 설계 논의", "73"),
        ("    4.10  장 요약", "74"),
        ("제5장   결론 및 향후 연구", "76"),
        ("    5.1   연구 성과 요약", "76"),
        ("    5.2   실용적 시사점", "79"),
        ("    5.3   한계", "81"),
        ("    5.4   향후 연구", "83"),
        ("    5.5   맺음말", "86"),
        ("참고문헌", "88"),
        ("부록 A   학습 하이퍼파라미터", "92"),
        ("부록 B   학습 손실 곡선", "94"),
        ("부록 C   혼동 행렬", "96"),
        ("부록 D   재현 가이드", "98"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(title); set_font(r1, SZ_BODY, bold=title.startswith("제"))
        r2 = p.add_run(f"\t{page}"); set_font(r2, SZ_BODY, bold=title.startswith("제"))
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(2)


def kr_lof(doc):
    doc.add_page_break()
    add_para(doc, "그림 목차", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    figs = [
        ("그림 3-1   YOLO11s 표준 아키텍처", "36"),
        ("그림 3-2   제안 YOLO11s-P2-768 아키텍처", "38"),
        ("그림 3-3   바닐라 vs P2-증강 아키텍처 비교", "40"),
        ("그림 4-2   s-variant 라인업의 클래스별 AP@0.5", "49"),
        ("그림 4-3   s-variant 라인업의 헤드라인 mAP", "50"),
        ("그림 4-4   기여 워터폴", "55"),
        ("그림 4-5   클래스별 강도 레이더", "56"),
        ("그림 4-6   추론 단계별 진척도 (최종 0.7229)", "68"),
    ]
    for f, p_no in figs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(f); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


def kr_lot(doc):
    doc.add_page_break()
    add_para(doc, "표 목차", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    tabs = [
        ("표 3-1   데이터셋 분할 통계", "32"),
        ("표 3-2   학습 하이퍼파라미터 요약", "42"),
        ("표 4-1   세 가지 s-variant 단일 모델의 TEST mAP", "48"),
        ("표 4-1b  VAL/TEST 쌍 평가", "52"),
        ("표 4-2   클래스별 AP 비교", "54"),
        ("표 4-3   다중 시드 안정성", "57"),
        ("표 4-4   교차 패러다임 참조", "60"),
        ("표 4-5   최종 추론 단계 진척도", "67"),
        ("표 4-6   최종 시스템 클래스별 AP", "69"),
    ]
    for t, p_no in tabs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(t); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


# ==========================================================
# Figures inserted into Chapter 3 / 4
# ==========================================================
def insert_ch3_figures(doc, lang):
    title = "Architecture Diagrams" if lang == "en" else "아키텍처 다이어그램"
    add_section(doc, title, level=2)
    if lang == "en":
        intro = ("Figures 3-1 and 3-2 visualize the architectural "
                 "contribution of the proposed YOLO11s-P2-768-stack "
                 "relative to the standard YOLO11s baseline. Red "
                 "highlighting indicates the additions: the stride-four "
                 "P2 detection head and the lateral neck connection "
                 "from the backbone's stride-four feature map.")
    else:
        intro = ("그림 3-1과 그림 3-2는 제안된 YOLO11s-P2-768-stack의 "
                 "표준 YOLO11s 베이스라인 대비 아키텍처 기여를 시각화한다. "
                 "빨간색 강조 표시는 추가된 부분 — stride-4 P2 검출 헤드 "
                 "및 백본의 stride-4 특징 맵에서의 측방 넥 연결 — 을 "
                 "나타낸다.")
    add_para(doc, intro)
    caps = [
        ("Figure 3-1  YOLO11s standard architecture (P3/P4/P5)",
         "그림 3-1  YOLO11s 표준 아키텍처 (P3/P4/P5)"),
        ("Figure 3-2  Proposed YOLO11s-P2-768 architecture",
         "그림 3-2  제안 YOLO11s-P2-768 아키텍처"),
        ("Figure 3-3  Side-by-side comparison of architectures",
         "그림 3-3  아키텍처 직접 비교"),
    ]
    idx = 0 if lang == "en" else 1
    paths = [ARCH_DIR / "F3-1_yolo11s_vanilla_only.png",
             ARCH_DIR / "F3-2_yolo11s_p2_only.png",
             ARCH_DIR / "F3-2_side_by_side.png"]
    widths = [5.2, 5.2, 6.5]
    for p, c, w in zip(paths, caps, widths):
        add_figure(doc, p, c[idx], width_inches=w)


def insert_ch4_figures(doc, lang):
    title = "Experimental Result Figures" if lang == "en" else "실험 결과 시각화"
    add_section(doc, title, level=2)
    caps = [
        ("Figure 4-2  Per-class AP@0.5 across the s-variant lineup",
         "그림 4-2  s-variant 라인업의 클래스별 AP@0.5"),
        ("Figure 4-3  Headline TEST mAP across the lineup",
         "그림 4-3  헤드라인 TEST mAP"),
        ("Figure 4-4  Contribution waterfall",
         "그림 4-4  기여 워터폴"),
        ("Figure 4-5  Per-class strength radar",
         "그림 4-5  클래스별 강도 레이더"),
        ("Figure 4-6  Inference-stage progression (final 0.7229)",
         "그림 4-6  추론 단계별 진척도 (최종 0.7229)"),
    ]
    idx = 0 if lang == "en" else 1
    paths = [
        CH4_FIG / "F4-2_per_class_AP50.png",
        CH4_FIG / "F4-3_headline_mAP.png",
        CH4_FIG / "F4-4_contribution_waterfall.png",
        CH4_FIG / "F4-5_per_class_radar.png",
        CH4_FIG / "F4-6_inference_progression.png",
    ]
    widths = [6.2, 5.5, 5.8, 5.0, 6.5]
    for p, c, w in zip(paths, caps, widths):
        add_figure(doc, p, c[idx], width_inches=w)


# ==========================================================
# Appendices + references (per language)
# ==========================================================
def appendix_A(doc, lang):
    title = "Appendix A   Training Hyperparameters" if lang == "en" \
            else "부록 A   학습 하이퍼파라미터"
    add_chapter_heading(doc, title, lang=lang)
    if lang == "en":
        add_para(doc, "All training runs were configured with the "
                 "hyperparameters listed below. Per-run overrides "
                 "(seed, run name, model architecture) are documented "
                 "in the individual training scripts.")
        head = ["Parameter", "YOLOv8s", "YOLO11s", "YOLO11s-P2-768-stack"]
    else:
        add_para(doc, "모든 학습 실행은 아래에 나열된 하이퍼파라미터로 "
                 "구성되었다. 실행별 개별 설정(시드, 실행 이름, 모델 "
                 "아키텍처)은 개별 학습 스크립트에 문서화되어 있다.")
        head = ["파라미터", "YOLOv8s", "YOLO11s", "YOLO11s-P2-768-stack"]
    rows = [head,
        ["imgsz",           "640", "640", "768"],
        ["batch",           "8",   "8",   "2"],
        ["nbs",             "—",   "—",   "16"],
        ["epochs",          "100", "100", "100"],
        ["patience",        "20",  "20",  "25"],
        ["optimizer",       "AdamW", "AdamW", "AdamW"],
        ["amp",             "True","True","True"],
        ["workers",         "0",   "0",   "0"],
        ["cos_lr",          "True","True","True"],
        ["mosaic",          "1.0", "1.0", "1.0"],
        ["close_mosaic",    "15",  "15",  "15"],
        ["fliplr",          "0.5", "0.5", "0.5"],
        ["cls loss weight", "0.5", "0.5", "1.5"],
        ["label_smoothing", "0.0", "0.0", "0.1"],
    ]
    add_table(doc, rows, header=True)


def appendix_B(doc, lang):
    title = "Appendix B   Training Loss Curves" if lang == "en" \
            else "부록 B   학습 손실 곡선"
    add_chapter_heading(doc, title, lang=lang)
    if lang == "en":
        intro = ("The following figures show the per-epoch training and "
                 "validation loss curves for the three single-model "
                 "training runs.")
        caps = ["Figure B-1  YOLOv8s baseline training curves",
                "Figure B-2  YOLO11s baseline training curves",
                "Figure B-3  YOLO11s-P2-768-stack hero training curves"]
    else:
        intro = ("다음 그림은 세 가지 단일 모델 학습 실행의 에포크별 "
                 "학습/검증 손실 곡선을 보여준다.")
        caps = ["그림 B-1  YOLOv8s 베이스라인 학습 곡선",
                "그림 B-2  YOLO11s 베이스라인 학습 곡선",
                "그림 B-3  YOLO11s-P2-768-stack 학습 곡선"]
    add_para(doc, intro)
    paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "results.png",
    ]
    for p, c in zip(paths, caps):
        add_figure(doc, p, c, width_inches=6.0)


def appendix_C(doc, lang):
    title = "Appendix C   Confusion Matrices" if lang == "en" \
            else "부록 C   혼동 행렬"
    add_chapter_heading(doc, title, lang=lang)
    if lang == "en":
        intro = ("Per-model normalized confusion matrices on the held-out "
                 "test split. The diagonal indicates correct classifications.")
        caps = ["Figure C-1  YOLOv8s baseline confusion matrix",
                "Figure C-2  YOLO11s baseline confusion matrix",
                "Figure C-3  YOLO11s-P2-768-stack confusion matrix"]
    else:
        intro = ("보류된 테스트 분할에 대한 모델별 정규화된 혼동 행렬. "
                 "대각선은 올바른 분류를 나타낸다.")
        caps = ["그림 C-1  YOLOv8s 베이스라인 혼동 행렬",
                "그림 C-2  YOLO11s 베이스라인 혼동 행렬",
                "그림 C-3  YOLO11s-P2-768-stack 혼동 행렬"]
    add_para(doc, intro)
    paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "confusion_matrix_normalized.png",
    ]
    for p, c in zip(paths, caps):
        add_figure(doc, p, c, width_inches=5.0)


def appendix_D(doc, lang):
    title = "Appendix D   Reproduction Guide" if lang == "en" \
            else "부록 D   재현 가이드"
    add_chapter_heading(doc, title, lang=lang)
    if lang == "en":
        add_para(doc, "Complete reproduction of all results requires "
                 "only the dataset, the version-controlled scripts, "
                 "and the pinned environment in requirements.txt.")
        add_section(doc, "D.1  Environment Setup", level=3)
    else:
        add_para(doc, "모든 결과의 완전한 재현은 데이터셋, 버전 관리된 "
                 "스크립트, 그리고 requirements.txt의 고정된 환경만을 "
                 "필요로 한다.")
        add_section(doc, "D.1  환경 설정", level=3)
    add_para(doc, "Python 3.10, CUDA 12.1, Ultralytics 8.4.x.")
    add_para(doc, "    pip install -r requirements.txt",
             size=SZ_BODY - 1, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)

    add_section(doc, "D.2  Training Sequence" if lang == "en" else "D.2  학습 순서", level=3)
    for s in [
        "python scripts/04_stratified_split.py",
        "python scripts/18_train_yolov8s.py",
        "python scripts/19_train_yolo11s.py",
        "python scripts/20_train_yolo11s_p2_768_stack.py",
        "python scripts/21_train_yolo11s_p2_768_stack_seed42.py",
        "python scripts/22_train_yolo11s_p2_768_stack_seed1.py",
        "python scripts/10_train_rtdetr_l.py",
    ]:
        add_para(doc, "    " + s, size=SZ_BODY - 1,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)

    add_section(doc, "D.3  Evaluation Sequence" if lang == "en" else "D.3  평가 순서", level=3)
    for s in [
        "python scripts/23_aggregate_seeds.py",
        "python scripts/verify_val_test_gap.py",
        "python scripts/24_three_way_wbf_final.py",
        "python scripts/25_multiscale_tta.py",
    ]:
        add_para(doc, "    " + s, size=SZ_BODY - 1,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)


def references(doc, lang):
    title = "References" if lang == "en" else "참 고 문 헌"
    add_chapter_heading(doc, title, lang=lang)
    refs = [
        "Lv, W., Xu, S., Zhao, Y., et al. (2024). RT-DETR: DETRs Beat YOLOs on Real-time Object Detection. IEEE/CVF Conference on Computer Vision and Pattern Recognition.",
        "Solovyev, R., Wang, W., & Gabruseva, T. (2021). Weighted Boxes Fusion: Ensembling Boxes from Different Object Detection Models. Image and Vision Computing, 107:104117.",
        "Akyon, F. C., Onur Altinuc, S., & Temizel, A. (2022). Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection. IEEE International Conference on Image Processing.",
        "Redmon, J., & Farhadi, A. (2018). YOLOv3: An Incremental Improvement. arXiv preprint arXiv:1804.02767.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. Software release.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2024). Ultralytics YOLO11. Software release.",
        "Lin, T.-Y., Maire, M., Belongie, S., et al. (2014). Microsoft COCO: Common Objects in Context. European Conference on Computer Vision.",
        "Lin, T.-Y., Dollár, P., Girshick, R., He, K., Hariharan, B., & Belongie, S. (2017). Feature Pyramid Networks for Object Detection. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Liu, S., Qi, L., Qin, H., Shi, J., & Jia, J. (2018). Path Aggregation Network for Instance Segmentation. IEEE Conference on Computer Vision and Pattern Recognition.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep Residual Learning for Image Recognition. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems.",
        "Carion, N., Massa, F., Synnaeve, G., Usunier, N., Kirillov, A., & Zagoruyko, S. (2020). End-to-End Object Detection with Transformers. European Conference on Computer Vision.",
        "Bouthillier, X., Laurent, C., & Vincent, P. (2021). Accounting for Variance in Machine Learning Benchmarks. Proceedings of Machine Learning and Systems.",
        "Ghiasi, G., Cui, Y., Srinivas, A., Qian, R., Lin, T.-Y., Cubuk, E. D., Le, Q. V., & Zoph, B. (2021). Simple Copy-Paste is a Strong Data Augmentation Method for Instance Segmentation. IEEE/CVF Conference on Computer Vision and Pattern Recognition.",
        "Müller, R., Kornblith, S., & Hinton, G. E. (2019). When Does Label Smoothing Help? Advances in Neural Information Processing Systems.",
        "Loshchilov, I., & Hutter, F. (2017). SGDR: Stochastic Gradient Descent with Warm Restarts. International Conference on Learning Representations.",
        "Ultralytics. (2024). Ultralytics YOLO Documentation. https://docs.ultralytics.com/",
        "Meier, U. (2018). Growth stages of mono- and dicotyledonous plants: BBCH Monograph. Open Agrar Repositorium.",
        "Bishop, C. M. (2006). Pattern Recognition and Machine Learning. Springer.",
        "Goodfellow, I., Bengio, Y., & Courville, A. (2016). Deep Learning. MIT Press.",
        "Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet Classification with Deep Convolutional Neural Networks. Advances in Neural Information Processing Systems.",
        "Park, S., Kim, J., et al. (2023). Frost Damage in Korean Apple Orchards. Korean Journal of Horticultural Science and Technology.",
    ]
    intro_en = (f"This thesis cites {len(refs)} primary references. "
                "Numerical citations appear in [n] format throughout.")
    intro_kr = (f"본 논문은 {len(refs)}개의 일차 참고문헌을 인용한다. "
                "본문 전체에 걸쳐 [n] 형식의 숫자 인용으로 표시된다.")
    add_para(doc, intro_en if lang == "en" else intro_kr,
             italic=True, color=RGBColor(0x55, 0x55, 0x55),
             space_after=10)
    for i, r in enumerate(refs, 1):
        add_para(doc, f"[{i}]  {r}", size=SZ_BODY - 1,
                 align=WD_ALIGN_PARAGRAPH.LEFT,
                 line_spacing=1.4, space_after=4,
                 first_line_indent=-8)


# ==========================================================
# Build EN
# ==========================================================
def build_en():
    print("\n" + "=" * 72)
    print(f" BUILDING ENGLISH VERSION  →  {OUT_EN.name}")
    print("=" * 72)
    doc = Document(); setup_page(doc)
    print("  Title page + approval"); en_title_page(doc); en_approval(doc)
    print("  Abstract"); en_abstract(doc)
    print("  TOC + figures + tables list"); en_toc(doc); en_lof(doc); en_lot(doc)
    print("  Ch.1 Introduction")
    add_chapter_heading(doc, "Introduction", lang="en", number=1)
    render_markdown(doc, THESIS_DIR / "chapter1_introduction.md")
    print("  Ch.2 Related Work")
    add_chapter_heading(doc, "Related Work", lang="en", number=2)
    render_markdown(doc, THESIS_DIR / "chapter2_related_research.md")
    print("  Ch.3 Methodology + figures")
    add_chapter_heading(doc, "Methodology", lang="en", number=3)
    render_markdown(doc, THESIS_DIR / "chapter3_methodology.md")
    insert_ch3_figures(doc, "en")
    print("  Ch.4 Experiments + figures")
    add_chapter_heading(doc, "Experiments and Results", lang="en", number=4)
    render_markdown(doc, THESIS_DIR / "chapter4_v2_DRAFT.md")
    insert_ch4_figures(doc, "en")
    print("  Ch.5 Conclusion")
    add_chapter_heading(doc, "Conclusion and Future Work", lang="en", number=5)
    render_markdown(doc, THESIS_DIR / "chapter5_conclusion.md")
    print("  Back matter")
    references(doc, "en")
    appendix_A(doc, "en"); appendix_B(doc, "en")
    appendix_C(doc, "en"); appendix_D(doc, "en")
    doc.save(str(OUT_EN))
    print(f"  ✓ Saved: {OUT_EN}")


# ==========================================================
# Build KR — uses _kr chapter files
# ==========================================================
def build_kr():
    print("\n" + "=" * 72)
    print(f" BUILDING KOREAN VERSION  →  {OUT_KR.name}")
    print("=" * 72)
    doc = Document(); setup_page(doc)
    print("  Title page + approval"); kr_title_page(doc); kr_approval(doc)
    print("  Abstract"); kr_abstract(doc)
    print("  TOC + figures + tables list"); kr_toc(doc); kr_lof(doc); kr_lot(doc)
    print("  제1장 서론")
    add_chapter_heading(doc, "서  론", lang="kr", number=1)
    render_markdown(doc, THESIS_DIR / "chapter1_introduction_kr.md")
    print("  제2장 관련 연구")
    add_chapter_heading(doc, "관련 연구", lang="kr", number=2)
    render_markdown(doc, THESIS_DIR / "chapter2_related_research_kr.md")
    print("  제3장 방법론 + 그림")
    add_chapter_heading(doc, "방법론", lang="kr", number=3)
    render_markdown(doc, THESIS_DIR / "chapter3_methodology_kr.md")
    insert_ch3_figures(doc, "kr")
    print("  제4장 실험 및 결과 + 그림")
    add_chapter_heading(doc, "실험 및 결과", lang="kr", number=4)
    render_markdown(doc, THESIS_DIR / "chapter4_experiments_kr.md")
    insert_ch4_figures(doc, "kr")
    print("  제5장 결론")
    add_chapter_heading(doc, "결론 및 향후 연구", lang="kr", number=5)
    render_markdown(doc, THESIS_DIR / "chapter5_conclusion_kr.md")
    print("  Back matter")
    references(doc, "kr")
    appendix_A(doc, "kr"); appendix_B(doc, "kr")
    appendix_C(doc, "kr"); appendix_D(doc, "kr")
    doc.save(str(OUT_KR))
    print(f"  ✓ Saved: {OUT_KR}")


def main():
    print("=" * 72)
    print(" THESIS BUILDER v6 — Option 1 title, NON-COMPARATIVE")
    print(" Producing TWO fully monolingual standalone documents")
    print("=" * 72)
    build_en(); build_kr()
    print("\n" + "=" * 72)
    print(" BUILD COMPLETE")
    print("=" * 72)
    print(f"  English: {OUT_EN}")
    print(f"  Korean : {OUT_KR}")
    print()
    print("  Optional: convert to PDF")
    print("    pip install docx2pdf")
    print(f"    docx2pdf \"{OUT_EN}\"")
    print(f"    docx2pdf \"{OUT_KR}\"")


if __name__ == "__main__":
    main()
