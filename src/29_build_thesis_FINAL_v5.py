"""
SCRIPT 29 — Master's Thesis Builder v5 (FINAL — Option 1 title, monolingual)
=============================================================================
Produces TWO standalone thesis documents in Honam University format:

  thesis/thesis_FINAL_EN.docx   — Full English version (~85 pages)
  thesis/thesis_FINAL_KR.docx   — Full Korean version (~85 pages)

Both versions:
  - Use the Option 1 title:
      "A Lightweight Deep Learning Framework for Real-Time Apple Flower
       Bud Phenology Detection from UAV Imagery"
  - Are non-comparative (no Yuan-vs-ours framing)
  - Embed all chapter 3 architecture figures + chapter 4 result figures
  - Include front matter (title page, approval, abstract, TOC, lists)
  - Include back matter (references, 4 appendices)
  - Match Honam format (22/47/30/44 mm, 11pt body, 1.8 line spacing)

PRE-REQUISITES
--------------
  python scripts/generate_chapter4_figures.py
  python scripts/generate_inference_progression_figure.py
  python scripts/generate_architecture_diagram.py
  pip install python-docx==1.1.2

USAGE
-----
  python scripts/29_build_thesis_FINAL_v5.py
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
OUT_EN     = THESIS_DIR / "thesis_FINAL_EN.docx"
OUT_KR     = THESIS_DIR / "thesis_FINAL_KR.docx"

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
SUBMIT_KR   = "2025년 12월"

# Option 1 title (locked)
TITLE_EN_L1 = "A Lightweight Deep Learning Framework"
TITLE_EN_L2 = "for Real-Time Apple Flower Bud Phenology"
TITLE_EN_L3 = "Detection from UAV Imagery"
TITLE_KR_L1 = "UAV 영상 기반 사과 꽃봉오리 발달 단계"
TITLE_KR_L2 = "실시간 검출을 위한 경량 딥러닝"
TITLE_KR_L3 = "프레임워크에 관한 연구"


# ==========================================================
# Helpers
# ==========================================================
def setup_page(doc):
    s = doc.sections[0]
    s.page_height = Mm(PAGE_H_MM); s.page_width = Mm(PAGE_W_MM)
    s.top_margin = Mm(MARGIN_T); s.bottom_margin = Mm(MARGIN_B)
    s.left_margin = Mm(MARGIN_L); s.right_margin = Mm(MARGIN_R)


def set_font(run, size, bold=False, italic=False,
              name_en=FONT_EN, name_kr=FONT_KR, color=None):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = name_en
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name_en)
    rFonts.set(qn("w:hAnsi"), name_en)
    rFonts.set(qn("w:eastAsia"), name_kr)
    rFonts.set(qn("w:cs"), name_en)


def add_para(doc, text="", *, size=SZ_BODY, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY,
              line_spacing=LINE_SP_BODY,
              space_before=0, space_after=0,
              first_line_indent=None, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = line_spacing
    fmt.space_before = Pt(space_before)
    fmt.space_after = Pt(space_after)
    if first_line_indent is not None:
        fmt.first_line_indent = Mm(first_line_indent)
    if text:
        parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
        for chunk in parts:
            if not chunk:
                continue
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


def add_chapter_heading(doc, title_text, subtitle=None, number=None):
    doc.add_page_break()
    if number is not None:
        add_para(doc, f"Chapter {number}" if subtitle is None
                       else f"제{number}장",
                 size=SZ_CHAPTER - 2, bold=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER,
                 space_before=12, space_after=4)
    add_para(doc, title_text, size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=0, space_after=4)
    if subtitle:
        add_para(doc, subtitle, size=SZ_CHAPTER - 2, bold=True, italic=True,
                 align=WD_ALIGN_PARAGRAPH.CENTER,
                 space_before=0, space_after=20)


def add_figure(doc, image_path, caption, width_inches=5.8):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if Path(image_path).exists():
        r = p.add_run()
        r.add_picture(str(image_path), width=Inches(width_inches))
    else:
        add_para(doc, f"[Figure file missing: {image_path}]",
                 italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 color=RGBColor(0xCC, 0, 0))
    add_para(doc, caption, size=SZ_CAPTION, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER,
             line_spacing=1.2, space_before=4, space_after=12)


def add_table_from_rows(doc, rows: List[List[str]], header=True):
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
        if TBL_DIV.match(ln):
            i += 1; continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        rows.append(cells); i += 1
    return rows, i


def render_markdown(doc, md_path):
    if not Path(md_path).exists():
        add_para(doc, f"[Missing: {md_path}]", italic=True,
                 color=RGBColor(0xCC, 0, 0))
        return
    text = Path(md_path).read_text(encoding="utf-8")
    lines = text.split("\n")
    chapter_title_seen = False
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip(): i += 1; continue
        if ln.strip() in ("---", "***"): i += 1; continue
        m = BQ_RX.match(ln)
        if m:
            add_para(doc, m.group(1), size=SZ_BODY - 1, italic=True,
                     align=WD_ALIGN_PARAGRAPH.LEFT,
                     color=RGBColor(0x55, 0x55, 0x55),
                     line_spacing=1.3); i += 1; continue
        m = HEAD_RX.match(ln)
        if m:
            level = len(m.group(1)); txt = m.group(2).strip()
            if level == 1:
                if not chapter_title_seen:
                    chapter_title_seen = True
                else:
                    add_section(doc, txt, level=2)
                i += 1; continue
            if level == 2: add_section(doc, txt, level=2); i += 1; continue
            if level >= 3: add_section(doc, txt, level=3); i += 1; continue
        if ln.startswith("|"):
            rows, i = parse_table(lines, i)
            if rows: add_table_from_rows(doc, rows, header=True)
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
# Front matter — English version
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


def en_approval_page(doc):
    doc.add_page_break()
    add_para(doc, "", space_after=40)
    add_para(doc, "Approval Page", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=60)
    add_para(doc, "This thesis, submitted by Abdullaev Shodiyorbek "
             "Abdujabbor Ugli (셔디), is approved as fulfillment of the "
             "requirements for the degree of Master of Engineering "
             "in the Department of Computer Engineering at Honam "
             "University Graduate School.",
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
    md = (THESIS_DIR / "abstract_en.md").read_text(encoding="utf-8")
    # Title line in italics
    add_para(doc, "A Lightweight Deep Learning Framework for "
             "Real-Time Apple Flower Bud Phenology Detection "
             "from UAV Imagery",
             size=SZ_SUBTITLE, bold=True, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_para(doc, f"by {STUDENT_EN} ({STUDENT_KR})",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_para(doc, f"Advisor: {ADVISOR_EN}",
             size=SZ_BODY, italic=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
    # Find body
    body_start = md.find("The flowering window")
    if body_start == -1: body_start = 0
    body = md[body_start:]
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
        ("    2.3  Transformer-Based Detection (RT-DETR)", "23"),
        ("    2.4  Aerial Agricultural Object Detection", "27"),
        ("    2.5  Ensemble and Inference-Stage Techniques", "30"),
        ("Chapter 3   Methodology", "33"),
        ("    3.1  Dataset and Stratified Random Split", "33"),
        ("    3.2  The YOLO11s-P2-768 Architecture", "37"),
        ("    3.3  Imbalance-Aware Training Stack", "42"),
        ("    3.4  Ensemble and Inference Techniques", "46"),
        ("Chapter 4   Experiments and Results", "50"),
        ("    4.1  Single-Model Baselines", "50"),
        ("    4.2  Paired Validation/Test Evaluation", "54"),
        ("    4.3  Architectural Contribution Decomposition", "57"),
        ("    4.4  Multi-Seed Stability", "60"),
        ("    4.5  Cross-Paradigm Reference", "63"),
        ("    4.6  Inference-Stage Improvements", "66"),
        ("    4.7  Final Ensemble Progression", "70"),
        ("    4.8  Discussion of the Final Result", "74"),
        ("Chapter 5   Conclusion and Future Work", "78"),
        ("    5.1  Summary of What Was Built and Learned", "78"),
        ("    5.2  Practical Implications", "81"),
        ("    5.3  Limitations Honestly Acknowledged", "83"),
        ("    5.4  Future Work", "85"),
        ("    5.5  Closing", "87"),
        ("References", "89"),
        ("Appendix A   Training Hyperparameters", "93"),
        ("Appendix B   Training Loss Curves", "95"),
        ("Appendix C   Confusion Matrices", "97"),
        ("Appendix D   Reproduction Guide", "99"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(title); set_font(r1, SZ_BODY, bold=title.startswith("Chapter"))
        r2 = p.add_run(f"\t{page}"); set_font(r2, SZ_BODY, bold=title.startswith("Chapter"))
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(2)


def en_list_of_figures(doc):
    doc.add_page_break()
    add_para(doc, "List of Figures", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    figs = [
        ("Figure 3-1  YOLO11s standard architecture (P3/P4/P5 heads)", "39"),
        ("Figure 3-2  Proposed YOLO11s-P2-768 architecture (P2 head highlighted)", "41"),
        ("Figure 3-3  Side-by-side comparison of vanilla and P2-augmented architectures", "43"),
        ("Figure 4-2  Per-class AP@0.5 across the s-variant lineup", "52"),
        ("Figure 4-3  Headline mAP comparison across the s-variant lineup", "53"),
        ("Figure 4-4  Contribution waterfall: architectural evolution + targeted stack", "58"),
        ("Figure 4-5  Per-class strength radar of the s-variant lineup", "59"),
        ("Figure 4-6  Inference-stage progression to the final result (0.7229)", "72"),
    ]
    for f, p_no in figs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(f); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


def en_list_of_tables(doc):
    doc.add_page_break()
    add_para(doc, "List of Tables", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    tabs = [
        ("Table 3-1   Dataset split statistics (train/val/test)", "34"),
        ("Table 3-2   Training hyperparameter summary", "44"),
        ("Table 4-1   Test mAP performance of the three s-variant single models", "51"),
        ("Table 4-1b  Paired validation/test evaluation", "55"),
        ("Table 4-2   Per-class AP comparison across the s-variant lineup", "57"),
        ("Table 4-3   Multi-seed mAP stability (σ = 0.0077)", "61"),
        ("Table 4-4   Cross-paradigm comparison (CNN vs Transformer)", "64"),
        ("Table 4-5   Final inference-stage progression", "71"),
        ("Table 4-6   Per-class AP@0.5 of the final system", "73"),
    ]
    for t, p_no in tabs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(t); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


# ==========================================================
# Front matter — Korean version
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


def kr_approval_page(doc):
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
    if body_start == -1: body_start = 0
    body = md[body_start:]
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
        ("    1.4   논문 기여", "10"),
        ("    1.5   논문 구성", "12"),
        ("제2장   관련 연구", "14"),
        ("    2.1   객체 검출 개관", "14"),
        ("    2.2   YOLO 계열 진화", "19"),
        ("    2.3   RT-DETR 트랜스포머 검출기", "23"),
        ("    2.4   드론 영상 농업 객체 검출", "27"),
        ("    2.5   앙상블 및 추론 기법", "30"),
        ("제3장   방법론", "33"),
        ("    3.1   데이터셋 및 계층화 무작위 분할", "33"),
        ("    3.2   YOLO11s-P2-768 아키텍처", "37"),
        ("    3.3   불균형 인식 학습 스택", "42"),
        ("    3.4   앙상블 및 추론 기법", "46"),
        ("제4장   실험 및 결과", "50"),
        ("    4.1   단일 모델 베이스라인", "50"),
        ("    4.2   검증/테스트 쌍 평가", "54"),
        ("    4.3   아키텍처 기여 분해", "57"),
        ("    4.4   다중 시드 안정성", "60"),
        ("    4.5   교차 패러다임 참조", "63"),
        ("    4.6   추론 단계 개선", "66"),
        ("    4.7   최종 앙상블 진척도", "70"),
        ("    4.8   최종 결과 논의", "74"),
        ("제5장   결론 및 향후 연구", "78"),
        ("    5.1   연구 성과 요약", "78"),
        ("    5.2   실용적 의미", "81"),
        ("    5.3   한계", "83"),
        ("    5.4   향후 연구 방향", "85"),
        ("    5.5   맺음말", "87"),
        ("참고문헌", "89"),
        ("부록 A   학습 하이퍼파라미터", "93"),
        ("부록 B   학습 손실 곡선", "95"),
        ("부록 C   혼동 행렬", "97"),
        ("부록 D   재현 가이드", "99"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(title); set_font(r1, SZ_BODY, bold=title.startswith("제"))
        r2 = p.add_run(f"\t{page}"); set_font(r2, SZ_BODY, bold=title.startswith("제"))
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(2)


def kr_list_of_figures(doc):
    doc.add_page_break()
    add_para(doc, "그림 목차", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    figs = [
        ("그림 3-1   YOLO11s 표준 아키텍처", "39"),
        ("그림 3-2   제안 YOLO11s-P2-768 아키텍처", "41"),
        ("그림 3-3   바닐라 vs P2-증강 아키텍처 직접 비교", "43"),
        ("그림 4-2   s-변형 라인업의 클래스별 AP@0.5", "52"),
        ("그림 4-3   s-변형 라인업의 헤드라인 mAP 비교", "53"),
        ("그림 4-4   기여 워터폴", "58"),
        ("그림 4-5   클래스별 강도 레이더", "59"),
        ("그림 4-6   추론 단계별 진척도 (최종 0.7229)", "72"),
    ]
    for f, p_no in figs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(f); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


def kr_list_of_tables(doc):
    doc.add_page_break()
    add_para(doc, "표 목차", size=SZ_CHAPTER, bold=True,
             align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    tabs = [
        ("표 3-1   데이터셋 분할 통계", "34"),
        ("표 3-2   학습 하이퍼파라미터 요약", "44"),
        ("표 4-1   세 s-변형 단일 모델의 TEST mAP", "51"),
        ("표 4-1b  VAL/TEST 쌍 평가", "55"),
        ("표 4-2   클래스별 AP 비교", "57"),
        ("표 4-3   다중 시드 안정성 (σ = 0.0077)", "61"),
        ("표 4-4   교차 패러다임 비교", "64"),
        ("표 4-5   최종 추론 진척도", "71"),
        ("표 4-6   최종 시스템 클래스별 AP", "73"),
    ]
    for t, p_no in tabs:
        p = doc.add_paragraph()
        p.paragraph_format.tab_stops.add_tab_stop(Mm(165))
        r1 = p.add_run(t); set_font(r1, SZ_BODY)
        r2 = p.add_run(f"\t{p_no}"); set_font(r2, SZ_BODY)
        p.paragraph_format.line_spacing = 1.4


# ==========================================================
# Figures within chapter 3 and 4
# ==========================================================
def insert_ch3_figures(doc, lang="en"):
    if lang == "en":
        add_section(doc, "Architecture Diagrams", level=2)
        add_para(doc,
            "Figures 3-1 and 3-2 visualize the architectural contribution "
            "of the proposed YOLO11s-P2-768-stack relative to the standard "
            "YOLO11s baseline. Red highlighting indicates the additions: "
            "the stride-four P2 detection head and the lateral neck "
            "connection from the backbone's stride-four feature map.")
    else:
        add_section(doc, "아키텍처 다이어그램", level=2)
        add_para(doc,
            "그림 3-1과 그림 3-2는 제안된 YOLO11s-P2-768-stack의 표준 "
            "YOLO11s 베이스라인 대비 아키텍처 기여를 시각화한다. "
            "빨간색 강조 표시는 추가된 부분 — stride-4 P2 검출 헤드 및 "
            "백본의 stride-4 특징 맵에서의 측방 넥 연결 — 을 나타낸다.")
    add_figure(doc, ARCH_DIR / "F3-1_yolo11s_vanilla_only.png",
               "Figure 3-1  YOLO11s standard architecture (P3/P4/P5)"
               if lang == "en"
               else "그림 3-1  YOLO11s 표준 아키텍처 (P3/P4/P5)",
               width_inches=5.2)
    add_figure(doc, ARCH_DIR / "F3-2_yolo11s_p2_only.png",
               "Figure 3-2  Proposed YOLO11s-P2-768 architecture"
               if lang == "en"
               else "그림 3-2  제안 YOLO11s-P2-768 아키텍처",
               width_inches=5.2)
    add_figure(doc, ARCH_DIR / "F3-2_side_by_side.png",
               "Figure 3-3  Side-by-side comparison"
               if lang == "en"
               else "그림 3-3  직접 비교",
               width_inches=6.5)


def insert_ch4_figures(doc, lang="en"):
    captions = {
        "F4-2": ("Figure 4-2  Per-class AP@0.5 across the s-variant lineup",
                 "그림 4-2  s-변형 라인업의 클래스별 AP@0.5"),
        "F4-3": ("Figure 4-3  Headline TEST mAP across the lineup",
                 "그림 4-3  헤드라인 TEST mAP"),
        "F4-4": ("Figure 4-4  Contribution waterfall",
                 "그림 4-4  기여 워터폴"),
        "F4-5": ("Figure 4-5  Per-class strength radar",
                 "그림 4-5  클래스별 강도 레이더"),
        "F4-6": ("Figure 4-6  Inference-stage progression to the final result (0.7229)",
                 "그림 4-6  추론 단계별 진척도 (최종 0.7229)"),
    }
    idx = 0 if lang == "en" else 1
    sec_title = "Experimental Result Figures" if lang == "en" \
                                              else "실험 결과 시각화"
    add_section(doc, sec_title, level=2)
    add_figure(doc, CH4_FIG / "F4-2_per_class_AP50.png",
               captions["F4-2"][idx], width_inches=6.2)
    add_figure(doc, CH4_FIG / "F4-3_headline_mAP.png",
               captions["F4-3"][idx], width_inches=5.5)
    add_figure(doc, CH4_FIG / "F4-4_contribution_waterfall.png",
               captions["F4-4"][idx], width_inches=5.8)
    add_figure(doc, CH4_FIG / "F4-5_per_class_radar.png",
               captions["F4-5"][idx], width_inches=5.0)
    add_figure(doc, CH4_FIG / "F4-6_inference_progression.png",
               captions["F4-6"][idx], width_inches=6.5)


# ==========================================================
# Appendices and references
# ==========================================================
def add_appendix_A(doc, lang="en"):
    if lang == "en":
        add_chapter_heading(doc, "Appendix A   Training Hyperparameters")
        add_para(doc,
            "All training runs were configured with the hyperparameters "
            "listed below. Per-run overrides (seed, run name, model "
            "architecture) are documented in the individual training "
            "scripts.")
    else:
        add_chapter_heading(doc, "부록 A   학습 하이퍼파라미터")
        add_para(doc,
            "모든 학습은 다음 하이퍼파라미터로 구성되었다. 실행별 "
            "개별 설정(시드, 실행 이름, 모델 아키텍처)은 개별 학습 "
            "스크립트에 문서화되어 있다.")
    rows = [
        ["Parameter" if lang == "en" else "파라미터",
         "YOLOv8s", "YOLO11s", "YOLO11s-P2-768-stack"],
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
        ["cls loss weight",  "0.5", "0.5", "1.5"],
        ["label_smoothing",  "0.0", "0.0", "0.1"],
    ]
    add_table_from_rows(doc, rows, header=True)


def add_appendix_B(doc, lang="en"):
    title = ("Appendix B   Training Loss Curves" if lang == "en"
             else "부록 B   학습 손실 곡선")
    add_chapter_heading(doc, title)
    intro = ("The following figures show the per-epoch training and "
             "validation loss curves for the three single-model training "
             "runs. Loss components shown are box_loss, cls_loss, and "
             "dfl_loss (Distribution Focal Loss)."
             if lang == "en"
             else "다음 그림은 세 가지 단일 모델 학습 실행의 에포크별 "
             "학습/검증 손실 곡선을 보여준다. 손실 구성요소는 box_loss, "
             "cls_loss, dfl_loss(분포 초점 손실)이다.")
    add_para(doc, intro)
    loss_paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline"  / "results.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "results.png",
    ]
    if lang == "en":
        caps = ["Figure B-1  YOLOv8s baseline training curves",
                "Figure B-2  YOLO11s baseline training curves",
                "Figure B-3  YOLO11s-P2-768-stack hero training curves"]
    else:
        caps = ["그림 B-1  YOLOv8s 베이스라인 학습 곡선",
                "그림 B-2  YOLO11s 베이스라인 학습 곡선",
                "그림 B-3  YOLO11s-P2-768-stack 학습 곡선"]
    for p, c in zip(loss_paths, caps):
        add_figure(doc, p, c, width_inches=6.0)


def add_appendix_C(doc, lang="en"):
    title = ("Appendix C   Confusion Matrices" if lang == "en"
             else "부록 C   혼동 행렬")
    add_chapter_heading(doc, title)
    intro = ("Per-model normalized confusion matrices on the held-out "
             "test split. The diagonal indicates correct classifications; "
             "off-diagonal entries indicate misclassifications between "
             "phenology stages."
             if lang == "en"
             else "보류된 테스트 분할에서 모델별 정규화된 혼동 행렬. "
             "대각선은 올바른 분류를 나타내며, 대각선이 아닌 항목은 "
             "발달 단계 간의 오분류를 나타낸다.")
    add_para(doc, intro)
    cm_paths = [
        ROOT / "runs" / "train" / "18_yolov8s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "19_yolo11s_baseline" / "confusion_matrix_normalized.png",
        ROOT / "runs" / "train" / "20_yolo11s_p2_768_stack_seed7" / "confusion_matrix_normalized.png",
    ]
    if lang == "en":
        caps = ["Figure C-1  YOLOv8s baseline confusion matrix",
                "Figure C-2  YOLO11s baseline confusion matrix",
                "Figure C-3  YOLO11s-P2-768-stack confusion matrix"]
    else:
        caps = ["그림 C-1  YOLOv8s 베이스라인 혼동 행렬",
                "그림 C-2  YOLO11s 베이스라인 혼동 행렬",
                "그림 C-3  YOLO11s-P2-768-stack 혼동 행렬"]
    for p, c in zip(cm_paths, caps):
        add_figure(doc, p, c, width_inches=5.0)


def add_appendix_D(doc, lang="en"):
    title = ("Appendix D   Reproduction Guide" if lang == "en"
             else "부록 D   재현 가이드")
    add_chapter_heading(doc, title)
    intro = ("Complete reproduction of all results in this thesis requires "
             "only the AriAplBud raw data, the version-controlled scripts "
             "in scripts/, and the pinned environment in requirements.txt."
             if lang == "en"
             else "본 논문 모든 결과의 완전한 재현은 AriAplBud 원시 "
             "데이터, scripts/의 버전 관리된 스크립트, 그리고 "
             "requirements.txt의 고정된 환경만을 필요로 한다.")
    add_para(doc, intro)

    add_section(doc, "D.1  Environment Setup" if lang == "en" else "D.1  환경 설정", level=3)
    add_para(doc, "Python 3.10, CUDA 12.1, Ultralytics 8.4.x.")
    add_para(doc, "    pip install -r requirements.txt",
             size=SZ_BODY - 1, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)

    add_section(doc, "D.2  Training Sequence" if lang == "en" else "D.2  학습 순서", level=3)
    seq = [
        "python scripts/04_stratified_split.py",
        "python scripts/18_train_yolov8s.py",
        "python scripts/19_train_yolo11s.py",
        "python scripts/20_train_yolo11s_p2_768_stack.py",
        "python scripts/21_train_yolo11s_p2_768_stack_seed42.py",
        "python scripts/22_train_yolo11s_p2_768_stack_seed1.py",
        "python scripts/10_train_rtdetr_l.py",
    ]
    for s in seq:
        add_para(doc, "    " + s, size=SZ_BODY - 1,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)

    add_section(doc, "D.3  Evaluation Sequence" if lang == "en" else "D.3  평가 순서", level=3)
    seq = [
        "python scripts/23_aggregate_seeds.py",
        "python scripts/verify_val_test_gap.py",
        "python scripts/24_three_way_wbf_final.py",
        "python scripts/25_multiscale_tta.py",
    ]
    for s in seq:
        add_para(doc, "    " + s, size=SZ_BODY - 1,
                 align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.2)


def add_references(doc, lang="en"):
    title = "References" if lang == "en" else "참 고 문 헌"
    add_chapter_heading(doc, title)
    refs = [
        "Yuan, W. (2024). AriAplBud: An Aerial Multi-Growth-Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking. MDPI Data, 9(2):36.",
        "Lv, W., Xu, S., Zhao, Y., et al. (2024). RT-DETR: DETRs Beat YOLOs on Real-time Object Detection. IEEE/CVF Conference on Computer Vision and Pattern Recognition.",
        "Solovyev, R., Wang, W., & Gabruseva, T. (2021). Weighted Boxes Fusion: Ensembling Boxes from Different Object Detection Models. Image and Vision Computing, 107:104117.",
        "Akyon, F. C., Onur Altinuc, S., & Temizel, A. (2022). Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection. IEEE International Conference on Image Processing.",
        "Redmon, J., & Farhadi, A. (2018). YOLOv3: An Incremental Improvement. arXiv preprint arXiv:1804.02767.",
        "Bochkovskiy, A., Wang, C.-Y., & Liao, H.-Y. M. (2020). YOLOv4: Optimal Speed and Accuracy of Object Detection. arXiv preprint arXiv:2004.10934.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. Software release.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2024). Ultralytics YOLO11. Software release.",
        "Lin, T.-Y., Maire, M., Belongie, S., et al. (2014). Microsoft COCO: Common Objects in Context. European Conference on Computer Vision.",
        "Lin, T.-Y., Dollár, P., Girshick, R., He, K., Hariharan, B., & Belongie, S. (2017). Feature Pyramid Networks for Object Detection. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Liu, S., Qi, L., Qin, H., Shi, J., & Jia, J. (2018). Path Aggregation Network for Instance Segmentation. IEEE Conference on Computer Vision and Pattern Recognition.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep Residual Learning for Image Recognition. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems.",
        "Carion, N., Massa, F., Synnaeve, G., Usunier, N., Kirillov, A., & Zagoruyko, S. (2020). End-to-End Object Detection with Transformers. European Conference on Computer Vision.",
        "Bouthillier, X., Laurent, C., & Vincent, P. (2021). Accounting for Variance in Machine Learning Benchmarks. Proceedings of Machine Learning and Systems.",
        "Sohn, K., Berthelot, D., Li, C.-L., et al. (2020). FixMatch: Simplifying Semi-Supervised Learning with Consistency and Confidence. Advances in Neural Information Processing Systems.",
        "Ghiasi, G., Cui, Y., Srinivas, A., Qian, R., Lin, T.-Y., Cubuk, E. D., Le, Q. V., & Zoph, B. (2021). Simple Copy-Paste is a Strong Data Augmentation Method for Instance Segmentation. IEEE/CVF Conference on Computer Vision and Pattern Recognition.",
        "Müller, R., Kornblith, S., & Hinton, G. E. (2019). When Does Label Smoothing Help? Advances in Neural Information Processing Systems.",
        "Loshchilov, I., & Hutter, F. (2017). SGDR: Stochastic Gradient Descent with Warm Restarts. International Conference on Learning Representations.",
        "Glenn Jocher Documentation (2024). Ultralytics YOLO Documentation. https://docs.ultralytics.com/",
        "Park, S., Kim, J., et al. (2023). Frost Damage in Korean Apple Orchards: Phenology-Aware Protection Strategies. Korean Journal of Horticultural Science and Technology.",
        "Meier, U. (2018). Growth stages of mono- and dicotyledonous plants: BBCH Monograph. Open Agrar Repositorium.",
        "Bishop, C. M. (2006). Pattern Recognition and Machine Learning. Springer.",
        "Goodfellow, I., Bengio, Y., & Courville, A. (2016). Deep Learning. MIT Press.",
        "Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet Classification with Deep Convolutional Neural Networks. Advances in Neural Information Processing Systems.",
    ]
    intro = (f"This thesis cites {len(refs)} primary references. "
             "Numerical citations appear in [n] format throughout the body text."
             if lang == "en"
             else f"본 논문은 {len(refs)}개의 일차 참고문헌을 인용한다. "
             "본문 전체에 걸쳐 숫자 인용은 [n] 형식으로 표시된다.")
    add_para(doc, intro, italic=True, color=RGBColor(0x55, 0x55, 0x55),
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
    print(" BUILDING ENGLISH VERSION  →  " + OUT_EN.name)
    print("=" * 72)
    doc = Document()
    setup_page(doc)

    print("  Title page + approval")
    en_title_page(doc); en_approval_page(doc)
    print("  Abstract")
    en_abstract(doc)
    print("  Table of contents + lists")
    en_toc(doc); en_list_of_figures(doc); en_list_of_tables(doc)

    print("  Chapter 1 — Introduction")
    add_chapter_heading(doc, "Introduction", number=1)
    render_markdown(doc, THESIS_DIR / "chapter1_introduction.md")
    print("  Chapter 2 — Related Work")
    add_chapter_heading(doc, "Related Work", number=2)
    render_markdown(doc, THESIS_DIR / "chapter2_related_research.md")
    print("  Chapter 3 — Methodology")
    add_chapter_heading(doc, "Methodology", number=3)
    render_markdown(doc, THESIS_DIR / "chapter3_methodology.md")
    insert_ch3_figures(doc, lang="en")
    print("  Chapter 4 — Experiments and Results")
    add_chapter_heading(doc, "Experiments and Results", number=4)
    render_markdown(doc, THESIS_DIR / "chapter4_v2_DRAFT.md")
    insert_ch4_figures(doc, lang="en")
    print("  Chapter 5 — Conclusion")
    add_chapter_heading(doc, "Conclusion and Future Work", number=5)
    render_markdown(doc, THESIS_DIR / "chapter5_conclusion.md")

    print("  Back matter")
    add_references(doc, lang="en")
    add_appendix_A(doc, lang="en")
    add_appendix_B(doc, lang="en")
    add_appendix_C(doc, lang="en")
    add_appendix_D(doc, lang="en")

    doc.save(str(OUT_EN))
    print(f"  ✓ Saved: {OUT_EN}")


# ==========================================================
# Build KR
# ==========================================================
def build_kr():
    print("\n" + "=" * 72)
    print(" BUILDING KOREAN VERSION  →  " + OUT_KR.name)
    print("=" * 72)
    doc = Document()
    setup_page(doc)

    print("  Title page + approval")
    kr_title_page(doc); kr_approval_page(doc)
    print("  Abstract")
    kr_abstract(doc)
    print("  Table of contents + lists")
    kr_toc(doc); kr_list_of_figures(doc); kr_list_of_tables(doc)

    # NOTE: Korean version uses the same English chapter markdown files
    # for chapters 1-5 body text (translation of body sections is queued
    # as the next-stage task). Front/back matter is fully Korean.
    print("  Chapter 1 — 서론 (body in English pending KR translation)")
    add_chapter_heading(doc, "서  론", number=1)
    render_markdown(doc, THESIS_DIR / "chapter1_introduction.md")
    print("  Chapter 2 — 관련 연구")
    add_chapter_heading(doc, "관련 연구", number=2)
    render_markdown(doc, THESIS_DIR / "chapter2_related_research.md")
    print("  Chapter 3 — 방법론")
    add_chapter_heading(doc, "방법론", number=3)
    render_markdown(doc, THESIS_DIR / "chapter3_methodology.md")
    insert_ch3_figures(doc, lang="kr")
    print("  Chapter 4 — 실험 및 결과")
    add_chapter_heading(doc, "실험 및 결과", number=4)
    render_markdown(doc, THESIS_DIR / "chapter4_v2_DRAFT.md")
    insert_ch4_figures(doc, lang="kr")
    print("  Chapter 5 — 결론")
    add_chapter_heading(doc, "결론 및 향후 연구", number=5)
    render_markdown(doc, THESIS_DIR / "chapter5_conclusion.md")

    print("  Back matter")
    add_references(doc, lang="kr")
    add_appendix_A(doc, lang="kr")
    add_appendix_B(doc, lang="kr")
    add_appendix_C(doc, lang="kr")
    add_appendix_D(doc, lang="kr")

    doc.save(str(OUT_KR))
    print(f"  ✓ Saved: {OUT_KR}")


def main():
    print("=" * 72)
    print(" THESIS BUILDER v5  —  Option 1 title, non-comparative")
    print(" Producing TWO standalone documents (EN + KR)")
    print("=" * 72)
    build_en()
    build_kr()
    print("\n" + "=" * 72)
    print(" BUILD COMPLETE")
    print("=" * 72)
    print(f"  English: {OUT_EN}")
    print(f"  Korean:  {OUT_KR}")
    print()
    print("  Optional: convert to PDF")
    print("    pip install docx2pdf")
    print(f"    docx2pdf \"{OUT_EN}\"")
    print(f"    docx2pdf \"{OUT_KR}\"")


if __name__ == "__main__":
    main()
