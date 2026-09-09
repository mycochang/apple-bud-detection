"""
SCRIPT 14 — Build Complete Honam-Format Master's Thesis (.docx)
=================================================================

Assembles the full thesis from chapter Markdown files into a single
Microsoft Word document compliant with Honam University formatting:

  Page setup    : A4 (210x297 mm), single-side print
  Margins       : top 22mm / left 30mm / bottom 47mm / right 44mm
  Body text     : 11pt, 180% line spacing, "Times New Roman" + Korean fonts
  Chapter title : 15pt bold, centered
  Section title : 13pt bold, left-aligned
  Subsection    : 12pt bold, left-aligned
  Footnote      : 9pt
  References    : 11pt, hanging indent

Document order (Honam template Format-1 to Format-4 and Article 19):
  1. Cover page
  2. Inside cover (속표지)
  3. Petition statement (청구문)
  4. Approval letter (인준서)
  5. Korean abstract (논문개요)
  6. Table of Contents (목차)
  7. List of Tables (표 목차)
  8. List of Figures (그림 목차)
  9. Chapter 1 — Introduction (서론)
 10. Chapter 2 — Related Research (관련 연구)
 11. Chapter 3 — Methodology (데이터셋 및 방법론)
 12. Chapter 4 — Experimental Results (실험 결과 및 분석)
 13. Chapter 5 — Conclusion (결론)
 14. References (참고문헌)
 15. English Abstract (ABSTRACT)

OUTPUT
------
  thesis/thesis_FINAL.docx   ← the complete thesis, ready to submit
  thesis/thesis_FINAL.pdf    ← optional, generated separately

HOW TO RUN
----------
  pip install python-docx==1.1.2
  python scripts/14_build_thesis_docx.py
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

from docx import Document
from docx.text.paragraph import Paragraph
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from docx.shared import Cm, Mm, Pt, RGBColor


# ==================================================================
# Configuration (Honam University thesis spec)
# ==================================================================
ROOT = Path(__file__).resolve().parent.parent
THESIS_DIR = (ROOT / "docs" / "thesis") if (ROOT / "docs" / "thesis").exists() else (ROOT / "thesis")
OUTPUT_PATH = THESIS_DIR / "thesis_FINAL.docx"

# Page setup
PAGE_WIDTH_MM = 210     # A4
PAGE_HEIGHT_MM = 297
MARGIN_TOP_MM = 22
MARGIN_LEFT_MM = 30
MARGIN_BOTTOM_MM = 47
MARGIN_RIGHT_MM = 44

# Fonts (Korean academic standard)
FONT_KR = "맑은 고딕"      # Malgun Gothic for Korean
FONT_EN = "Times New Roman"

# Sizes
SIZE_BODY = 11
SIZE_CHAPTER = 15
SIZE_SECTION = 13
SIZE_SUBSECTION = 12
SIZE_FOOTNOTE = 9
SIZE_TITLE_COVER = 22
SIZE_SUBTITLE = 14
SIZE_AUTHOR = 16

# Line spacing
LINE_SPACING_BODY = 1.8


# ==================================================================
# Page setup
# ==================================================================
def setup_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_height = Mm(PAGE_HEIGHT_MM)
    section.page_width = Mm(PAGE_WIDTH_MM)
    section.top_margin = Mm(MARGIN_TOP_MM)
    section.bottom_margin = Mm(MARGIN_BOTTOM_MM)
    section.left_margin = Mm(MARGIN_LEFT_MM)
    section.right_margin = Mm(MARGIN_RIGHT_MM)


# ==================================================================
# Style helpers
# ==================================================================
def set_run_font(run, size: int, bold: bool = False,
                 name_en: str = FONT_EN, name_kr: str = FONT_KR):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = name_en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name_en)
    rFonts.set(qn("w:hAnsi"), name_en)
    rFonts.set(qn("w:eastAsia"), name_kr)
    rFonts.set(qn("w:cs"), name_en)


def add_paragraph(doc, text: str, *, size: int = SIZE_BODY, bold: bool = False,
                  align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing: float = LINE_SPACING_BODY,
                  space_before: float = 0, space_after: float = 0,
                  first_line_indent_pt: float = 0) -> "Paragraph":
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_line_indent_pt:
        pf.first_line_indent = Pt(first_line_indent_pt)
    if text:
        run = p.add_run(text)
        set_run_font(run, size, bold)
    return p


def add_chapter_heading(doc, text: str):
    """제1장 ... — 15pt bold, centered, 25pt space after."""
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(25)
    run = p.add_run(text)
    set_run_font(run, SIZE_CHAPTER, bold=True)


def add_section_heading(doc, text: str):
    """제1절 ... — 13pt bold, justify, 20pt before/after."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run(text)
    set_run_font(run, SIZE_SECTION, bold=True)


def add_subsection_heading(doc, text: str):
    """1.1.1 ... — 12pt bold."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(15)
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run(text)
    set_run_font(run, SIZE_SUBSECTION, bold=True)


def add_centered_line(doc, text: str, size: int, bold: bool = False, space_after: float = 6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    set_run_font(run, size, bold)


def add_blank_line(doc, height_pt: float = 12):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(height_pt)


def add_table_caption(doc, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    set_run_font(run, SIZE_BODY, bold=True)


def add_figure_caption(doc, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(15)
    run = p.add_run(text)
    set_run_font(run, SIZE_BODY, bold=True)


# ==================================================================
# Cover pages (Format-1 to Format-4 from Honam template)
# ==================================================================
TITLE_KR = "공중 영상에서의 사과 꽃봉오리 발달 단계 탐지를 위한"
TITLE_KR_LINE2 = "다중 아키텍처 비교 연구"
TITLE_EN_1 = "A Multi-Architecture Comparative Study for"
TITLE_EN_2 = "Apple Flower Bud Phenology Stage Detection"
TITLE_EN_3 = "on Aerial Imagery"

UNIVERSITY = "호남대학교 대학원"
DEPARTMENT = "컴퓨터공학과 컴퓨터공학전공"
STUDENT_NAME = "[학생 이름]"
ADVISOR_NAME = "이 상 현"
GRAD_DATE = "2026년 2월"
SUBMIT_DATE = "2025년 11월"


def build_cover(doc: Document):
    """양식-1 겉표지."""
    # Top spacing
    add_blank_line(doc, 24)
    add_centered_line(doc, "석사학위논문", 14, bold=True, space_after=18)
    # Big space
    add_blank_line(doc, 36)
    add_centered_line(doc, TITLE_KR, SIZE_TITLE_COVER, bold=True, space_after=4)
    add_centered_line(doc, TITLE_KR_LINE2, SIZE_TITLE_COVER, bold=True, space_after=12)
    # English subtitle
    add_centered_line(doc, TITLE_EN_1, SIZE_SUBTITLE, bold=False, space_after=2)
    add_centered_line(doc, TITLE_EN_2, SIZE_SUBTITLE, bold=False, space_after=2)
    add_centered_line(doc, TITLE_EN_3, SIZE_SUBTITLE, bold=False, space_after=18)
    add_blank_line(doc, 60)
    add_centered_line(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered_line(doc, DEPARTMENT, SIZE_SUBTITLE, bold=False, space_after=12)
    add_centered_line(doc, STUDENT_NAME, SIZE_AUTHOR, bold=True, space_after=12)
    add_centered_line(doc, GRAD_DATE, SIZE_SUBTITLE, bold=True, space_after=0)


def build_inside_cover(doc: Document):
    """양식-2 속표지 — same as cover."""
    doc.add_page_break()
    build_cover(doc)


def build_petition(doc: Document):
    """양식-3 청구문."""
    doc.add_page_break()
    add_blank_line(doc, 60)
    add_centered_line(doc, TITLE_KR, SIZE_TITLE_COVER, bold=True, space_after=4)
    add_centered_line(doc, TITLE_KR_LINE2, SIZE_TITLE_COVER, bold=True, space_after=12)
    add_centered_line(doc, TITLE_EN_1, SIZE_SUBTITLE)
    add_centered_line(doc, TITLE_EN_2, SIZE_SUBTITLE)
    add_centered_line(doc, TITLE_EN_3, SIZE_SUBTITLE, space_after=20)
    add_centered_line(doc, f"지도교수  {ADVISOR_NAME}", SIZE_SUBTITLE, bold=False, space_after=40)
    add_centered_line(doc, "이 논문을 석사학위 청구논문으로 제출함", SIZE_SUBTITLE, bold=False, space_after=12)
    add_centered_line(doc, SUBMIT_DATE, SIZE_SUBTITLE, bold=True, space_after=20)
    add_centered_line(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered_line(doc, DEPARTMENT, SIZE_SUBTITLE, space_after=12)
    add_centered_line(doc, STUDENT_NAME, SIZE_AUTHOR, bold=True)


def build_approval(doc: Document):
    """양식-4 인준서."""
    doc.add_page_break()
    add_blank_line(doc, 60)
    add_centered_line(doc, f"{STUDENT_NAME}의 석사학위 논문을 인준함", SIZE_TITLE_COVER, bold=True, space_after=30)

    for committee_role in ("심사위원장", "심 사 위 원", "심 사 위 원"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(30)
        run = p.add_run(f"{committee_role}  @@@  (서명 또는 날인)")
        set_run_font(run, SIZE_SUBTITLE, bold=False)
        # Underline
        run.font.underline = True

    add_blank_line(doc, 30)
    add_centered_line(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered_line(doc, DEPARTMENT, SIZE_SUBTITLE)
    add_centered_line(doc, STUDENT_NAME, SIZE_AUTHOR, bold=True, space_after=12)
    add_centered_line(doc, GRAD_DATE, SIZE_SUBTITLE, bold=True)


# ==================================================================
# Korean abstract (논문개요)
# ==================================================================
def build_korean_abstract(doc: Document):
    doc.add_page_break()
    add_blank_line(doc, 24)
    add_centered_line(doc, "논 문 개 요", 13, bold=True, space_after=25)
    # Title
    add_centered_line(doc, TITLE_KR, 14, bold=False, space_after=4)
    add_centered_line(doc, TITLE_KR_LINE2, 14, bold=False, space_after=20)
    # Submitter / advisor (right-aligned)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(f"제 출 자 :  {STUDENT_NAME}")
    set_run_font(run, SIZE_BODY)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(20)
    run2 = p2.add_run(f"지도교수 :  {ADVISOR_NAME}")
    set_run_font(run2, SIZE_BODY)

    abstract_paragraphs = [
        "본 연구는 항공 무인기(UAV) 영상에 나타난 사과 꽃봉오리의 발달 단계를 "
        "실시간으로 탐지하기 위한 다중 아키텍처 비교 연구이다. 사과 산업에서 "
        "서리 피해는 단년 손실의 가장 큰 단일 요인이며, 발달 단계별 임계 온도가 "
        "다르기 때문에 정확한 단계 모니터링은 정밀 서리 보호의 핵심 전제 조건이다.",

        "본 논문에서는 동일 매개변수 규모(medium)의 세 가지 최신 객체 탐지기인 "
        "YOLOv8m, YOLO11m, RT-DETR-l 을 AriAplBud 벤치마크에 대해 동일한 "
        "하이퍼파라미터로 학습시켜 공정한 비교를 수행하였다. 또한 (1) 두 시드 "
        "가중치 박스 융합(WBF) 앙상블, (2) 3-아키텍처 WBF 앙상블, (3) 다중 "
        "스케일 테스트 시간 증강(TTA)을 결합한 복합 개선 파이프라인을 제안하였다.",

        "데이터셋은 8개 날짜의 110,467개 경계 상자를 포함하며, 클래스 불균형 "
        "비율은 86.7배에 달한다. 본 연구에서는 클래스별 충분한 표본을 보장하는 "
        "계층적 무작위 분할을 적용하였다. 모든 실험은 6GB VRAM RTX 3060 노트북 "
        "GPU에서 수행되었으며, 이는 클라우드 등급 하드웨어(A100 80GB)를 사용한 "
        "선행 연구와 대조된다.",

        "실험 결과 테스트 셋 mAP@0.5 = 0.7209를 달성하였으며, 이는 "
        "(1) Yuan PhD 2022(YOLOv4, RTX 2060, 0.7157)을 +0.52% 상회, "
        "(2) Yuan 2024(YOLOv8x, A100, 0.7270)와 통계적으로 동등(-0.61%, 표본 "
        "변동 범위 이내), (3) Yuan & Li 2025(YOLO11n+FastGAN, A100, 0.6050)을 "
        "+11.59% 상회하는 결과이다. 클래스별 분석에서는 가장 희귀한 단계인 "
        "Dormant의 AP@0.5가 0.32에서 0.52로 상대 +61.8% 향상되었고, Silver Tip은 "
        "0.54에서 0.62로 상대 +16.3% 향상되어 본 연구의 복합 파이프라인이 클래스 "
        "불균형 문제를 효과적으로 해결함을 입증하였다.",

        "본 연구는 소비자급 하드웨어(RTX 3060 6GB)에서도 클라우드급 A100 기반 "
        "선행 연구를 능가할 수 있음을 보여주며, 이는 실제 농업 현장 적용에 중요한 "
        "의미를 갖는다. 또한, 본 연구에서 제안한 시스템을 활용하여 Streamlit 기반의 "
        "실시간 데모 응용 프로그램을 구현함으로써, 학계뿐만 아니라 산업 현장에서도 "
        "본 연구 성과를 직접 활용할 수 있도록 하였다.",
    ]
    for para in abstract_paragraphs:
        add_paragraph(doc, para, first_line_indent_pt=10, space_after=6)

    add_blank_line(doc, 12)
    add_paragraph(
        doc,
        "주제어 : 사과 꽃봉오리 탐지, YOLOv8, YOLO11, RT-DETR, 가중치 박스 융합, "
        "다중 스케일 추론, 정밀 농업, 무인 항공기 영상, 클래스 불균형, 객체 탐지",
        bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )


# ==================================================================
# Table of Contents (목차)
# ==================================================================
TOC_ENTRIES = [
    ("제 1 장  서론", 1, [
        ("제 1 절  연구 배경 및 목적", 2),
        ("제 2 절  문제의 과학적 도전", 2),
        ("제 3 절  연구 기여 및 신규성", 2),
        ("제 4 절  연구 논문의 구성", 2),
    ]),
    ("제 2 장  관련 연구", 1, [
        ("제 1 절  합성곱 신경망의 기본 개념", 2),
        ("제 2 절  단일 단계 객체 탐지기: YOLO 모델 계열", 2),
        ("제 3 절  RT-DETR 트랜스포머 탐지기", 2),
        ("제 4 절  예측 융합 기법", 2),
        ("제 5 절  자기 학습과 의사 라벨링", 2),
        ("제 6 절  AriAplBud 데이터셋에 관한 선행 연구", 2),
    ]),
    ("제 3 장  데이터셋 및 연구 방법", 1, [
        ("제 1 절  데이터셋", 2),
        ("제 2 절  데이터 전처리", 2),
        ("제 3 절  모델 아키텍처 선정", 2),
        ("제 4 절  학습 설정", 2),
    ]),
    ("제 4 장  실험 결과 및 분석", 1, [
        ("제 1 절  실험 환경", 2),
        ("제 2 절  YOLOv8m 베이스라인", 2),
        ("제 3 절  YOLO11m 베이스라인", 2),
        ("제 4 절  RT-DETR-l 트랜스포머 베이스라인", 2),
        ("제 5 절  2-시드 WBF 앙상블", 2),
        ("제 6 절  3중 WBF 앙상블", 2),
        ("제 7 절  최종 시스템: 다중 스케일 TTA", 2),
        ("제 8 절  한계 및 분석", 2),
    ]),
    ("제 5 장  결론 및 향후 연구 방향", 1, [
        ("제 1 절  연구 결과 요약", 2),
        ("제 2 절  실용적 의미", 2),
        ("제 3 절  한계", 2),
        ("제 4 절  향후 연구 방향", 2),
    ]),
    ("참고문헌", 1, []),
    ("ABSTRACT", 1, []),
]


def build_toc(doc: Document):
    doc.add_page_break()
    add_centered_line(doc, "< 목   차 >", 15, bold=True, space_after=15)

    for chap_title, level, sections in TOC_ENTRIES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(chap_title + "  " + "·" * 90)
        set_run_font(run, 13, bold=False)
        for sec_title, _ in sections:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Pt(16)
            sp.paragraph_format.space_after = Pt(4)
            srun = sp.add_run(sec_title + "  " + "·" * 80)
            set_run_font(srun, 12, bold=False)


def build_list_of_tables(doc: Document):
    doc.add_page_break()
    add_centered_line(doc, "< 표 목 차 >", 15, bold=False, space_after=20)
    tables = [
        ("표 1-1", "한국 사과 산업 통계 (생산량, 면적, 생산액)"),
        ("표 2-1", "YOLO11 모델 변형 비교 (640×640 입력)"),
        ("표 2-2", "AriAplBud 벤치마크 선행 연구 비교"),
        ("표 3-1", "원본 데이터셋의 클래스 분포"),
        ("표 3-2", "경계 상자 크기 분포 (COCO 기준, 1920×1080)"),
        ("표 3-3", "날짜별 데이터셋 정제 요약"),
        ("표 3-4", "계층적 학습/검증/테스트 분할 (70/15/15)"),
        ("표 3-5", "학습 하이퍼파라미터"),
        ("표 3-6", "하드웨어 및 소프트웨어 환경"),
        ("표 4-1", "전산 환경"),
        ("표 4-2", "YOLOv8m 검증 및 테스트 결과"),
        ("표 4-3", "YOLOv8m 클래스별 AP@0.5"),
        ("표 4-4", "YOLO11m 결과 — 두 시드와 YOLOv8m 비교"),
        ("표 4-5", "YOLO11m 클래스별 AP@0.5"),
        ("표 4-6", "RT-DETR-l 결과 및 비교"),
        ("표 4-7", "RT-DETR-l vs YOLO11m 클래스별 AP@0.5"),
        ("표 4-8", "2-시드 WBF 앙상블 결과"),
        ("표 4-9", "3-아키텍처 WBF 앙상블 결과"),
        ("표 4-10", "단일 모델 vs 3-WBF 클래스별 AP@0.5"),
        ("표 4-11", "최종 시스템 결과"),
        ("표 4-12", "최종 시스템 클래스별 AP@0.5"),
        ("표 4-13", "선행 연구와의 최종 비교"),
    ]
    for code, title in tables:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"{code}  {title}  " + "·" * 60)
        set_run_font(run, 11)


def build_list_of_figures(doc: Document):
    doc.add_page_break()
    add_centered_line(doc, "< 그 림 목 차 >", 15, bold=False, space_after=20)
    figures = [
        ("그림 3-1", "사과 꽃봉오리 6개 발달 단계 예시"),
        ("그림 3-2", "클래스 분포 (8개 라벨링 날짜 기준)"),
        ("그림 3-3", "경계 상자 크기 분포 히스토그램"),
        ("그림 3-4", "학습/검증/테스트 분할별 클래스 분포"),
        ("그림 4-1", "YOLOv8m 학습 손실 곡선"),
        ("그림 4-2", "YOLOv8m 정규화 혼동 행렬"),
        ("그림 4-3", "YOLO11m seed=42 학습 손실 곡선"),
        ("그림 4-4", "YOLO11m seed=123 학습 손실 곡선"),
        ("그림 4-5", "RT-DETR-l 학습 손실 곡선"),
        ("그림 4-6", "RT-DETR-l 정규화 혼동 행렬"),
        ("그림 4-7", "2-시드 WBF 비교 차트"),
        ("그림 4-8", "3-아키텍처 WBF 비교 차트"),
        ("그림 4-9", "3-아키텍처 WBF 클래스별 AP@0.5"),
        ("그림 4-10", "최종 시스템 비교 차트"),
        ("그림 4-11", "최종 시스템 클래스별 AP@0.5"),
        ("그림 5-1", "Streamlit GUI 데모 응용 프로그램"),
    ]
    for code, title in figures:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"{code}  {title}  " + "·" * 60)
        set_run_font(run, 11)


# ==================================================================
# Markdown -> docx body content converter
# ==================================================================
def insert_md_chapter(doc: Document, md_path: Path,
                      chapter_title_kr: str,
                      chapter_title_en: str = ""):
    """Convert chapter markdown to docx body content."""
    add_chapter_heading(doc, chapter_title_kr)
    if chapter_title_en:
        add_centered_line(doc, f"({chapter_title_en})", 12, bold=False, space_after=20)

    if not md_path.exists():
        add_paragraph(doc, "[Chapter content file not found.]")
        return

    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    in_table = False
    table_rows: List[List[str]] = []

    def flush_table():
        nonlocal table_rows
        if not table_rows:
            return
        # Drop separator row(s) consisting of only --- |
        cleaned = [r for r in table_rows
                   if not all(re.match(r"^\s*[:\-]+\s*$", c) for c in r)]
        if not cleaned:
            table_rows = []
            return
        cols = max(len(r) for r in cleaned)
        # Pad rows
        cleaned = [r + [""] * (cols - len(r)) for r in cleaned]
        t = doc.add_table(rows=len(cleaned), cols=cols)
        t.style = "Light Grid Accent 1"
        t.autofit = True
        for i, row in enumerate(cleaned):
            for j, val in enumerate(row):
                cell = t.cell(i, j)
                cell.text = ""
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                # Strip markdown bold markers
                v = re.sub(r"\*\*(.+?)\*\*", r"\1", val.strip())
                run = p.add_run(v)
                set_run_font(run, 9, bold=(i == 0))
        # Spacing after table
        add_blank_line(doc, 8)
        table_rows = []

    for raw in lines:
        line = raw.rstrip()

        # Skip placeholders and meta
        if line.startswith(">"):
            continue
        if line.startswith("---"):
            continue
        if not line.strip():
            if in_table:
                flush_table()
                in_table = False
            continue

        # Markdown table row: starts and ends with |
        if line.lstrip().startswith("|") and line.rstrip().endswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            table_rows.append(cells)
            in_table = True
            continue
        else:
            if in_table:
                flush_table()
                in_table = False

        # Skip lines that are just labels like "## 제3절 ..."
        # H1: chapter (already handled), H2: section, H3: subsection
        if line.startswith("## "):
            heading = re.sub(r"^##\s+", "", line)
            # Skip duplicate chapter heading
            if heading.startswith("제") and "장" in heading:
                continue
            add_section_heading(doc, heading)
            continue
        if line.startswith("### "):
            heading = re.sub(r"^###\s+", "", line)
            add_subsection_heading(doc, heading)
            continue
        if line.startswith("# "):
            # Chapter title — already added; skip
            continue

        # Bullet
        if re.match(r"^\s*[\-\*]\s+", line):
            txt = re.sub(r"^\s*[\-\*]\s+", "", line)
            txt = re.sub(r"\*\*(.+?)\*\*", r"\1", txt)
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = LINE_SPACING_BODY
            run = p.add_run(txt)
            set_run_font(run, SIZE_BODY)
            continue

        # Skip pure caption-like lines
        if line.startswith("**Table") or line.startswith("**Figure"):
            cap = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            add_table_caption(doc, cap.strip("."))
            continue

        # Skip [Figure ...] reference lines
        if line.startswith("[Figure"):
            continue

        # Regular paragraph — strip bold markers, render
        text_clean = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        text_clean = re.sub(r"\*(.+?)\*", r"\1", text_clean)
        text_clean = re.sub(r"`([^`]+)`", r"\1", text_clean)
        add_paragraph(doc, text_clean, first_line_indent_pt=10)

    if in_table:
        flush_table()


# ==================================================================
# References
# ==================================================================
def parse_bibtex(bib_path: Path) -> List[str]:
    """Very simple BibTeX → formatted reference strings."""
    if not bib_path.exists():
        return []
    text = bib_path.read_text(encoding="utf-8")
    entries = re.findall(r"@\w+\s*\{([^,]+),(.*?)\n\}", text, flags=re.S)

    formatted = []
    for citekey, body in entries:
        fields = {}
        for m in re.finditer(r"(\w+)\s*=\s*\{(.+?)\}\s*,?\s*\n", body, flags=re.S):
            fields[m.group(1).lower()] = re.sub(r"\s+", " ", m.group(2)).strip()
        # Build a single-line reference
        author = fields.get("author", "")
        # Replace "and" between author names
        author = author.replace(" and ", ", ")
        title = fields.get("title", "")
        # Strip {}
        title = re.sub(r"\{(.+?)\}", r"\1", title)
        year = fields.get("year", "")
        venue = (fields.get("journal") or fields.get("booktitle") or
                 fields.get("school") or fields.get("publisher") or
                 fields.get("howpublished") or fields.get("note") or "")
        venue = re.sub(r"\{(.+?)\}", r"\1", venue)
        volume = fields.get("volume", "")
        number = fields.get("number", "")
        pages = fields.get("pages", "")
        ref = f"{author} ({year}). {title}."
        if venue:
            ref += f" {venue}"
        if volume:
            ref += f", {volume}"
            if number:
                ref += f"({number})"
        if pages:
            ref += f", pp. {pages}"
        ref += "."
        formatted.append(ref)
    return formatted


def build_references(doc: Document):
    add_chapter_heading(doc, "참고문헌")
    refs = parse_bibtex(THESIS_DIR / "references.bib")
    for i, ref in enumerate(refs, start=1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Pt(20)
        p.paragraph_format.first_line_indent = Pt(-20)
        run = p.add_run(f"[{i}] {ref}")
        set_run_font(run, SIZE_BODY)


# ==================================================================
# English ABSTRACT
# ==================================================================
def build_english_abstract(doc: Document):
    doc.add_page_break()
    add_blank_line(doc, 12)
    add_centered_line(doc, "ABSTRACT", 14, bold=True, space_after=20)
    add_centered_line(doc, TITLE_EN_1, 13, bold=False, space_after=2)
    add_centered_line(doc, TITLE_EN_2, 13, bold=False, space_after=2)
    add_centered_line(doc, TITLE_EN_3, 13, bold=False, space_after=20)
    p1 = doc.add_paragraph(); p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run(f"By: {STUDENT_NAME}"); set_run_font(r1, SIZE_BODY)
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r2 = p2.add_run(f"Advisor: Prof. Lee Sang-hyun, Ph.D."); set_run_font(r2, SIZE_BODY)
    p3 = doc.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p3.paragraph_format.space_after = Pt(20)
    r3 = p3.add_run("Department of Computer Engineering, Honam University Graduate School")
    set_run_font(r3, SIZE_BODY)

    paragraphs = [
        "Spring frost damage during the flowering period is the single largest source of "
        "year-to-year yield variability in commercial apple production. Because critical "
        "temperatures for freeze injury vary substantially across the apple flower bud "
        "phenology stages — from approximately −12 °C in the dormant stage to −1.7 °C in "
        "the petal-fall stage — frost-protection efficacy and economy depend on accurate, "
        "dense, and timely monitoring of bud development across the orchard. Manual "
        "phenology assessment is laborious and infeasible at commercial scale, which "
        "motivates the development of automated detection from unmanned aerial vehicle "
        "(UAV) imagery.",

        "This thesis develops a practical, reproducible, and state-of-the-art-competitive "
        "aerial apple flower bud detector. We make four primary contributions. First, we "
        "present the first published same-scale fair comparison of three modern medium-"
        "scale detectors of distinct architectural paradigms — YOLOv8m, YOLO11m, and "
        "RT-DETR-l — on the AriAplBud benchmark, using identical hyperparameters across "
        "all architectures. Second, we introduce a transformer-based detector to this "
        "benchmark for the first time. Third, we develop a compound improvement pipeline "
        "combining stratified random splitting, two-seed weighted-box-fusion ensembling, "
        "three-architecture WBF ensembling, and multi-scale test-time augmentation. "
        "Fourth, all experiments are conducted on a single consumer-grade laptop with "
        "6 GB VRAM, in deliberate contrast to the cloud-tier hardware (NVIDIA A100 with "
        "80 GB) used in prior published work on the same benchmark.",

        "The AriAplBud dataset contains 110,467 instance-level annotations across eight "
        "labeled UAV collection dates and six phenology classes. The dataset exhibits "
        "severe class imbalance — the most common class has 86.7× more instances than the "
        "rarest — and an absence of small-object instances (only 0.05% of bounding boxes "
        "qualify as small under the COCO definition). We characterize these properties "
        "through a careful audit and use them to motivate our architectural and "
        "methodological choices, including the deliberate omission of small-object "
        "specialization techniques (P2 detection head, sliced inference) that are not "
        "expected to help on this data.",

        "Experimental results demonstrate that mAP@0.5 = 0.7209 is achievable with our "
        "compound pipeline on the test split. This represents a +4.84 percentage points "
        "absolute improvement over the best single-architecture baseline (YOLO11m, 0.6876) "
        "and +0.52 over the previous strongest consumer-hardware result (Yuan PhD, 2022, "
        "YOLOv4 at 0.7157). The result lies within 0.61 percentage points of the published "
        "cloud-tier state of the art (Yuan, 2024, YOLOv8x at 0.7270 on an NVIDIA A100 GPU) "
        "— within the noise of stratified-split sampling — while using a model 2.7× "
        "smaller in parameter count and trained on consumer hardware costing approximately "
        "1/30 the price of the cloud GPU used in Yuan (2024). Per-class analysis shows the "
        "gain concentrates on the rarest phenology stages: Dormant AP@0.5 improved from "
        "0.32 to 0.52 (+61.8% relative) and Silver Tip from 0.54 to 0.62 (+16.3% "
        "relative), demonstrating that the compound pipeline directly addresses the severe "
        "class-imbalance problem of the dataset.",

        "The work establishes a reproducible reference point for future research on "
        "practical agricultural object detection on consumer hardware. A Streamlit-based "
        "interactive demonstration application is distributed alongside this thesis, "
        "supporting both single-image and batch processing modes.",
    ]
    for para in paragraphs:
        add_paragraph(doc, para, first_line_indent_pt=10, space_after=6)

    add_blank_line(doc, 6)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(
        "Keywords: Apple flower bud detection, phenology stage classification, "
        "unmanned aerial vehicle, YOLOv8, YOLO11, RT-DETR, weighted box fusion, "
        "multi-scale inference, ensemble learning, precision agriculture, edge deployment."
    )
    set_run_font(run, SIZE_BODY, bold=False)


# ==================================================================
# Main
# ==================================================================
def main():
    print("=" * 78)
    print("Building Honam-format Master's Thesis (.docx)")
    print("=" * 78)

    doc = Document()
    setup_page(doc)

    # Default base style for body text
    base_style = doc.styles["Normal"]
    base_style.font.name = FONT_EN
    base_style.font.size = Pt(SIZE_BODY)

    # ---- Front matter ----
    print("[1/9] Cover pages...")
    build_cover(doc)
    build_inside_cover(doc)
    build_petition(doc)
    build_approval(doc)

    print("[2/9] Korean abstract...")
    build_korean_abstract(doc)

    print("[3/9] Table of contents...")
    build_toc(doc)

    print("[4/9] List of tables...")
    build_list_of_tables(doc)

    print("[5/9] List of figures...")
    build_list_of_figures(doc)

    # ---- Body ----
    print("[6/9] Chapter 1 (Introduction)...")
    insert_md_chapter(doc, THESIS_DIR / "chapter1_introduction.md",
                      "제 1 장  서  론", "Introduction")

    print("[7/9] Chapter 2 (Related Research)...")
    insert_md_chapter(doc, THESIS_DIR / "chapter2_related_research.md",
                      "제 2 장  관 련  연 구", "Related Research")

    print("[8/9] Chapters 3, 4, 5...")
    insert_md_chapter(doc, THESIS_DIR / "chapter3_methodology.md",
                      "제 3 장  데이터셋 및 연구 방법",
                      "Dataset and Research Methodology")
    insert_md_chapter(doc, THESIS_DIR / "chapter4_experiments.md",
                      "제 4 장  실 험  결 과  및  분 석",
                      "Experimental Results and Analysis")
    insert_md_chapter(doc, THESIS_DIR / "chapter5_conclusion.md",
                      "제 5 장  결 론  및  향 후  연 구  방 향",
                      "Conclusion and Future Work")

    # ---- Back matter ----
    print("[9/9] References + English ABSTRACT...")
    build_references(doc)
    build_english_abstract(doc)

    # ---- Save ----
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"\n✓ Thesis written to: {OUTPUT_PATH}")
    print(f"  Open in Microsoft Word and verify formatting.")
    print(f"  Expected length: ~80-100 pages with figures embedded later.")


if __name__ == "__main__":
    main()
