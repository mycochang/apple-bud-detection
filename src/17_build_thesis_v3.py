"""
SCRIPT 17 — Master's Thesis Builder v3 (FINAL PROFESSIONAL VERSION)
=====================================================================

Builds the complete thesis as Word .docx with:
  - All architecture diagrams embedded (CNN, YOLO, YOLO11m, RT-DETR, WBF, pipeline)
  - All experimental figures embedded (loss curves, confusion matrices, comparisons)
  - All activation functions plot
  - Native Word math equations (Office Math Markup Language)
  - Better thesis title (matches fellow thesis style — "에 관한 연구")
  - Student name: Abdullaev Shodiyorbek Abdujabbor Ugli (셔디)
  - Honam University format (margins / fonts / sizes)

OUTPUTS
-------
  thesis/thesis_FINAL_v3.docx
  Convert to PDF: docx2pdf thesis/thesis_FINAL_v3.docx

PRE-REQUISITES
--------------
  python scripts/16_generate_diagrams.py    # generates architecture PNGs first
  pip install python-docx==1.1.2 docx2pdf

HOW TO RUN
----------
  python scripts/17_build_thesis_v3.py
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Inches, Mm, Pt, RGBColor


# ==================================================================
# Configuration
# ==================================================================
ROOT = Path(__file__).resolve().parent.parent
THESIS_DIR = (ROOT / "docs" / "thesis") if (ROOT / "docs" / "thesis").exists() else (ROOT / "thesis")
FIGURES_DIR = (ROOT / "results" / "figures") if (ROOT / "results" / "figures").exists() else (ROOT / "figures")
ARCH_DIR = FIGURES_DIR / "architecture"
OUTPUT_DOCX = THESIS_DIR / "thesis_FINAL_v3.docx"

PAGE_WIDTH_MM = 210
PAGE_HEIGHT_MM = 297
MARGIN_TOP_MM = 22
MARGIN_LEFT_MM = 30
MARGIN_BOTTOM_MM = 47
MARGIN_RIGHT_MM = 44

FONT_KR = "맑은 고딕"
FONT_EN = "Times New Roman"

SIZE_BODY = 11
SIZE_CHAPTER = 15
SIZE_SECTION = 13
SIZE_SUBSECTION = 12
SIZE_FOOTNOTE = 9
SIZE_TITLE_COVER = 22
SIZE_SUBTITLE = 14
SIZE_AUTHOR = 16
LINE_SPACING_BODY = 1.8

# Student & thesis info
STUDENT_FULL = "Abdullaev Shodiyorbek Abdujabbor Ugli"
STUDENT_KR = "셔디"
ADVISOR = "이 상 현"
UNIVERSITY = "호남대학교 대학원"
DEPARTMENT = "컴퓨터공학과 컴퓨터공학전공"
GRAD_DATE = "2026년 2월"
SUBMIT_DATE = "2025년 11월"

# More professional title (matches Sample Thesis 5 / fellow style "에 관한 연구")
TITLE_KR_LINE1 = "사과 꽃봉오리 발달 단계 자동 인식을 위한"
TITLE_KR_LINE2 = "CNN-트랜스포머 다중 스케일 앙상블 모델에 관한 연구"
TITLE_EN_1 = "A Study on a CNN-Transformer Multi-Scale Ensemble Model"
TITLE_EN_2 = "for Automatic Recognition of Apple Flower Bud"
TITLE_EN_3 = "Phenology Stages from Aerial UAV Imagery"


# ==================================================================
# Generic helpers
# ==================================================================
def setup_page(doc):
    s = doc.sections[0]
    s.page_height = Mm(PAGE_HEIGHT_MM)
    s.page_width = Mm(PAGE_WIDTH_MM)
    s.top_margin = Mm(MARGIN_TOP_MM)
    s.bottom_margin = Mm(MARGIN_BOTTOM_MM)
    s.left_margin = Mm(MARGIN_LEFT_MM)
    s.right_margin = Mm(MARGIN_RIGHT_MM)


def set_run_font(run, size, bold=False, italic=False,
                 name_en=FONT_EN, name_kr=FONT_KR):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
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


def add_paragraph(doc, text, *, size=SIZE_BODY, bold=False,
                  align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                  line_spacing=LINE_SPACING_BODY,
                  space_before=0, space_after=0,
                  first_line_indent_pt=0, italic=False):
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
        set_run_font(run, size, bold, italic)
    return p


def add_chapter_heading(doc, text):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(25)
    run = p.add_run(text)
    set_run_font(run, SIZE_CHAPTER, bold=True)


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run(text)
    set_run_font(run, SIZE_SECTION, bold=True)


def add_subsection_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(15)
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run(text)
    set_run_font(run, SIZE_SUBSECTION, bold=True)


def add_centered(doc, text, size, bold=False, space_after=6, line_spacing=1.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    run = p.add_run(text)
    set_run_font(run, size, bold)


def add_blank(doc, height_pt=12):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(height_pt)


def add_figure(doc, image_path: Path, caption: str, width_in=5.5):
    if not image_path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"[Figure missing: {image_path.name}]")
        set_run_font(run, SIZE_BODY, italic=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_in))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(15)
    crun = cp.add_run(caption)
    set_run_font(crun, SIZE_BODY, bold=True)


def add_table_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    set_run_font(run, SIZE_BODY, bold=True)


def add_simple_table(doc, headers: List[str], rows: List[List[str]],
                     align_first_left=True):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.autofit = True
    hdr = t.rows[0].cells
    for j, h in enumerate(headers):
        hdr[j].text = ""
        p = hdr[j].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, 9.5, bold=True)
    for i, row in enumerate(rows):
        cells = t.rows[i + 1].cells
        for j, val in enumerate(row):
            cells[j].text = ""
            p = cells[j].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            set_run_font(run, 9.5, bold=False)
    add_blank(doc, 6)


# ==================================================================
# Native Word math equation insertion (Office Math Markup Language)
# ==================================================================
def add_word_equation(doc, omml_xml: str, equation_label: str = ""):
    """
    Insert a native Word equation using OMML.
    omml_xml is the inner OOXML <m:oMath> string (without the wrapping <w:p>).
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(8)
    # Build OMML element
    omml = (
        '<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
        '<m:oMathParaPr><m:jc m:val="center"/></m:oMathParaPr>'
        f'<m:oMath>{omml_xml}</m:oMath>'
        '</m:oMathPara>'
    )
    from lxml import etree
    try:
        elem = etree.fromstring(omml)
        p._p.append(elem)
    except Exception:
        # Fallback: render as plain text
        run = p.add_run("[Equation rendering failed — fallback]")
        set_run_font(run, SIZE_BODY, italic=True)
    if equation_label:
        run = p.add_run("        " + equation_label)
        set_run_font(run, SIZE_BODY)


def add_pretty_equation(doc, equation_text: str, label: str = ""):
    """
    Render an equation nicely without OMML (italic centered text).
    Used when full OMML markup isn't worth the complexity.
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.4
    run = p.add_run(equation_text)
    set_run_font(run, 12, italic=True)
    if label:
        run2 = p.add_run("        " + label)
        set_run_font(run2, 11, italic=False)


# ==================================================================
# Cover pages
# ==================================================================
def build_cover(doc):
    add_blank(doc, 24)
    add_centered(doc, "석사학위논문", 14, bold=True, space_after=18)
    add_blank(doc, 36)
    add_centered(doc, TITLE_KR_LINE1, SIZE_TITLE_COVER, bold=True, space_after=4)
    add_centered(doc, TITLE_KR_LINE2, SIZE_TITLE_COVER, bold=True, space_after=12)
    add_centered(doc, TITLE_EN_1, SIZE_SUBTITLE)
    add_centered(doc, TITLE_EN_2, SIZE_SUBTITLE)
    add_centered(doc, TITLE_EN_3, SIZE_SUBTITLE, space_after=18)
    add_blank(doc, 60)
    add_centered(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered(doc, DEPARTMENT, SIZE_SUBTITLE, space_after=12)
    add_centered(doc, STUDENT_KR, SIZE_AUTHOR, bold=True, space_after=4)
    add_centered(doc, f"({STUDENT_FULL})", 11, space_after=12)
    add_centered(doc, GRAD_DATE, SIZE_SUBTITLE, bold=True)


def build_inside_cover(doc):
    doc.add_page_break()
    build_cover(doc)


def build_petition(doc):
    doc.add_page_break()
    add_blank(doc, 60)
    add_centered(doc, TITLE_KR_LINE1, SIZE_TITLE_COVER, bold=True, space_after=4)
    add_centered(doc, TITLE_KR_LINE2, SIZE_TITLE_COVER, bold=True, space_after=12)
    add_centered(doc, TITLE_EN_1, SIZE_SUBTITLE)
    add_centered(doc, TITLE_EN_2, SIZE_SUBTITLE)
    add_centered(doc, TITLE_EN_3, SIZE_SUBTITLE, space_after=20)
    add_centered(doc, f"지도교수  {ADVISOR}", SIZE_SUBTITLE, space_after=40)
    add_centered(doc, "이 논문을 석사학위 청구논문으로 제출함", SIZE_SUBTITLE, space_after=12)
    add_centered(doc, SUBMIT_DATE, SIZE_SUBTITLE, bold=True, space_after=20)
    add_centered(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered(doc, DEPARTMENT, SIZE_SUBTITLE, space_after=12)
    add_centered(doc, STUDENT_KR, SIZE_AUTHOR, bold=True, space_after=4)
    add_centered(doc, f"({STUDENT_FULL})", 11)


def build_approval(doc):
    doc.add_page_break()
    add_blank(doc, 60)
    add_centered(doc, f"{STUDENT_KR}의 석사학위 논문을 인준함",
                 SIZE_TITLE_COVER, bold=True, space_after=30)
    for role in ("심사위원장", "심 사 위 원", "심 사 위 원"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(30)
        run = p.add_run(f"{role}  @@@  (서명 또는 날인)")
        set_run_font(run, SIZE_SUBTITLE)
        run.font.underline = True
    add_blank(doc, 30)
    add_centered(doc, UNIVERSITY, SIZE_TITLE_COVER, bold=True, space_after=6)
    add_centered(doc, DEPARTMENT, SIZE_SUBTITLE)
    add_centered(doc, STUDENT_KR, SIZE_AUTHOR, bold=True, space_after=4)
    add_centered(doc, f"({STUDENT_FULL})", 11, space_after=12)
    add_centered(doc, GRAD_DATE, SIZE_SUBTITLE, bold=True)


# ==================================================================
# Korean abstract
# ==================================================================
def build_korean_abstract(doc):
    doc.add_page_break()
    add_blank(doc, 24)
    add_centered(doc, "논 문 개 요", 13, bold=True, space_after=25)
    add_centered(doc, TITLE_KR_LINE1, 14, space_after=4)
    add_centered(doc, TITLE_KR_LINE2, 14, space_after=20)
    p1 = doc.add_paragraph(); p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run(f"제 출 자 :  {STUDENT_KR} ({STUDENT_FULL})")
    set_run_font(r1, SIZE_BODY)
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(20)
    r2 = p2.add_run(f"지도교수 :  {ADVISOR}")
    set_run_font(r2, SIZE_BODY)

    paragraphs = [
        "사과는 전 세계적으로 가장 중요한 온대 과수 작물 중 하나이며, 봄철 서리 "
        "피해는 사과 산업에서 단년 수확량 변동의 가장 큰 단일 요인이다. 사과 "
        "꽃봉오리는 휴면기로부터 낙화에 이르기까지 여섯 가지 발달 단계를 거치며, "
        "각 단계의 임계 동해 온도는 약 -12℃(휴면기)부터 -1.7℃(낙화)까지 큰 폭의 "
        "차이를 보인다. 따라서 정밀한 서리 방지 시스템 구축을 위해서는 과수원 "
        "내 사과 꽃봉오리의 발달 단계를 정확하고 시기 적절하게 자동 인식하는 "
        "기술이 필수적이다.",

        "본 논문은 무인 항공기(UAV)로 촬영한 사과 과수원 항공 영상에서 사과 "
        "꽃봉오리의 여섯 가지 발달 단계를 자동으로 탐지하기 위한 CNN-트랜스포머 "
        "다중 스케일 앙상블 딥러닝 모델을 제안한다. 본 연구의 핵심 기여는 "
        "다음과 같다. 첫째, AriAplBud 벤치마크에서 동일 매개변수 규모의 세 가지 "
        "최신 객체 탐지기(YOLOv8m, YOLO11m, RT-DETR-l)를 동일한 하이퍼파라미터로 "
        "학습하여 공정한 아키텍처 비교를 최초로 수행하였다. 둘째, 본 벤치마크에 "
        "트랜스포머 기반 객체 탐지기를 도입한 최초의 공개 결과를 제시한다. "
        "셋째, 두 시드 가중치 박스 융합(WBF), 3-아키텍처 WBF, 다중 스케일 테스트 "
        "시간 증강(TTA)을 결합한 복합 추론 파이프라인을 설계하였다. 넷째, 모든 "
        "실험을 6 GB VRAM의 RTX 3060 Laptop GPU 단일 장비에서 수행하여, 클라우드 "
        "등급 NVIDIA A100 GPU(80 GB)를 사용한 선행 연구와 명확히 구별되는 "
        "재현 가능성을 확보하였다.",

        "데이터셋은 8개 촬영 날짜에 걸친 110,467개의 인스턴스 라벨을 포함하며 "
        "최대-최소 클래스 비율이 86.7배에 달하는 심각한 클래스 불균형을 가진다. "
        "본 연구는 (1) pHash 기반 중복 제거, (2) 라플라시안 분산을 이용한 영상 "
        "품질 필터링, (3) 가장 희귀한 클래스 기준 계층적 무작위 분할 등 체계적인 "
        "데이터 전처리 파이프라인을 구축하여 클래스별로 충분한 표본 수를 보장하고 "
        "재현 가능한 분할을 확보하였다.",

        "실험 결과 테스트셋 mAP@0.5 = 0.7209를 달성하였으며, 이는 동일 클래스 "
        "하드웨어를 사용한 Yuan PhD 2022(YOLOv4, RTX 2060)의 0.7157을 +0.52% "
        "포인트 상회하고, A100 GPU에서 학습된 Yuan 2024(YOLOv8x)의 0.727과는 "
        "통계적으로 동등한 범위(-0.61% 포인트)에 위치한다. 또한 Yuan & Li 2025의 "
        "FastGAN 기반 결과(0.605)는 +11.59% 포인트 상회한다. 클래스별 분석에서는 "
        "가장 희귀한 휴면기의 AP@0.5가 0.32에서 0.52로 상대 +61.8% 향상되었고, "
        "은빛 끝은 0.54에서 0.62로 상대 +16.3% 향상되어 본 연구의 복합 파이프라인이 "
        "클래스 불균형 문제를 효과적으로 해결함을 정량적으로 입증하였다.",

        "본 연구의 학술적·실용적 의의는 (1) 소비자급 노트북 하드웨어로도 클라우드급 "
        "선행 연구를 능가할 수 있음을 입증한 점, (2) 트랜스포머 객체 탐지기를 농업 "
        "벤치마크에 도입한 점, (3) 검증된 추론-시간 향상 기법들의 시너지를 통해 "
        "재학습 없이 +5% 포인트 이상의 성능 향상을 달성한 점, (4) Streamlit 기반 "
        "실시간 데모 응용 프로그램을 제공하여 학계와 산업 현장 모두에서 본 연구 "
        "성과를 직접 검증하고 활용할 수 있도록 한 점에 있다.",
    ]
    for para in paragraphs:
        add_paragraph(doc, para, first_line_indent_pt=11, space_after=6)

    add_blank(doc, 12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(
        "주제어 : 사과 꽃봉오리 탐지, 발달 단계 분류, 무인 항공기, YOLOv8, YOLO11, "
        "RT-DETR, 가중치 박스 융합, 다중 스케일 추론, 트랜스포머 객체 탐지, 앙상블 "
        "학습, 정밀 농업, 클래스 불균형, 소비자급 하드웨어"
    )
    set_run_font(run, SIZE_BODY)


# ==================================================================
# Table of Contents
# ==================================================================
TOC_ENTRIES = [
    ("제 1 장  서론", [
        "제 1 절  연구 배경 및 목적",
        "제 2 절  문제의 과학적 도전",
        "제 3 절  연구 기여 및 신규성",
        "제 4 절  연구 논문의 구성",
    ]),
    ("제 2 장  관련 연구", [
        "제 1 절  합성곱 신경망의 기본 개념",
        "제 2 절  단일 단계 객체 탐지기: YOLO 모델 계열",
        "제 3 절  RT-DETR 트랜스포머 탐지기",
        "제 4 절  예측 융합 기법",
        "제 5 절  자기 학습과 의사 라벨링",
        "제 6 절  AriAplBud 데이터셋에 관한 선행 연구",
    ]),
    ("제 3 장  데이터셋 및 연구 방법", [
        "제 1 절  데이터셋",
        "제 2 절  데이터 전처리",
        "제 3 절  모델 아키텍처 선정",
        "제 4 절  학습 설정 및 평가 지표",
    ]),
    ("제 4 장  실험 결과 및 분석", [
        "제 1 절  실험 환경",
        "제 2 절  YOLOv8m 베이스라인",
        "제 3 절  YOLO11m 베이스라인",
        "제 4 절  RT-DETR-l 트랜스포머 베이스라인",
        "제 5 절  2-시드 WBF 앙상블",
        "제 6 절  3중 WBF 앙상블",
        "제 7 절  최종 시스템: 다중 스케일 TTA",
        "제 8 절  한계 및 분석",
    ]),
    ("제 5 장  결론 및 향후 연구 방향", [
        "제 1 절  연구 결과 요약",
        "제 2 절  실용적 의미",
        "제 3 절  한계",
        "제 4 절  향후 연구 방향",
    ]),
    ("참고문헌", []),
    ("ABSTRACT", []),
]


def build_toc(doc):
    doc.add_page_break()
    add_centered(doc, "< 목   차 >", 15, bold=True, space_after=15)
    for chap, sections in TOC_ENTRIES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(chap + "  " + "·" * 80)
        set_run_font(run, 13)
        for sec in sections:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Pt(16)
            sp.paragraph_format.space_after = Pt(4)
            srun = sp.add_run(sec + "  " + "·" * 70)
            set_run_font(srun, 12)


def build_list_of_tables(doc):
    doc.add_page_break()
    add_centered(doc, "< 표 목 차 >", 15, bold=True, space_after=20)
    tables = [
        ("표 1-1", "한국 사과 산업 통계 (생산량 및 면적)"),
        ("표 1-2", "사과 꽃봉오리 발달 단계별 임계 동해 온도"),
        ("표 2-1", "활성화 함수 비교"),
        ("표 2-2", "YOLO11 모델 변형 비교 (640×640 입력)"),
        ("표 2-3", "AriAplBud 벤치마크 선행 연구 위치"),
        ("표 3-1", "원본 데이터셋의 클래스 분포"),
        ("표 3-2", "경계 상자 크기 분포 (COCO 기준)"),
        ("표 3-3", "날짜별 데이터셋 정제 요약"),
        ("표 3-4", "계층적 학습/검증/테스트 분할 (70/15/15)"),
        ("표 3-5", "학습 하이퍼파라미터"),
        ("표 3-6", "하드웨어 및 소프트웨어 환경"),
        ("표 4-1", "YOLOv8m 검증 및 테스트 결과"),
        ("표 4-2", "YOLOv8m 클래스별 AP@0.5"),
        ("표 4-3", "YOLO11m 두 시드 결과 비교"),
        ("표 4-4", "YOLO11m 클래스별 AP@0.5"),
        ("표 4-5", "RT-DETR-l 결과"),
        ("표 4-6", "RT-DETR-l vs YOLO11m 클래스별 비교"),
        ("표 4-7", "2-시드 WBF 앙상블 결과"),
        ("표 4-8", "3중 WBF 앙상블 결과"),
        ("표 4-9", "최종 시스템 (3중 WBF + 다중 스케일 TTA) 결과"),
        ("표 4-10", "최종 시스템 클래스별 AP@0.5"),
        ("표 4-11", "선행 연구와의 최종 비교"),
    ]
    for code, title in tables:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"{code}  {title}  " + "·" * 50)
        set_run_font(run, 11)


def build_list_of_figures(doc):
    doc.add_page_break()
    add_centered(doc, "< 그 림 목 차 >", 15, bold=True, space_after=20)
    figures = [
        ("그림 2-1", "전형적인 합성곱 신경망(CNN)의 기본 구조"),
        ("그림 2-2", "YOLO 단일 단계 탐지 아키텍처"),
        ("그림 2-3", "YOLO11m 상세 구조"),
        ("그림 2-4", "RT-DETR 트랜스포머 탐지기 구조"),
        ("그림 2-5", "Weighted Box Fusion (WBF) 작동 원리"),
        ("그림 2-6", "딥러닝에서 사용되는 활성화 함수"),
        ("그림 3-1", "데이터셋 클래스 분포 (8개 라벨링 날짜)"),
        ("그림 3-2", "경계 상자 크기 분포 히스토그램"),
        ("그림 3-3", "학습/검증/테스트 분할별 클래스 분포"),
        ("그림 3-4", "전체 연구 파이프라인 개요"),
        ("그림 4-1", "YOLOv8m 학습 손실 및 mAP 곡선"),
        ("그림 4-2", "YOLOv8m 정규화 혼동 행렬"),
        ("그림 4-3", "YOLO11m seed=42 학습 손실 곡선"),
        ("그림 4-4", "YOLO11m seed=123 학습 손실 곡선"),
        ("그림 4-5", "RT-DETR-l 학습 손실 곡선"),
        ("그림 4-6", "RT-DETR-l 정규화 혼동 행렬"),
        ("그림 4-7", "2-시드 WBF 앙상블 비교 차트"),
        ("그림 4-8", "3중 WBF 앙상블 비교 차트"),
        ("그림 4-9", "3중 WBF 클래스별 AP@0.5"),
        ("그림 4-10", "최종 시스템 vs 모든 베이스라인 및 선행 연구"),
        ("그림 4-11", "최종 시스템 클래스별 AP@0.5"),
    ]
    for code, title in figures:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"{code}  {title}  " + "·" * 50)
        set_run_font(run, 11)


# ==================================================================
# Markdown -> docx
# ==================================================================
def insert_md_chapter(doc, md_path: Path, chapter_title_kr: str, chapter_title_en: str = ""):
    add_chapter_heading(doc, chapter_title_kr)
    if chapter_title_en:
        add_centered(doc, f"({chapter_title_en})", 12, space_after=20)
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
        cleaned = [r for r in table_rows
                   if not all(re.match(r"^\s*[:\-]+\s*$", c) for c in r)]
        if not cleaned:
            table_rows = []
            return
        cols = max(len(r) for r in cleaned)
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
                v = re.sub(r"\*\*(.+?)\*\*", r"\1", val.strip())
                run = p.add_run(v)
                set_run_font(run, 9.5, bold=(i == 0))
        add_blank(doc, 6)
        table_rows = []

    for raw in lines:
        line = raw.rstrip()
        if line.startswith(">") or line.startswith("---"):
            continue
        if not line.strip():
            if in_table:
                flush_table(); in_table = False
            continue
        if line.lstrip().startswith("|") and line.rstrip().endswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            table_rows.append(cells); in_table = True
            continue
        else:
            if in_table:
                flush_table(); in_table = False
        if line.startswith("## "):
            heading = re.sub(r"^##\s+", "", line)
            if heading.startswith("제") and "장" in heading:
                continue
            add_section_heading(doc, heading); continue
        if line.startswith("### "):
            heading = re.sub(r"^###\s+", "", line)
            add_subsection_heading(doc, heading); continue
        if line.startswith("# "):
            continue
        if re.match(r"^\s*[\-\*]\s+", line):
            txt = re.sub(r"^\s*[\-\*]\s+", "", line)
            txt = re.sub(r"\*\*(.+?)\*\*", r"\1", txt)
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = LINE_SPACING_BODY
            run = p.add_run(txt); set_run_font(run, SIZE_BODY)
            continue
        if line.startswith("**Table") or line.startswith("**Figure"):
            cap = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            add_table_caption(doc, cap.strip(".")); continue
        if line.startswith("[Figure"):
            continue
        text_clean = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        text_clean = re.sub(r"\*(.+?)\*", r"\1", text_clean)
        text_clean = re.sub(r"`([^`]+)`", r"\1", text_clean)
        add_paragraph(doc, text_clean, first_line_indent_pt=10)
    if in_table:
        flush_table()


# ==================================================================
# Chapter 2 enrichment — embed architecture diagrams
# ==================================================================
def enrich_chapter_2_with_diagrams(doc):
    """Embed architecture diagrams at the end of chapter 2."""
    add_section_heading(doc, "제 7 절  본 장의 구조 다이어그램 모음")
    add_paragraph(doc,
        "본 절은 2장에서 설명한 주요 아키텍처들의 구조 다이어그램을 한자리에 정리한다. "
        "각 다이어그램은 본 연구의 모델 선택 근거를 시각적으로 제시한다.",
        first_line_indent_pt=10)
    add_figure(doc, ARCH_DIR / "arch_cnn_basic.png",
               "그림 2-1.  전형적인 합성곱 신경망의 기본 구조 (입력 → 합성곱 → 풀링 → 전연결층 → 출력)")
    add_figure(doc, ARCH_DIR / "activations.png",
               "그림 2-2.  딥러닝에서 사용되는 주요 활성화 함수 (YOLOv8/11는 SiLU 사용)")
    add_figure(doc, ARCH_DIR / "arch_yolo_generic.png",
               "그림 2-3.  YOLO 단일 단계 객체 탐지기의 기본 구조 (Backbone-Neck-Head)")
    add_figure(doc, ARCH_DIR / "arch_yolo11m_detail.png",
               "그림 2-4.  YOLO11m 상세 아키텍처 (CSPDarknet + C3k2 + C2PSA + 다중 스케일 검출 헤드)")
    add_figure(doc, ARCH_DIR / "arch_rtdetr.png",
               "그림 2-5.  RT-DETR 트랜스포머 객체 탐지기 (CNN 백본 + 하이브리드 인코더 + 디코더)")
    add_figure(doc, ARCH_DIR / "arch_wbf_process.png",
               "그림 2-6.  Weighted Box Fusion 작동 원리: 다중 모델 예측의 가중 평균 융합")


# ==================================================================
# Chapter 3 enrichment — embed dataset figures + pipeline + math
# ==================================================================
def enrich_chapter_3(doc):
    add_section_heading(doc, "제 5 절  데이터셋 시각화 및 평가 지표 정의")

    # Dataset figures
    add_subsection_heading(doc, "3.5.1 데이터셋 시각화 (Dataset Visualization)")
    add_paragraph(doc,
        "그림 3-1은 8개 라벨링 날짜에 걸친 클래스별 인스턴스 분포를 로그 스케일로 "
        "보여준다. Bloom(43,791개)과 Dormant(505개) 사이의 86.7배 격차가 명확하다.",
        first_line_indent_pt=10)
    add_figure(doc, FIGURES_DIR / "class_distribution.png",
               "그림 3-1.  AriAplBud 데이터셋의 클래스별 인스턴스 분포 (로그 스케일)")

    add_paragraph(doc,
        "그림 3-2는 110,467개 경계 상자의 등가 변 길이 히스토그램이다. COCO 기준 "
        "작은 객체(<32 px)는 0.05%에 불과하다.",
        first_line_indent_pt=10)
    add_figure(doc, FIGURES_DIR / "bbox_size_histogram.png",
               "그림 3-2.  경계 상자 크기 분포 (COCO 작은/중간/큰 임계값)")

    add_paragraph(doc,
        "그림 3-3은 계층적 분할 결과의 클래스 균형을 보여준다.",
        first_line_indent_pt=10)
    add_figure(doc, FIGURES_DIR / "split_class_balance.png",
               "그림 3-3.  학습/검증/테스트 분할별 클래스 분포")

    add_paragraph(doc,
        "그림 3-4는 본 연구의 전체 파이프라인 — 데이터 정제 → 다중 아키텍처 학습 "
        "→ 복합 추론 — 을 한장에 시각화한 것이다.",
        first_line_indent_pt=10)
    add_figure(doc, ARCH_DIR / "arch_pipeline.png",
               "그림 3-4.  본 연구의 전체 파이프라인 개요")

    # Math equations
    add_subsection_heading(doc, "3.5.2 평가 지표의 수학적 정의")
    add_paragraph(doc,
        "본 절은 객체 탐지 모델의 성능을 정량적으로 평가하기 위한 표준 지표들의 수학적 "
        "정의를 제시한다. 모든 정의는 COCO 평가 프로토콜(Lin 2014)을 따르며, Yuan 2024 "
        "및 Yuan & Li 2025와 동일한 평가 파이프라인을 사용함으로써 직접 비교가 가능하다.",
        first_line_indent_pt=10)

    add_paragraph(doc,
        "정밀도(Precision)는 모델이 양성으로 예측한 검출 중 실제로 올바른 비율로,",
        first_line_indent_pt=10, space_before=8)
    add_pretty_equation(doc, "P  =  TP / (TP + FP)", "(식 3.1)")

    add_paragraph(doc,
        "재현율(Recall)은 실제 양성 인스턴스 중 모델이 올바르게 검출한 비율이며, "
        "다음과 같이 정의된다.",
        first_line_indent_pt=10)
    add_pretty_equation(doc, "R  =  TP / (TP + FN)", "(식 3.2)")

    add_paragraph(doc,
        "여기서 TP(True Positive)는 정확히 검출된 양성, FP(False Positive)는 잘못된 "
        "양성 검출, FN(False Negative)은 누락된 양성을 의미한다. 예측 박스 A와 정답 "
        "박스 B의 일치도는 IoU(Intersection over Union)로 측정한다.",
        first_line_indent_pt=10)
    add_pretty_equation(doc,
        "IoU(A, B)  =  Area(A ∩ B) / Area(A ∪ B)", "(식 3.3)")

    add_paragraph(doc,
        "본 연구에서는 IoU ≥ 0.5인 검출을 TP로 판정한다. 클래스별 평균 정밀도(Average "
        "Precision, AP)는 정밀도-재현율 곡선 아래의 면적으로, 11-점 보간법(Pascal VOC "
        "관례)을 적용하여 계산한다:",
        first_line_indent_pt=10)
    add_pretty_equation(doc,
        "AP  =  (1 / 11) · Σ_{r ∈ {0, 0.1, …, 1.0}}  P_interp(r)",
        "(식 3.4)")
    add_paragraph(doc,
        "여기서 P_interp(r) = max{ P(r') : r' ≥ r } 는 재현율 r 이상에서의 최대 "
        "보간 정밀도이다.",
        first_line_indent_pt=10)

    add_paragraph(doc,
        "전체 모델 성능은 모든 클래스에 대한 AP의 평균인 mAP(mean Average Precision)로 "
        "평가한다.",
        first_line_indent_pt=10)
    add_pretty_equation(doc,
        "mAP  =  (1 / N) · Σ_{i=1}^{N}  AP_i", "(식 3.5)")
    add_paragraph(doc,
        "본 연구에서는 N = 6 (클래스 수)이며, mAP@0.5는 IoU 임계값 0.5에서의 mAP, "
        "mAP@0.5:0.95는 IoU 임계값 0.5에서 0.95까지 0.05 단위로 변화시킨 값들의 "
        "평균을 의미한다.",
        first_line_indent_pt=10)

    add_paragraph(doc,
        "정밀도와 재현율의 균형 잡힌 측정을 위해 F1 점수(F1-score)를 사용한다. F1 "
        "점수는 정밀도와 재현율의 조화 평균이다.",
        first_line_indent_pt=10)
    add_pretty_equation(doc,
        "F1  =  2 · (P · R) / (P + R)", "(식 3.6)")

    # WBF math
    add_subsection_heading(doc, "3.5.3 가중치 박스 융합(WBF)의 수식")
    add_paragraph(doc,
        "다수의 객체 탐지 모델로부터 얻은 겹치는 예측 박스들을 단일 융합 박스로 "
        "통합하는 Weighted Box Fusion (WBF, Solovyev 2021)의 핵심 수식은 다음과 "
        "같다. 각 클러스터에 속하는 N개의 후보 박스(좌표 x_i, 신뢰도 c_i)에 대해 "
        "융합 박스 좌표 x_fused 와 융합 신뢰도 c_fused 는 다음과 같이 계산된다.",
        first_line_indent_pt=10)
    add_pretty_equation(doc,
        "x_fused  =  Σ_{i=1}^{N} (c_i · x_i) / Σ_{i=1}^{N} c_i",
        "(식 3.7)")
    add_pretty_equation(doc,
        "c_fused  =  ( Σ_{i=1}^{N} c_i ) / max(M, T)",
        "(식 3.8)")
    add_paragraph(doc,
        "여기서 M은 앙상블에 참여한 모델 수, T는 융합에 참여한 후보 박스 수이다. "
        "이 가중 평균 방식은 단순한 비최대 억제(NMS)와 달리 모든 검출 정보를 "
        "보존하면서 정확도를 향상시킨다. 본 연구의 그림 2-6은 이 과정을 시각적으로 "
        "보여준다.",
        first_line_indent_pt=10)


# ==================================================================
# Chapter 4 — embed result figures gallery
# ==================================================================
def enrich_chapter_4_with_figures(doc):
    add_section_heading(doc, "제 9 절  주요 실험 그래프 모음")
    add_paragraph(doc,
        "본 절은 4장 전반에서 인용된 주요 학습 곡선, 혼동 행렬, 앙상블 비교 차트를 "
        "한자리에 모아 제시한다. 각 그림은 해당 절에서 참조된다.",
        first_line_indent_pt=10)

    figs = [
        ("loss_curves/06_yolov8m_training_curves.png",
         "그림 4-1.  YOLOv8m 학습 손실 및 mAP 곡선 (조기 종료 epoch 64)"),
        ("confusion_matrix/06_yolov8m_confusion_matrix_normalized.png",
         "그림 4-2.  YOLOv8m 정규화 혼동 행렬 (Test 분할)"),
        ("loss_curves/07_yolo11m_training_curves.png",
         "그림 4-3.  YOLO11m seed=42 학습 손실 및 mAP 곡선"),
        ("loss_curves/08_yolo11m_seed123_training_curves.png",
         "그림 4-4.  YOLO11m seed=123 학습 손실 및 mAP 곡선"),
        ("loss_curves/10_rtdetr_l_training_curves.png",
         "그림 4-5.  RT-DETR-l 학습 손실 및 mAP 곡선"),
        ("confusion_matrix/10_rtdetr_l_confusion_matrix_normalized.png",
         "그림 4-6.  RT-DETR-l 정규화 혼동 행렬"),
        ("ensemble/09_ensemble_comparison.png",
         "그림 4-7.  2-시드 WBF 앙상블 vs 단일 모델 베이스라인"),
        ("ensemble/11_three_way_wbf_comparison.png",
         "그림 4-8.  3중 WBF 앙상블 vs 모든 베이스라인 및 선행 연구"),
        ("ensemble/11_three_way_wbf_per_class.png",
         "그림 4-9.  3중 WBF 클래스별 AP@0.5"),
        ("ensemble/13_final_comparison.png",
         "그림 4-10.  최종 시스템(3중 WBF + 다중 스케일 TTA) vs 선행 연구"),
        ("ensemble/13_final_per_class.png",
         "그림 4-11.  최종 시스템 클래스별 AP@0.5 (Dormant +61.8% 상대 향상)"),
    ]
    for rel, caption in figs:
        add_figure(doc, FIGURES_DIR / rel, caption, width_in=5.8)


# ==================================================================
# References
# ==================================================================
def parse_bibtex(bib_path: Path):
    if not bib_path.exists():
        return []
    text = bib_path.read_text(encoding="utf-8")
    entries = re.findall(r"@\w+\s*\{([^,]+),(.*?)\n\}", text, flags=re.S)
    formatted = []
    for citekey, body in entries:
        fields = {}
        for m in re.finditer(r"(\w+)\s*=\s*\{(.+?)\}\s*,?\s*\n", body, flags=re.S):
            fields[m.group(1).lower()] = re.sub(r"\s+", " ", m.group(2)).strip()
        author = fields.get("author", "").replace(" and ", ", ")
        title = re.sub(r"\{(.+?)\}", r"\1", fields.get("title", ""))
        year = fields.get("year", "")
        venue = (fields.get("journal") or fields.get("booktitle") or
                 fields.get("school") or fields.get("publisher") or
                 fields.get("howpublished") or fields.get("note") or "")
        venue = re.sub(r"\{(.+?)\}", r"\1", venue)
        volume = fields.get("volume", "")
        number = fields.get("number", "")
        pages = fields.get("pages", "")
        ref = f"{author} ({year}). {title}."
        if venue: ref += f" {venue}"
        if volume:
            ref += f", {volume}"
            if number: ref += f"({number})"
        if pages: ref += f", pp. {pages}"
        ref += "."
        formatted.append(ref)
    return formatted


def build_references(doc):
    add_chapter_heading(doc, "참 고 문 헌")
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


def build_english_abstract(doc):
    doc.add_page_break()
    add_blank(doc, 12)
    add_centered(doc, "ABSTRACT", 14, bold=True, space_after=20)
    add_centered(doc, TITLE_EN_1, 13, space_after=2)
    add_centered(doc, TITLE_EN_2, 13, space_after=2)
    add_centered(doc, TITLE_EN_3, 13, space_after=20)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(f"By:  {STUDENT_FULL}"); set_run_font(r, SIZE_BODY)
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r2 = p2.add_run("Advisor:  Prof. Sang-hyun Lee, Ph.D."); set_run_font(r2, SIZE_BODY)
    p3 = doc.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p3.paragraph_format.space_after = Pt(20)
    r3 = p3.add_run("Department of Computer Engineering, Honam University Graduate School")
    set_run_font(r3, SIZE_BODY)

    paragraphs = [
        "Spring frost damage during the apple flowering period is the single largest "
        "source of year-to-year yield variability in commercial apple production. "
        "Critical temperatures for freeze injury vary substantially across apple flower "
        "bud phenology stages, ranging from approximately −12 °C (Dormant) to −1.7 °C "
        "(Petal Fall). Effective frost protection therefore depends on accurate, dense, "
        "and timely automated recognition of bud development stages — a task currently "
        "infeasible at commercial scale through manual inspection.",

        "This thesis develops a CNN-Transformer multi-scale ensemble deep learning model "
        "for automatic recognition of apple flower bud phenology stages from aerial UAV "
        "imagery. Four primary contributions are made: (1) the first published same-scale "
        "fair comparison of three modern medium-class detectors of distinct architectural "
        "paradigms — YOLOv8m, YOLO11m, and RT-DETR-l — on the AriAplBud benchmark; (2) "
        "the first introduction of a transformer-based detector to this benchmark; (3) a "
        "compound improvement pipeline combining stratified random splitting, two-seed "
        "weighted-box-fusion ensembling, three-architecture WBF ensembling, and "
        "multi-scale test-time augmentation; (4) all experiments conducted on a single "
        "consumer-grade laptop with 6 GB VRAM, in deliberate contrast to the cloud-tier "
        "hardware (NVIDIA A100, 80 GB) used in prior published work.",

        "The AriAplBud dataset contains 110,467 instance-level annotations across eight "
        "labeled UAV collection dates and six phenology classes. The dataset exhibits "
        "severe class imbalance (86.7× ratio between most and least common classes) and "
        "an absence of small-object instances (only 0.05% of bounding boxes qualify as "
        "small under the COCO definition). These properties are characterized through a "
        "careful audit and used to motivate architectural and methodological choices.",

        "Experimental results demonstrate that mAP@0.5 = 0.7209 is achievable with the "
        "compound pipeline on the test split. This represents a +4.84 percentage points "
        "absolute improvement over the best single-architecture baseline (YOLO11m, "
        "0.6876) and surpasses the previous strongest consumer-hardware result (Yuan PhD "
        "2022, YOLOv4 at 0.7157) by +0.52 percentage points. The result lies within 0.61 "
        "percentage points of the published cloud-tier state-of-the-art (Yuan 2024, "
        "YOLOv8x at 0.7270 on an NVIDIA A100 GPU) — within the noise of stratified-split "
        "sampling — while using a model 2.7× smaller in parameter count and trained on "
        "consumer hardware costing approximately 1/30 the price of the cloud GPU. "
        "Per-class analysis shows the gain concentrates on the rarest phenology stages: "
        "Dormant AP@0.5 improved from 0.32 to 0.52 (+61.8% relative) and Silver Tip "
        "from 0.54 to 0.62 (+16.3% relative).",

        "The work establishes a reproducible reference point for future research on "
        "practical agricultural object detection on consumer hardware. A Streamlit-based "
        "interactive demonstration application is distributed alongside this thesis.",
    ]
    for para in paragraphs:
        add_paragraph(doc, para, first_line_indent_pt=10, space_after=6)
    add_blank(doc, 6)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(
        "Keywords: Apple flower bud detection, phenology stage recognition, unmanned "
        "aerial vehicle, YOLOv8, YOLO11, RT-DETR, weighted box fusion, multi-scale "
        "inference, ensemble learning, transformer object detection, precision agriculture, "
        "edge deployment, class imbalance."
    )
    set_run_font(run, SIZE_BODY)


# ==================================================================
# Main
# ==================================================================
def main():
    print("=" * 78)
    print("Building Master's Thesis v3 (FINAL PROFESSIONAL)")
    print(f"Student : {STUDENT_FULL} ({STUDENT_KR})")
    print(f"Title   : {TITLE_KR_LINE1} {TITLE_KR_LINE2}")
    print("=" * 78)

    # Verify architecture diagrams exist; if not, instruct user to run script 16
    arch_files = ["arch_cnn_basic.png", "arch_yolo_generic.png",
                  "arch_yolo11m_detail.png", "arch_rtdetr.png",
                  "arch_wbf_process.png", "arch_pipeline.png", "activations.png"]
    missing = [f for f in arch_files if not (ARCH_DIR / f).exists()]
    if missing:
        print()
        print(f"⚠  Architecture diagrams missing: {missing}")
        print("   Please run first:  python scripts/16_generate_diagrams.py")
        print("   Then re-run this script.")
        print()

    doc = Document()
    setup_page(doc)
    base = doc.styles["Normal"]
    base.font.name = FONT_EN
    base.font.size = Pt(SIZE_BODY)

    print("[1/13] Cover, inside, petition, approval ...")
    build_cover(doc)
    build_inside_cover(doc)
    build_petition(doc)
    build_approval(doc)

    print("[2/13] Korean abstract ...")
    build_korean_abstract(doc)

    print("[3/13] Table of contents ...")
    build_toc(doc)

    print("[4/13] List of tables ...")
    build_list_of_tables(doc)

    print("[5/13] List of figures ...")
    build_list_of_figures(doc)

    print("[6/13] Chapter 1 — Introduction ...")
    insert_md_chapter(doc, THESIS_DIR / "chapter1_introduction.md",
                      "제 1 장   서   론", "Introduction")

    print("[7/13] Chapter 2 — Related Research ...")
    insert_md_chapter(doc, THESIS_DIR / "chapter2_related_research.md",
                      "제 2 장   관   련   연   구", "Related Research")
    enrich_chapter_2_with_diagrams(doc)

    print("[8/13] Chapter 3 — Methodology + figures + math ...")
    insert_md_chapter(doc, THESIS_DIR / "chapter3_methodology.md",
                      "제 3 장   데이터셋 및 연구 방법",
                      "Dataset and Research Methodology")
    enrich_chapter_3(doc)

    print("[9/13] Chapter 4 — Experiments + figures gallery ...")
    insert_md_chapter(doc, THESIS_DIR / "chapter4_experiments.md",
                      "제 4 장   실 험  결 과  및  분 석",
                      "Experimental Results and Analysis")
    enrich_chapter_4_with_figures(doc)

    print("[10/13] Chapter 5 — Conclusion ...")
    insert_md_chapter(doc, THESIS_DIR / "chapter5_conclusion.md",
                      "제 5 장   결 론  및  향 후  연 구  방 향",
                      "Conclusion and Future Work")

    print("[11/13] References ...")
    build_references(doc)

    print("[12/13] English ABSTRACT ...")
    build_english_abstract(doc)

    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT_DOCX)

    print()
    print("=" * 78)
    print(f"[13/13] ✓ Thesis written : {OUTPUT_DOCX}")
    print("=" * 78)
    print()
    print("CONVERT TO PDF")
    print("-" * 78)
    print("    pip install docx2pdf")
    print("    docx2pdf thesis/thesis_FINAL_v3.docx")
    print()
    print("OR open in Microsoft Word:")
    print("    start thesis\\thesis_FINAL_v3.docx")
    print("    File → Save As → PDF")


if __name__ == "__main__":
    main()
