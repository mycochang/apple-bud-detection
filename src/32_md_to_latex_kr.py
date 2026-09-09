"""
SCRIPT 32 — Korean Markdown → LaTeX Converter
=============================================
Converts the five Korean chapter markdown files to LaTeX source files
in Thesis_LaTeX_KR/chapters/. Also generates appendix .tex files.

Output structure:
  Thesis_LaTeX_KR/chapters/chapter1.tex .. chapter5.tex
  Thesis_LaTeX_KR/backmatter/appendix_a.tex .. appendix_d.tex
  Thesis_LaTeX_KR/backmatter/abstract_en.tex
  Thesis_LaTeX_KR/references.bib

Compile with:
  cd Thesis_LaTeX_KR
  xelatex main
  bibtex main
  xelatex main
  xelatex main
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THESIS_DIR = (ROOT / "docs" / "thesis") if (ROOT / "docs" / "thesis").exists() else (ROOT / "thesis")
LATEX_DIR = ROOT / "Thesis_LaTeX_KR"
CHAPTERS_DIR = LATEX_DIR / "chapters"
BACK_DIR = LATEX_DIR / "backmatter"

CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
BACK_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# LaTeX escaping
# ==========================================================
LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_latex(text: str) -> str:
    """Escape LaTeX special characters but preserve formatting markers."""
    # We intentionally don't escape backslash here because we'll add LaTeX commands below.
    # Step 1: Replace & % $ # _ { } ~ ^
    out = []
    i = 0
    while i < len(text):
        c = text[i]
        if c == "&":
            out.append(r"\&")
        elif c == "%":
            out.append(r"\%")
        elif c == "#":
            out.append(r"\#")
        elif c == "_":
            out.append(r"\_")
        elif c == "$":
            out.append(r"\$")
        elif c == "{":
            out.append(r"\{")
        elif c == "}":
            out.append(r"\}")
        elif c == "~":
            out.append(r"\textasciitilde{}")
        elif c == "^":
            out.append(r"\textasciicircum{}")
        else:
            out.append(c)
        i += 1
    return "".join(out)


def process_inline_markup(text: str) -> str:
    """Convert markdown bold/italic to LaTeX."""
    # First escape LaTeX special chars
    text = escape_latex(text)
    # Bold: **text**
    text = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", text)
    # Italic: *text*
    text = re.sub(r"\*([^*]+)\*", r"\\textit{\1}", text)
    return text


# ==========================================================
# Markdown structure parsing
# ==========================================================
HEAD_RX  = re.compile(r"^(#+)\s+(.*)$")
TBL_DIV  = re.compile(r"^\|[\s\-\:|]+\|$")
BULL_RX  = re.compile(r"^[-*]\s+(.*)$")
NUM_RX   = re.compile(r"^\d+\.\s+(.*)$")
BQ_RX    = re.compile(r"^>\s?(.*)$")
FIGURE_RX = re.compile(r"^@FIGURE:([^@]+)@([^@]+)@(.+)$")


def parse_table(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        ln = lines[i].strip()
        if TBL_DIV.match(ln): i += 1; continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        rows.append(cells); i += 1
    return rows, i


def md_table_to_latex(rows) -> str:
    """Convert markdown table rows to LaTeX tabular."""
    if not rows: return ""
    n_cols = len(rows[0])
    col_spec = "|" + "c|" * n_cols
    out = ["\\begin{table}[H]",
           "\\centering",
           "\\small",
           "\\begin{tabular}{" + col_spec + "}",
           "\\hline"]
    for i, row in enumerate(rows):
        cells = [process_inline_markup(c) for c in row]
        if i == 0:
            cells = [f"\\textbf{{{c}}}" for c in cells]
        out.append(" & ".join(cells) + " \\\\")
        out.append("\\hline")
    out.append("\\end{tabular}")
    out.append("\\end{table}")
    return "\n".join(out)


def convert_markdown(md_text: str, chapter_label: str = "") -> str:
    """Convert markdown chapter text to LaTeX body content.
    The H1 (#) chapter title is suppressed (LaTeX generates it via \\chapter{}).
    H2 (##) becomes \\section{}, H3 (###) becomes \\subsection{}.
    Inline figure markers @FIGURE:ID@path@caption@ become \\begin{figure}...
    """
    lines = md_text.split("\n")
    out = []
    seen_h1 = False
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            out.append("")
            i += 1
            continue
        if ln.strip() in ("---", "***"):
            i += 1
            continue

        # Inline figure
        m = FIGURE_RX.match(ln)
        if m:
            fig_id, fig_path, caption = m.group(1), m.group(2), m.group(3)
            fig_path = fig_path.replace("\\", "/")
            # Determine width
            width_map = {"F3-1": 0.65, "F3-2": 0.65, "F3-3": 0.95,
                         "F4-2": 0.85, "F4-3": 0.75, "F4-4": 0.80,
                         "F4-5": 0.70, "F4-6": 0.95}
            w = width_map.get(fig_id, 0.75)
            cap = process_inline_markup(caption)
            # LaTeX paths are relative to main.tex
            tex_path = "../" + fig_path
            out.append("")
            out.append("\\begin{figure}[H]")
            out.append("  \\centering")
            out.append(f"  \\includegraphics[width={w}\\linewidth]{{{tex_path}}}")
            out.append(f"  \\caption{{{cap}}}")
            label = "fig:" + fig_id.replace("-", "_").lower()
            out.append(f"  \\label{{{label}}}")
            out.append("\\end{figure}")
            out.append("")
            i += 1
            continue

        # Blockquote (footnote-like)
        m = BQ_RX.match(ln)
        if m:
            txt = process_inline_markup(m.group(1))
            out.append(f"\\footnote{{{txt}}}")
            i += 1
            continue

        # Headings
        m = HEAD_RX.match(ln)
        if m:
            level = len(m.group(1)); txt = m.group(2).strip()
            if level == 1:
                if seen_h1:
                    out.append(f"\\section{{{process_inline_markup(txt)}}}")
                else:
                    seen_h1 = True   # suppress (chapter title set in chapter file)
                i += 1
                continue
            if level == 2:
                # Strip "제 N 절   " prefix; LaTeX generates it
                txt2 = re.sub(r"^제\s*\d+\s*절\s*", "", txt)
                out.append(f"\\section{{{process_inline_markup(txt2)}}}")
                i += 1
                continue
            if level >= 3:
                # Strip leading "N. " if present
                txt2 = re.sub(r"^\d+\.\s*", "", txt)
                out.append(f"\\subsection{{{process_inline_markup(txt2)}}}")
                i += 1
                continue

        # Table
        if ln.startswith("|"):
            rows, i = parse_table(lines, i)
            if rows:
                out.append("")
                out.append(md_table_to_latex(rows))
                out.append("")
            continue

        # Bullet list
        m = BULL_RX.match(ln)
        if m:
            # Collect contiguous bullets
            items = [process_inline_markup(m.group(1))]
            j = i + 1
            while j < len(lines):
                nx = lines[j].rstrip()
                m2 = BULL_RX.match(nx)
                if m2:
                    items.append(process_inline_markup(m2.group(1)))
                    j += 1
                else:
                    break
            out.append("\\begin{itemize}")
            for it in items:
                out.append(f"  \\item {it}")
            out.append("\\end{itemize}")
            i = j
            continue

        # Numbered list
        m = NUM_RX.match(ln)
        if m:
            items = [process_inline_markup(m.group(1))]
            j = i + 1
            while j < len(lines):
                nx = lines[j].rstrip()
                m2 = NUM_RX.match(nx)
                if m2:
                    items.append(process_inline_markup(m2.group(1)))
                    j += 1
                else:
                    break
            out.append("\\begin{enumerate}")
            for it in items:
                out.append(f"  \\item {it}")
            out.append("\\end{enumerate}")
            i = j
            continue

        # Paragraph — accumulate
        para = [ln]
        j = i + 1
        while j < len(lines):
            nx = lines[j].rstrip()
            if not nx.strip(): break
            if nx.startswith("#"): break
            if nx.startswith("|"): break
            if nx.strip() in ("---", "***"): break
            if FIGURE_RX.match(nx): break
            if BULL_RX.match(nx) or NUM_RX.match(nx) or BQ_RX.match(nx): break
            para.append(nx)
            j += 1
        text = " ".join(para)
        out.append(process_inline_markup(text))
        out.append("")
        i = j

    return "\n".join(out)


# ==========================================================
# Chapter conversion
# ==========================================================
def write_chapter(src_md: Path, dst_tex: Path, chapter_title: str):
    md = src_md.read_text(encoding="utf-8")
    body = convert_markdown(md, chapter_title)
    content = f"""% =============================================================
%  {chapter_title}
% =============================================================
\\chapter{{{chapter_title}}}

{body}
"""
    dst_tex.write_text(content, encoding="utf-8")
    print(f"  [OK] {dst_tex.name}")


def write_appendix_A():
    content = r"""% =============================================================
%  부록 A — 학습 하이퍼파라미터
% =============================================================
\cleardoublepage
\appendix
\renewcommand{\thechapter}{\Alph{chapter}}
\titleformat{\chapter}[block]
  {\centering\bfseries\fontsize{15pt}{18pt}\selectfont}
  {부록 \thechapter}{1em}{}

\chapter{학습 하이퍼파라미터}

본 부록은 본 연구의 세 단일 모델 학습에 사용된 하이퍼파라미터를
요약한다. 실행별 개별 설정(시드, 실행 이름)은 함께 배포되는 개별
학습 스크립트에 문서화되어 있다.

\begin{table}[H]
  \centering
  \caption{학습 하이퍼파라미터 요약}
  \small
  \begin{tabular}{|l|c|c|c|}
    \hline
    \textbf{파라미터} & \textbf{YOLOv8s 베이스라인} & \textbf{YOLO11s 베이스라인} & \textbf{YOLO11s-P2-768-stack} \\
    \hline
    imgsz & 640 & 640 & \textbf{768} \\ \hline
    batch & 8 & 8 & \textbf{2} \\ \hline
    nbs & --- & --- & \textbf{16} \\ \hline
    epochs & 100 & 100 & 100 \\ \hline
    patience & 20 & 20 & 25 \\ \hline
    optimizer & AdamW & AdamW & AdamW \\ \hline
    amp & True & True & True \\ \hline
    workers & 0 & 0 & 0 \\ \hline
    cos\_lr & True & True & True \\ \hline
    mosaic & 1.0 & 1.0 & 1.0 \\ \hline
    close\_mosaic & 15 & 15 & 15 \\ \hline
    fliplr & 0.5 & 0.5 & 0.5 \\ \hline
    hsv\_h & 0.015 & 0.015 & 0.015 \\ \hline
    hsv\_s & 0.7 & 0.7 & 0.7 \\ \hline
    hsv\_v & 0.4 & 0.4 & 0.4 \\ \hline
    \textbf{cls 손실 가중치} & 0.5 (기본) & 0.5 (기본) & \textbf{1.5} \\ \hline
    \textbf{label\_smoothing} & 0.0 & 0.0 & \textbf{0.1} \\ \hline
  \end{tabular}
\end{table}
"""
    (BACK_DIR / "appendix_a.tex").write_text(content, encoding="utf-8")
    print("  [OK] appendix_a.tex")


def write_appendix_B():
    content = r"""% =============================================================
%  부록 B — 학습 손실 곡선
% =============================================================
\chapter{학습 손실 곡선}

본 부록은 세 단일 모델 학습 실행에 대한 에포크별 학습 및 검증
손실 곡선을 시각화한다. 손실 구성 요소는 box\_loss, cls\_loss,
그리고 dfl\_loss(Distribution Focal Loss)이다.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.85\linewidth]{../runs/train/18_yolov8s_baseline/results.png}
  \caption{[그림 B-1]  YOLOv8s 베이스라인 학습 곡선}
\end{figure}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.85\linewidth]{../runs/train/19_yolo11s_baseline/results.png}
  \caption{[그림 B-2]  YOLO11s 베이스라인 학습 곡선}
\end{figure}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.85\linewidth]{../runs/train/20_yolo11s_p2_768_stack_seed7/results.png}
  \caption{[그림 B-3]  YOLO11s-P2-768-stack hero 학습 곡선 (시드 7)}
\end{figure}
"""
    (BACK_DIR / "appendix_b.tex").write_text(content, encoding="utf-8")
    print("  [OK] appendix_b.tex")


def write_appendix_C():
    content = r"""% =============================================================
%  부록 C — 혼동 행렬
% =============================================================
\chapter{혼동 행렬}

본 부록은 보류된 테스트 분할에 대한 모델별 정규화된 혼동 행렬을
시각화한다. 대각선은 올바른 분류를 나타내며, 대각선이 아닌 항목은
발달 단계 간의 오분류를 나타낸다.

\begin{figure}[H]
  \centering
  \includegraphics[width=0.7\linewidth]{../runs/train/18_yolov8s_baseline/confusion_matrix_normalized.png}
  \caption{[그림 C-1]  YOLOv8s 베이스라인 혼동 행렬}
\end{figure}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.7\linewidth]{../runs/train/19_yolo11s_baseline/confusion_matrix_normalized.png}
  \caption{[그림 C-2]  YOLO11s 베이스라인 혼동 행렬}
\end{figure}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.7\linewidth]{../runs/train/20_yolo11s_p2_768_stack_seed7/confusion_matrix_normalized.png}
  \caption{[그림 C-3]  YOLO11s-P2-768-stack hero 혼동 행렬}
\end{figure}
"""
    (BACK_DIR / "appendix_c.tex").write_text(content, encoding="utf-8")
    print("  [OK] appendix_c.tex")


def write_appendix_D():
    content = r"""% =============================================================
%  부록 D — 재현 가이드
% =============================================================
\chapter{재현 가이드}

본 부록은 본 논문의 모든 결과를 재현하기 위한 정확한 명령 순서를
제공한다. 재현에 필요한 것은 데이터셋, 버전 관리된 스크립트,
그리고 requirements.txt의 고정된 환경뿐이다.

\subsection{환경 설정}

Python 3.10, CUDA 12.1, Ultralytics 8.4.x.

\begin{verbatim}
    pip install -r requirements.txt
\end{verbatim}

\subsection{학습 순서}

\begin{verbatim}
    python scripts/04_stratified_split.py
    python scripts/18_train_yolov8s.py
    python scripts/19_train_yolo11s.py
    python scripts/20_train_yolo11s_p2_768_stack.py
    python scripts/21_train_yolo11s_p2_768_stack_seed42.py
    python scripts/22_train_yolo11s_p2_768_stack_seed1.py
    python scripts/10_train_rtdetr_l.py
\end{verbatim}

\subsection{평가 순서}

\begin{verbatim}
    python scripts/23_aggregate_seeds.py
    python scripts/verify_val_test_gap.py
    python scripts/24_three_way_wbf_final.py
    python scripts/25_multiscale_tta.py
\end{verbatim}
"""
    (BACK_DIR / "appendix_d.tex").write_text(content, encoding="utf-8")
    print("  [OK] appendix_d.tex")


def write_abstract_en():
    abstract_md = (THESIS_DIR / "abstract_en.md").read_text(encoding="utf-8")
    body_start = abstract_md.find("The flowering window")
    body = abstract_md[body_start:] if body_start != -1 else abstract_md
    body = body.split("**Keywords:**")[0]
    kw_match = re.search(r"\*\*Keywords:\*\*([\s\S]+)", abstract_md)
    keywords = ""
    if kw_match:
        keywords = kw_match.group(1).split("---")[0].strip().replace("\n", " ")
    # Convert paragraphs
    paragraphs = [p.strip().replace("\n", " ")
                  for p in re.split(r"\n\s*\n", body)
                  if p.strip() and not p.startswith("---") and not p.startswith("#")]
    body_tex = "\n\n".join(process_inline_markup(p) for p in paragraphs)

    content = rf"""% =============================================================
%  ABSTRACT (English Summary)
% =============================================================
\renewcommand{{\thechapter}}{{}}
\titleformat{{\chapter}}[block]
  {{\centering\bfseries\fontsize{{15pt}}{{18pt}}\selectfont}}
  {{}}{{0em}}{{}}

\chapter{{ABSTRACT}}

\begin{{center}}
  \textit{{\fontsize{{13pt}}{{16pt}}\selectfont A Lightweight Deep Learning Framework
  for Real-Time Apple Flower Bud Phenology Detection from UAV Imagery}}
\end{{center}}

\begin{{flushright}}
  \fontsize{{11pt}}{{14pt}}\selectfont
  By \studenten\ (\studentkr) \\
  Advisor: \advisoren
\end{{flushright}}

\vspace{{12pt}}

\setstretch{{1.6}}

{body_tex}

\vspace{{12pt}}
\noindent\textit{{Keywords:}} {process_inline_markup(keywords)}

\setstretch{{1.8}}
"""
    (BACK_DIR / "abstract_en.tex").write_text(content, encoding="utf-8")
    print("  [OK] abstract_en.tex")


# ==========================================================
# References (.bib)
# ==========================================================
def write_bibliography():
    bib = []
    refs = [
        ("kreiapple2023", "report", "한국농촌경제연구원", "사과 산업 동향 보고서",
         "한국농촌경제연구원, KREI 농업관측 2023-3호", "2023"),
        ("psuextension2022", "misc", "Penn State Extension",
         "Apple Phenology Stages and Critical Temperatures for Frost Damage",
         "Penn State Tree Fruit Research and Extension", "2022"),
        ("meier2018", "misc", "Meier, U.",
         "Growth stages of mono- and dicotyledonous plants: BBCH Monograph",
         "Open Agrar Repositorium", "2018"),
        ("kreifrost2023", "report", "한국농촌경제연구원",
         "봄철 동상해 피해 분석 및 대응 방안",
         "KREI 농업전망 2023", "2023"),
        ("rda2021", "misc", "농촌진흥청", "과수 동상해 방제 매뉴얼",
         "국립원예특작과학원", "2021"),
        ("park2023frost", "article", "Park, S., Kim, J., et al.",
         "Frost Damage in Korean Apple Orchards: Phenology-Aware Protection Strategies",
         "Korean Journal of Horticultural Science and Technology, 41(2):145--158", "2023"),
        ("maes2019uav", "article", "Maes, W. H. and Steppe, K.",
         "Perspectives for remote sensing with unmanned aerial vehicles in precision agriculture",
         "Trends in Plant Science, 24(2):152--164", "2019"),
        ("tsouros2019review", "article", "Tsouros, D. C. and Bibi, S. and Sarigiannidis, P. G.",
         "A review on UAV-based applications for precision agriculture",
         "Information, 10(11):349", "2019"),
        ("sa2018weedmap", "article", "Sa, I. and others",
         "WeedMap: A large-scale semantic weed mapping framework using aerial multispectral imaging and deep neural network for precision farming",
         "Remote Sensing, 10(9):1423", "2018"),
        ("kim2019uavreview", "article", "Kim, J. and Kim, S. and Ju, C. and Son, H. I.",
         "Unmanned aerial vehicles in agriculture: A review of perspective of platform, control, and applications",
         "IEEE Access, 7:105100--105115", "2019"),
        ("buda2018imbalance", "article", "Buda, M. and Maki, A. and Mazurowski, M. A.",
         "A systematic study of the class imbalance problem in convolutional neural networks",
         "Neural Networks, 106:249--259", "2018"),
        ("tong2020small", "article", "Tong, K. and Wu, Y. and Zhou, F.",
         "Recent advances in small object detection based on deep learning",
         "Image and Vision Computing, 97:103910", "2020"),
        ("liu2021smallsurvey", "article", "Liu, Y. and Sun, P. and Wergeles, N. and Shang, Y.",
         "A survey and performance evaluation of deep learning methods for small object detection",
         "Expert Systems with Applications, 172:114602", "2021"),
        ("cao2023p2head", "article", "Cao, J. and Zhang, X. and others",
         "Small Object Detection with P2 Head: A Survey of Feature Pyramid Improvements",
         "Image and Vision Computing", "2023"),
        ("bouthillier2021variance", "inproceedings", "Bouthillier, X. and Laurent, C. and Vincent, P.",
         "Accounting for Variance in Machine Learning Benchmarks",
         "Proceedings of Machine Learning and Systems", "2021"),
        ("sohn2020fixmatch", "inproceedings", "Sohn, K. and Berthelot, D. and Li, C.-L. and others",
         "FixMatch: Simplifying Semi-Supervised Learning with Consistency and Confidence",
         "Advances in Neural Information Processing Systems", "2020"),
        ("ghiasi2021copypaste", "inproceedings", "Ghiasi, G. and others",
         "Simple Copy-Paste is a Strong Data Augmentation Method for Instance Segmentation",
         "IEEE/CVF Conference on Computer Vision and Pattern Recognition", "2021"),
        ("akyon2022sahi", "inproceedings", "Akyon, F. C. and Onur Altinuc, S. and Temizel, A.",
         "Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection",
         "IEEE International Conference on Image Processing", "2022"),
        ("zou2023survey", "article", "Zou, Z. and Chen, K. and Shi, Z. and Guo, Y. and Ye, J.",
         "Object detection in 20 years: A survey",
         "Proceedings of the IEEE, 111(3):257--276", "2023"),
        ("girshick2014rcnn", "inproceedings", "Girshick, R. and Donahue, J. and Darrell, T. and Malik, J.",
         "Rich feature hierarchies for accurate object detection and semantic segmentation",
         "CVPR", "2014"),
        ("girshick2015fastrcnn", "inproceedings", "Girshick, R.",
         "Fast R-CNN", "ICCV", "2015"),
        ("ren2015fasterrcnn", "inproceedings", "Ren, S. and He, K. and Girshick, R. and Sun, J.",
         "Faster R-CNN: Towards real-time object detection with region proposal networks",
         "NIPS", "2015"),
        ("he2017maskrcnn", "inproceedings", "He, K. and Gkioxari, G. and Doll{\\'a}r, P. and Girshick, R.",
         "Mask R-CNN", "ICCV", "2017"),
        ("redmon2016yolo", "inproceedings", "Redmon, J. and Divvala, S. and Girshick, R. and Farhadi, A.",
         "You Only Look Once: Unified, Real-Time Object Detection",
         "CVPR", "2016"),
        ("liu2016ssd", "inproceedings", "Liu, W. and Anguelov, D. and Erhan, D. and others",
         "SSD: Single Shot MultiBox Detector", "ECCV", "2016"),
        ("lin2017focal", "inproceedings", "Lin, T.-Y. and Goyal, P. and Girshick, R. and He, K. and Doll{\\'a}r, P.",
         "Focal Loss for Dense Object Detection", "ICCV", "2017"),
        ("he2016resnet", "inproceedings", "He, K. and Zhang, X. and Ren, S. and Sun, J.",
         "Deep Residual Learning for Image Recognition", "CVPR", "2016"),
        ("bochkovskiy2020yolov4", "misc", "Bochkovskiy, A. and Wang, C.-Y. and Liao, H.-Y. M.",
         "YOLOv4: Optimal Speed and Accuracy of Object Detection",
         "arXiv:2004.10934", "2020"),
        ("tan2019efficientnet", "inproceedings", "Tan, M. and Le, Q. V.",
         "EfficientNet: Rethinking model scaling for convolutional neural networks",
         "ICML", "2019"),
        ("deng2009imagenet", "inproceedings", "Deng, J. and Dong, W. and Socher, R. and others",
         "ImageNet: A large-scale hierarchical image database", "CVPR", "2009"),
        ("lin2014coco", "inproceedings", "Lin, T.-Y. and Maire, M. and Belongie, S. and others",
         "Microsoft COCO: Common Objects in Context", "ECCV", "2014"),
        ("lin2017fpn", "inproceedings", "Lin, T.-Y. and Doll{\\'a}r, P. and Girshick, R. and He, K. and Hariharan, B. and Belongie, S.",
         "Feature Pyramid Networks for Object Detection", "CVPR", "2017"),
        ("liu2018panet", "inproceedings", "Liu, S. and Qi, L. and Qin, H. and Shi, J. and Jia, J.",
         "Path Aggregation Network for Instance Segmentation", "CVPR", "2018"),
        ("tan2020efficientdet", "inproceedings", "Tan, M. and Pang, R. and Le, Q. V.",
         "EfficientDet: Scalable and Efficient Object Detection", "CVPR", "2020"),
        ("everingham2010pascalvoc", "article", "Everingham, M. and others",
         "The Pascal Visual Object Classes (VOC) challenge",
         "International Journal of Computer Vision, 88(2):303--338", "2010"),
        ("redmon2017yolo9000", "inproceedings", "Redmon, J. and Farhadi, A.",
         "YOLO9000: Better, Faster, Stronger", "CVPR", "2017"),
        ("ioffe2015batchnorm", "inproceedings", "Ioffe, S. and Szegedy, C.",
         "Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift",
         "ICML", "2015"),
        ("redmon2018yolov3", "misc", "Redmon, J. and Farhadi, A.",
         "YOLOv3: An Incremental Improvement",
         "arXiv:1804.02767", "2018"),
        ("jocher2020yolov5", "misc", "Jocher, G. and Chaurasia, A. and Qiu, J.",
         "Ultralytics YOLOv5", "Software release", "2020"),
        ("wang2022yolov7", "inproceedings", "Wang, C.-Y. and Bochkovskiy, A. and Liao, H.-Y. M.",
         "YOLOv7: Trainable bag-of-freebies sets new state-of-the-art for real-time object detectors",
         "CVPR", "2022"),
        ("jocher2023yolov8", "misc", "Jocher, G. and Chaurasia, A. and Qiu, J.",
         "Ultralytics YOLOv8", "Software release", "2023"),
        ("jocher2024yolo11", "misc", "Jocher, G. and Chaurasia, A. and Qiu, J.",
         "Ultralytics YOLO11", "Software release", "2024"),
        ("carion2020detr", "inproceedings", "Carion, N. and Massa, F. and Synnaeve, G. and Usunier, N. and Kirillov, A. and Zagoruyko, S.",
         "End-to-End Object Detection with Transformers", "ECCV", "2020"),
        ("vaswani2017attention", "inproceedings", "Vaswani, A. and Shazeer, N. and Parmar, N. and others",
         "Attention Is All You Need", "NeurIPS", "2017"),
        ("lv2024rtdetr", "inproceedings", "Lv, W. and Xu, S. and Zhao, Y. and others",
         "RT-DETR: DETRs Beat YOLOs on Real-time Object Detection", "CVPR", "2024"),
        ("neubeck2006nms", "inproceedings", "Neubeck, A. and Van Gool, L.",
         "Efficient Non-Maximum Suppression", "ICPR", "2006"),
        ("solovyev2021wbf", "article", "Solovyev, R. and Wang, W. and Gabruseva, T.",
         "Weighted Boxes Fusion: Ensembling Boxes from Different Object Detection Models",
         "Image and Vision Computing, 107:104117", "2021"),
        ("howard2017mobilenet", "misc", "Howard, A. G. and others",
         "MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications",
         "arXiv:1704.04861", "2017"),
        ("lu2017ricedisease", "article", "Lu, Y. and Yi, S. and Zeng, N. and Liu, Y. and Zhang, Y.",
         "Identification of rice diseases using deep convolutional neural networks",
         "Neurocomputing, 267:378--384", "2017"),
        ("mohanty2016plantvillage", "article", "Mohanty, S. P. and Hughes, D. P. and Salath{\\'e}, M.",
         "Using deep learning for image-based plant disease detection",
         "Frontiers in Plant Science, 7:1419", "2016"),
        ("kamilaris2018dlsurvey", "article", "Kamilaris, A. and Prenafeta-Bold{\\'u}, F. X.",
         "Deep learning in agriculture: A survey",
         "Computers and Electronics in Agriculture, 147:70--90", "2018"),
        ("kayacan2018cornrobot", "inproceedings", "Kayacan, E. and Kayacan, E. and others",
         "Embedded high-precision control and corn stand counting algorithms for an ultra-compact 3D printed field robot",
         "RSS", "2018"),
        ("hani2020minneapple", "article", "H{\\\"a}ni, N. and Roy, P. and Isler, V.",
         "MinneApple: A benchmark dataset for apple detection and segmentation",
         "IEEE Robotics and Automation Letters, 5(2):852--858", "2020"),
        ("ferreira2017weed", "article", "dos Santos Ferreira, A. and Freitas, D. M. and da Silva, G. G. and Pistori, H. and Folhes, M. T.",
         "Weed detection in soybean crops using ConvNets",
         "Computers and Electronics in Agriculture, 143:314--324", "2017"),
        ("meng2024rice", "mastersthesis", "{멍칭타오}",
         "경량화된 YOLOv5-V2 모형을 활용한 벼 병해충 탐지에 관한 연구",
         "호남대학교 대학원", "2024"),
        ("yuan2024ariaplbud", "article", "Yuan, W.",
         "AriAplBud: An Aerial Multi-Growth-Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking",
         "MDPI Data, 9(2):36", "2024"),
        ("bbch1992", "article", "Hack, H. and Bleiholder, H. and Buhr, L. and others",
         "Einheitliche Codierung der ph{\\\"a}nologischen Entwicklungsstadien mono- und dikotyler Pflanzen",
         "Nachrichtenblatt des Deutschen Pflanzenschutzdienstes, 44(12):265--270", "1992"),
        ("muller2019labelsmoothing", "inproceedings", "M{\\\"u}ller, R. and Kornblith, S. and Hinton, G. E.",
         "When Does Label Smoothing Help?", "NeurIPS", "2019"),
        ("loshchilov2017sgdr", "inproceedings", "Loshchilov, I. and Hutter, F.",
         "SGDR: Stochastic Gradient Descent with Warm Restarts", "ICLR", "2017"),
        ("bochkovskiy2024variance", "techreport", "Bochkovskiy, A.",
         "Variance Analysis of YOLO Detectors on Imbalanced Datasets",
         "Technical Report, Ultralytics", "2024"),
    ]
    for key, btype, author, title, where, year in refs:
        entry = f"@{btype}{{{key},\n"
        entry += f"  author = {{{author}}},\n"
        entry += f"  title = {{{title}}},\n"
        if btype == "article":
            entry += f"  journal = {{{where}}},\n"
        elif btype in ("inproceedings",):
            entry += f"  booktitle = {{{where}}},\n"
        elif btype in ("mastersthesis",):
            entry += f"  school = {{{where}}},\n"
        else:
            entry += f"  howpublished = {{{where}}},\n"
        entry += f"  year = {{{year}}}\n"
        entry += "}\n"
        bib.append(entry)
    bib_path = LATEX_DIR / "references.bib"
    bib_path.write_text("\n".join(bib), encoding="utf-8")
    print(f"  [OK] references.bib ({len(refs)} entries)")


# ==========================================================
# Main
# ==========================================================
def main():
    print("=" * 72)
    print(" Korean Markdown -> LaTeX converter")
    print("=" * 72)

    chapters = [
        (THESIS_DIR / "chapter1_introduction_kr.md",
         CHAPTERS_DIR / "chapter1.tex",
         "서 론"),
        (THESIS_DIR / "chapter2_related_research_kr.md",
         CHAPTERS_DIR / "chapter2.tex",
         "관련 연구"),
        (THESIS_DIR / "chapter3_methodology_kr.md",
         CHAPTERS_DIR / "chapter3.tex",
         "방법론"),
        (THESIS_DIR / "chapter4_experiments_kr.md",
         CHAPTERS_DIR / "chapter4.tex",
         "실험 및 결과"),
        (THESIS_DIR / "chapter5_conclusion_kr.md",
         CHAPTERS_DIR / "chapter5.tex",
         "결론 및 향후 연구"),
    ]

    print("\n[1/3] Converting chapters...")
    for src, dst, title in chapters:
        write_chapter(src, dst, title)

    print("\n[2/3] Writing appendices and English abstract...")
    write_appendix_A()
    write_appendix_B()
    write_appendix_C()
    write_appendix_D()
    write_abstract_en()

    print("\n[3/3] Generating bibliography...")
    write_bibliography()

    print("\n" + "=" * 72)
    print(" [DONE] LaTeX source generated.")
    print("=" * 72)
    print()
    print("  To compile (requires XeLaTeX + kotex):")
    print("    cd Thesis_LaTeX_KR")
    print("    xelatex main")
    print("    bibtex main")
    print("    xelatex main")
    print("    xelatex main")
    print()
    print("  Output: Thesis_LaTeX_KR/main.pdf")


if __name__ == "__main__":
    main()
