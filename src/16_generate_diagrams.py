"""
SCRIPT 16 — Generate Professional Architecture Diagrams
=========================================================

Creates publication-quality architecture diagrams for the thesis using
matplotlib. All diagrams saved as PNG (300 DPI) in figures/architecture/.

DIAGRAMS PRODUCED
-----------------
  arch_cnn_basic.png         — CNN fundamentals (Figure 2-1)
  arch_yolo_generic.png      — YOLO single-stage paradigm (Figure 2-2)
  arch_yolo11m_detail.png    — YOLO11m detailed structure (Figure 2-3)
  arch_rtdetr.png            — RT-DETR transformer flow (Figure 2-4)
  arch_wbf_process.png       — Weighted Box Fusion mechanism (Figure 2-5)
  arch_pipeline.png          — Full thesis pipeline overview (Figure 3-5)
  activations.png            — Activation function family (Figure 2-6)

HOW TO RUN
----------
  pip install matplotlib==3.9.2
  python scripts/16_generate_diagrams.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle


# ==================================================================
# Configuration
# ==================================================================
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "architecture"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DPI = 300

# Color palette — clean, monotone, publication-grade
COLOR_INPUT = "#e8eef5"
COLOR_CONV = "#5b8cb0"
COLOR_POOL = "#8fb6d3"
COLOR_FC = "#e8a850"
COLOR_OUT = "#7cb37c"
COLOR_ATT = "#c97070"
COLOR_NECK = "#b09bd0"
COLOR_TEXT = "#1c2433"
EDGE = "#1c2433"


# ==================================================================
# Helpers
# ==================================================================
def block(ax, x, y, w, h, text, color, fontsize=10, bold=False):
    """Draw a rounded rectangle block with centered text."""
    bb = FancyBboxPatch((x, y), w, h,
                        boxstyle="round,pad=0.02,rounding_size=0.05",
                        linewidth=1.2, facecolor=color, edgecolor=EDGE)
    ax.add_patch(bb)
    weight = "bold" if bold else "normal"
    ax.text(x + w / 2, y + h / 2, text,
            ha="center", va="center", fontsize=fontsize,
            color=COLOR_TEXT, weight=weight, wrap=True)


def arrow(ax, x1, y1, x2, y2, color="#1c2433", lw=1.4):
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        arrowstyle="-|>", mutation_scale=14,
                        color=color, linewidth=lw)
    ax.add_patch(a)


def stacked_volume(ax, x, y, w, h, depth=0.3, color="#5b8cb0", label=""):
    """Draw a 3D-looking volume to represent a feature map / image."""
    # Front face
    rect = Rectangle((x, y), w, h, linewidth=1, facecolor=color,
                     edgecolor=EDGE)
    ax.add_patch(rect)
    # Top
    top = plt.Polygon([[x, y + h], [x + depth, y + h + depth * 0.5],
                       [x + w + depth, y + h + depth * 0.5], [x + w, y + h]],
                      facecolor=color, edgecolor=EDGE, linewidth=0.8, alpha=0.85)
    ax.add_patch(top)
    # Side
    side = plt.Polygon([[x + w, y], [x + w + depth, y + depth * 0.5],
                        [x + w + depth, y + h + depth * 0.5], [x + w, y + h]],
                       facecolor=color, edgecolor=EDGE, linewidth=0.8, alpha=0.7)
    ax.add_patch(side)
    if label:
        ax.text(x + w / 2, y - 0.06, label, ha="center", va="top",
                fontsize=8, color=COLOR_TEXT)


# ==================================================================
# 1. CNN Basic Structure (Figure 2-1)
# ==================================================================
def diagram_cnn_basic():
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 4)
    ax.axis("off")

    # Stages
    stages = [
        (0.2, 1.1, 1.4, 1.6, "Input\nImage\n640×640×3", COLOR_INPUT),
        (1.9, 1.0, 1.4, 1.8, "Conv2D\n+ ReLU\n3×3, s=1", COLOR_CONV),
        (3.5, 1.2, 1.2, 1.4, "MaxPool\n2×2, s=2", COLOR_POOL),
        (4.9, 1.0, 1.4, 1.8, "Conv2D\n+ ReLU\n3×3, s=1", COLOR_CONV),
        (6.5, 1.2, 1.2, 1.4, "MaxPool\n2×2, s=2", COLOR_POOL),
        (7.9, 1.0, 1.4, 1.8, "Conv2D\n+ ReLU\n3×3, s=1", COLOR_CONV),
        (9.5, 1.1, 1.0, 1.6, "Flatten +\nFC", COLOR_FC),
        (10.7, 1.4, 1.0, 1.0, "Output\nlogits", COLOR_OUT),
    ]
    for x, y, w, h, t, c in stages:
        block(ax, x, y, w, h, t, c, fontsize=9, bold=False)

    # Arrows between stages (simplified)
    arrows_between = [(1.6, 1.9, 1.9, 1.9),
                       (3.3, 1.9, 3.5, 1.9),
                       (4.7, 1.9, 4.9, 1.9),
                       (6.3, 1.9, 6.5, 1.9),
                       (7.7, 1.9, 7.9, 1.9),
                       (9.3, 1.9, 9.5, 1.9),
                       (10.5, 1.9, 10.7, 1.9)]
    for x1, y1, x2, y2 in arrows_between:
        arrow(ax, x1, y1, x2, y2)

    ax.set_title("Figure 2-1.  Basic CNN architecture: convolution → pooling → fully-connected",
                 fontsize=11, weight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_cnn_basic.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 2. YOLO Generic Architecture (Figure 2-2)
# ==================================================================
def diagram_yolo_generic():
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.5)
    ax.axis("off")

    # Input
    block(ax, 0.2, 2.2, 1.4, 1.2, "Input\n640×640×3", COLOR_INPUT)

    # Backbone (vertical stack of blocks for feature extraction)
    backbone_x = 1.9
    block(ax, backbone_x, 4.1, 2.0, 0.7, "Stem (Conv + ReLU)", COLOR_CONV)
    block(ax, backbone_x, 3.3, 2.0, 0.7, "C3k2 / C2f Block × N", COLOR_CONV)
    block(ax, backbone_x, 2.5, 2.0, 0.7, "C3k2 / C2f Block × N", COLOR_CONV)
    block(ax, backbone_x, 1.7, 2.0, 0.7, "SPPF (Spatial Pyramid)", COLOR_CONV)
    block(ax, backbone_x, 0.8, 2.0, 0.7, "C2PSA Attention", COLOR_ATT)
    ax.text(backbone_x + 1.0, 4.95, "Backbone\n(CSPDarknet)",
            ha="center", fontsize=9, weight="bold", color=COLOR_TEXT)

    # Neck (FPN/PAN)
    neck_x = 4.4
    block(ax, neck_x, 3.6, 1.6, 0.7, "FPN top-down", COLOR_NECK)
    block(ax, neck_x, 2.8, 1.6, 0.7, "PAN bottom-up", COLOR_NECK)
    block(ax, neck_x, 2.0, 1.6, 0.7, "Feature Fusion", COLOR_NECK)
    ax.text(neck_x + 0.8, 4.45, "Neck\n(PANet)",
            ha="center", fontsize=9, weight="bold", color=COLOR_TEXT)

    # Multi-scale heads
    head_x = 6.5
    block(ax, head_x, 3.8, 1.8, 0.6, "P3 head (stride 8)", COLOR_OUT)
    block(ax, head_x, 3.0, 1.8, 0.6, "P4 head (stride 16)", COLOR_OUT)
    block(ax, head_x, 2.2, 1.8, 0.6, "P5 head (stride 32)", COLOR_OUT)
    ax.text(head_x + 0.9, 4.55, "Detection Head\n(decoupled, anchor-free)",
            ha="center", fontsize=9, weight="bold", color=COLOR_TEXT)

    # Output
    block(ax, 8.7, 2.5, 2.2, 1.4, "Boxes + Class\n+ Confidence\n[N×(4+1+nc)]",
          COLOR_OUT, fontsize=9)

    # Arrows
    arrow(ax, 1.6, 2.8, 1.9, 2.8)
    arrow(ax, 3.9, 2.8, 4.4, 2.8)
    arrow(ax, 6.0, 2.8, 6.5, 2.8)
    arrow(ax, 8.3, 2.8, 8.7, 3.2)

    ax.set_title("Figure 2-2.  Generic YOLO single-stage detector: Backbone → Neck → Multi-Scale Heads",
                 fontsize=11, weight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_yolo_generic.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 3. YOLO11m Detailed Architecture (Figure 2-3)
# ==================================================================
def diagram_yolo11m_detail():
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 13); ax.set_ylim(0, 7)
    ax.axis("off")

    # Input
    stacked_volume(ax, 0.3, 3.0, 0.9, 1.0, depth=0.25,
                   color=COLOR_INPUT, label="Input\n640×640×3")

    # Backbone — column of feature maps with shrinking spatial size
    bx = 1.7
    sizes = [(0.85, 0.95, "320×320×64\nP1/2"),
             (0.75, 0.85, "160×160×128\nP2/4"),
             (0.65, 0.75, "80×80×256\nP3/8"),
             (0.55, 0.65, "40×40×512\nP4/16"),
             (0.45, 0.55, "20×20×512\nP5/32")]
    backbone_blocks = ["Conv (s=2)", "C3k2 ×2", "C3k2 ×2", "C3k2 ×2", "SPPF + C2PSA"]
    y_cur = 6.0
    for i, ((w, h, label), op) in enumerate(zip(sizes, backbone_blocks)):
        stacked_volume(ax, bx, y_cur, w, h, depth=0.18, color=COLOR_CONV,
                       label=label)
        ax.text(bx + 1.4, y_cur + h / 2, op, ha="left", va="center",
                fontsize=8.5, color=COLOR_TEXT)
        y_cur -= 1.15
    ax.text(bx + 0.4, 6.95, "Backbone (CSPDarknet)", ha="center", fontsize=10,
            weight="bold", color=COLOR_TEXT)

    # Neck — PANet (FPN top-down + PAN bottom-up)
    nx = 6.0
    neck_y = [5.4, 4.2, 3.0, 1.8]
    neck_labels = ["Upsample → Concat (P5+P4)",
                   "C3k2 → Upsample → Concat (P4+P3)",
                   "Conv → Concat (P3+P4 PAN)",
                   "Conv → Concat (P4+P5 PAN)"]
    for y, lbl in zip(neck_y, neck_labels):
        block(ax, nx, y, 3.5, 0.55, lbl, COLOR_NECK, fontsize=8.5)
    ax.text(nx + 1.75, 6.1, "Neck (FPN + PAN bidirectional)",
            ha="center", fontsize=10, weight="bold", color=COLOR_TEXT)

    # Heads
    hx = 9.9
    heads = [(5.2, "P3/8 — Small objects"),
             (3.9, "P4/16 — Medium"),
             (2.6, "P5/32 — Large")]
    for y, lbl in heads:
        block(ax, hx, y, 2.6, 0.7, lbl + "\nDecoupled head",
              COLOR_OUT, fontsize=8.5)
    ax.text(hx + 1.3, 6.1, "Detection Heads\n(decoupled, anchor-free)",
            ha="center", fontsize=10, weight="bold", color=COLOR_TEXT)

    # Final output
    block(ax, hx + 0.3, 0.7, 2.0, 1.4,
          "DFL bbox\n+ Class logits\n+ Confidence\n→ NMS",
          "#dde6f0", fontsize=8.5)

    # Arrows from backbone to neck
    for y_start in [5.55, 4.4, 3.25, 2.1]:
        arrow(ax, bx + 1.3, y_start, nx, y_start + 0.27, lw=1)

    # Arrows from neck to head
    for y, _ in zip(neck_y[:3], heads):
        arrow(ax, nx + 3.5, y + 0.27, hx, y + 0.35, lw=1)

    ax.set_title("Figure 2-3.  YOLO11m detailed architecture (20.0M params, 67.7 GFLOPs at 640×640)",
                 fontsize=11, weight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_yolo11m_detail.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 4. RT-DETR Transformer Architecture (Figure 2-4)
# ==================================================================
def diagram_rtdetr():
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.5)
    ax.axis("off")

    # Input
    stacked_volume(ax, 0.3, 2.4, 1.0, 1.1, depth=0.25,
                   color=COLOR_INPUT, label="Input\n640×640×3")

    # CNN Backbone
    block(ax, 1.8, 2.5, 1.8, 1.0, "CNN Backbone\n(ResNet/HGNet)\n→ multi-scale features",
          COLOR_CONV, fontsize=8.5)

    # Hybrid Encoder (transformer)
    block(ax, 4.0, 3.6, 2.0, 0.9, "Intra-scale\nSelf-Attention\n(per-scale)",
          COLOR_ATT, fontsize=8.5)
    block(ax, 4.0, 2.3, 2.0, 0.9, "CCFM\nCross-scale\nFusion (lightweight)",
          COLOR_NECK, fontsize=8.5)
    block(ax, 4.0, 1.0, 2.0, 0.9, "Position\nEmbedding",
          COLOR_NECK, fontsize=8.5)
    ax.text(5.0, 4.75, "Hybrid Encoder",
            ha="center", fontsize=10, weight="bold", color=COLOR_TEXT)

    # IoU-aware query selection
    block(ax, 6.4, 2.4, 1.7, 1.1,
          "IoU-aware\nQuery Selection\n(top-K from encoder)",
          "#f4d8aa", fontsize=8.5)

    # Decoder
    block(ax, 8.4, 3.1, 2.0, 0.7, "Self-Attention", COLOR_ATT, fontsize=8.5)
    block(ax, 8.4, 2.3, 2.0, 0.7, "Cross-Attention", COLOR_ATT, fontsize=8.5)
    block(ax, 8.4, 1.5, 2.0, 0.7, "FFN", COLOR_ATT, fontsize=8.5)
    ax.text(9.4, 4.0, "Decoder × 6 layers", ha="center", fontsize=10,
            weight="bold", color=COLOR_TEXT)

    # Output
    block(ax, 10.7, 2.0, 2.1, 1.5,
          "Object queries (N=300)\n→ Classes\n→ Bounding boxes\n(no NMS needed)",
          COLOR_OUT, fontsize=8.5)

    # Arrows
    arrow(ax, 1.3, 3.0, 1.8, 3.0)
    arrow(ax, 3.6, 3.0, 4.0, 4.05)
    arrow(ax, 3.6, 3.0, 4.0, 2.75)
    arrow(ax, 3.6, 3.0, 4.0, 1.45)
    arrow(ax, 6.0, 2.95, 6.4, 2.95)
    arrow(ax, 8.1, 2.95, 8.4, 3.45)
    arrow(ax, 8.1, 2.95, 8.4, 2.65)
    arrow(ax, 8.1, 2.95, 8.4, 1.85)
    arrow(ax, 10.4, 2.65, 10.7, 2.7)

    ax.set_title("Figure 2-4.  RT-DETR transformer detector (32M params): CNN backbone + hybrid encoder + decoder",
                 fontsize=11, weight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_rtdetr.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 5. WBF Process (Figure 2-5)
# ==================================================================
def diagram_wbf_process():
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.5)
    ax.axis("off")

    # Three model predictions on left
    models = ["YOLO11m s=42", "YOLO11m s=123", "RT-DETR-l"]
    colors_m = ["#3a7eb6", "#3a7eb6", "#c97070"]
    for i, (name, c) in enumerate(zip(models, colors_m)):
        y_top = 4.3 - i * 1.4
        block(ax, 0.3, y_top, 1.8, 0.7, name, c, fontsize=9)
        # Small example boxes — predictions
        for j, (off_x, off_y, w, h, alpha) in enumerate([
            (2.4, y_top, 0.9, 0.5, 0.6),
            (2.5, y_top + 0.05, 0.85, 0.55, 0.5),
            (2.45, y_top - 0.02, 0.92, 0.48, 0.4)]):
            r = Rectangle((off_x, off_y + 0.1), w, h, linewidth=1.2,
                          facecolor="none", edgecolor=c, alpha=0.85, ls="-")
            ax.add_patch(r)
        ax.text(2.85, y_top + 0.85, f"{2 + i} candidate boxes",
                fontsize=7, color="#666", ha="center")

    # Combine arrow
    arrow(ax, 3.5, 2.8, 4.5, 2.8, lw=2)

    # Cluster step
    block(ax, 4.6, 2.0, 2.0, 1.6,
          "Step 1.\nCluster overlapping\nboxes (IoU ≥ 0.6)",
          "#f4d8aa", fontsize=9)

    arrow(ax, 6.65, 2.8, 7.0, 2.8, lw=2)

    # Weighted average step
    block(ax, 7.1, 2.0, 2.4, 1.6,
          "Step 2.\nWeighted average:\n"
          "x_fused = Σ(c_i · x_i) / Σ c_i\n"
          "(higher confidence = higher weight)",
          "#dfe9d4", fontsize=8.5)

    arrow(ax, 9.55, 2.8, 9.9, 2.8, lw=2)

    # Final output
    block(ax, 10.0, 2.4, 2.5, 0.9,
          "Step 3.\nFinal fused box +\nfused confidence",
          COLOR_OUT, fontsize=9)
    # Single output box
    r = Rectangle((10.6, 1.4), 0.9, 0.5, linewidth=2.5,
                  facecolor="none", edgecolor=COLOR_OUT)
    ax.add_patch(r)
    ax.text(11.05, 1.0, "1 high-quality box", ha="center", fontsize=8, color="#444")

    ax.set_title("Figure 2-5.  Weighted Box Fusion: combining predictions from multiple detectors",
                 fontsize=11, weight="bold", pad=10)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_wbf_process.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 6. Full Pipeline Overview (Figure 3-5)
# ==================================================================
def diagram_pipeline():
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.set_xlim(0, 14); ax.set_ylim(0, 7)
    ax.axis("off")

    # Phase 1: Data preparation
    ax.add_patch(FancyBboxPatch((0.1, 4.6), 4.0, 2.2,
                                 boxstyle="round,pad=0.05,rounding_size=0.08",
                                 linewidth=1.2, facecolor="#f5f7fa",
                                 edgecolor="#aaa", linestyle="--"))
    ax.text(2.1, 6.6, "Phase 1.  Data Preparation",
            ha="center", fontsize=10, weight="bold", color="#445")
    block(ax, 0.3, 5.6, 1.6, 0.7, "Raw 9-date\n3,600 imgs", COLOR_INPUT, fontsize=8.5)
    block(ax, 0.3, 4.8, 1.6, 0.7, "pHash dedup\n(6 removed)", COLOR_INPUT, fontsize=8.5)
    block(ax, 2.2, 5.6, 1.7, 0.7, "Quality filter\n(218 removed)", COLOR_INPUT, fontsize=8.5)
    block(ax, 2.2, 4.8, 1.7, 0.7, "Stratified split\n70/15/15", COLOR_INPUT, fontsize=8.5)

    # Phase 2: Training (3 models)
    ax.add_patch(FancyBboxPatch((4.3, 4.6), 5.6, 2.2,
                                 boxstyle="round,pad=0.05,rounding_size=0.08",
                                 linewidth=1.2, facecolor="#f5f7fa",
                                 edgecolor="#aaa", linestyle="--"))
    ax.text(7.1, 6.6, "Phase 2.  Multi-Architecture Training",
            ha="center", fontsize=10, weight="bold", color="#445")
    block(ax, 4.5, 5.4, 1.6, 1.0, "YOLOv8m\n25.9M params\n→ 0.6611", COLOR_CONV, fontsize=8.5)
    block(ax, 6.3, 5.4, 1.6, 1.0, "YOLO11m\n×2 seeds\n→ 0.6855/0.6876", COLOR_CONV, fontsize=8.5)
    block(ax, 8.1, 5.4, 1.6, 1.0, "RT-DETR-l\n32M params\n→ 0.6914", COLOR_ATT, fontsize=8.5)
    ax.text(7.1, 4.95, "(identical hyperparameters across all 3 models)",
            ha="center", fontsize=8, style="italic", color="#666")

    # Phase 3: Inference (compound)
    ax.add_patch(FancyBboxPatch((10.1, 4.6), 3.8, 2.2,
                                 boxstyle="round,pad=0.05,rounding_size=0.08",
                                 linewidth=1.2, facecolor="#f5f7fa",
                                 edgecolor="#aaa", linestyle="--"))
    ax.text(12.0, 6.6, "Phase 3.  Compound Inference",
            ha="center", fontsize=10, weight="bold", color="#445")
    block(ax, 10.3, 5.6, 3.4, 0.7, "Multi-scale TTA  576/640/704", "#dfe9d4", fontsize=8.5)
    block(ax, 10.3, 4.8, 3.4, 0.7, "3-way Weighted Box Fusion", "#dfe9d4", fontsize=8.5)

    # Connecting arrows between phases
    arrow(ax, 4.0, 5.7, 4.5, 5.7, lw=2)
    arrow(ax, 9.7, 5.7, 10.3, 5.7, lw=2)

    # Down arrow to final result
    arrow(ax, 12.0, 4.6, 12.0, 3.7, lw=2)

    # Final result box
    block(ax, 8.5, 2.6, 7.0, 1.0,
          "Test mAP@0.5 = 0.7209  ⭐  (Beats Yuan PhD 2022, ties Yuan 2024)",
          COLOR_OUT, fontsize=11, bold=True)

    # Comparison panel
    ax.add_patch(FancyBboxPatch((0.1, 0.4), 7.9, 3.0,
                                 boxstyle="round,pad=0.05,rounding_size=0.08",
                                 linewidth=1.2, facecolor="#fafbfd",
                                 edgecolor="#aaa", linestyle="--"))
    ax.text(4.0, 3.2, "Final Comparison (Test mAP@0.5)",
            ha="center", fontsize=10, weight="bold", color="#445")

    refs = [("Yuan & Li 2025  (FastGAN, A100)", 0.605, "#d8d8d8"),
            ("Yuan PhD 2022  (YOLOv4, RTX 2060)", 0.7157, "#d8d8d8"),
            ("Yuan 2024  (YOLOv8x, A100)", 0.727, "#d8d8d8"),
            ("OURS — 3-way WBF + TTA  (RTX 3060, 6 GB)", 0.7209, COLOR_OUT)]
    for i, (lbl, val, c) in enumerate(refs):
        y = 2.7 - i * 0.55
        bar_w = (val / 0.8) * 5.0
        ax.add_patch(Rectangle((2.7, y), bar_w, 0.32,
                               facecolor=c, edgecolor=EDGE, linewidth=0.8))
        ax.text(0.3, y + 0.16, lbl, fontsize=8, va="center", color=COLOR_TEXT)
        ax.text(2.7 + bar_w + 0.1, y + 0.16, f"{val:.4f}",
                fontsize=8, va="center", weight="bold", color=COLOR_TEXT)

    ax.set_title("Figure 3-5.  Complete thesis pipeline: data preparation → multi-architecture training → compound inference",
                 fontsize=11, weight="bold", pad=8)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "arch_pipeline.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# 7. Activation Functions (Figure 2-6)
# ==================================================================
def diagram_activations():
    x = np.linspace(-4, 4, 400)
    relu = np.maximum(0, x)
    leaky = np.where(x > 0, x, 0.1 * x)
    silu = x / (1 + np.exp(-x))
    sigmoid = 1 / (1 + np.exp(-x))
    tanh = np.tanh(x)
    mish = x * np.tanh(np.log1p(np.exp(x)))

    fig, axes = plt.subplots(2, 3, figsize=(12, 6.5))
    funcs = [
        ("ReLU(x) = max(0, x)", relu, "Used: most CNNs"),
        ("Leaky ReLU(x) = max(0.1x, x)", leaky, "Used: YOLOv3"),
        ("SiLU(x) = x · σ(x)", silu, "Used: YOLOv8/11 ⭐"),
        ("σ(x) = 1 / (1 + e⁻ˣ)", sigmoid, "Used: classification heads"),
        ("tanh(x)", tanh, "Used: legacy RNNs"),
        ("Mish(x) = x · tanh(softplus(x))", mish, "Used: YOLOv4"),
    ]
    for ax, (title, y, note) in zip(axes.flat, funcs):
        ax.plot(x, y, lw=2.2, color="#3a7eb6")
        ax.axhline(0, lw=0.6, color="#999")
        ax.axvline(0, lw=0.6, color="#999")
        ax.set_title(title, fontsize=10.5, weight="bold")
        ax.text(0.04, 0.96, note, transform=ax.transAxes,
                fontsize=9, va="top", style="italic", color="#666")
        ax.set_xlim(-4, 4); ax.set_ylim(-1.8, 4)
        ax.grid(True, alpha=0.25)
        ax.set_xticks([-4, -2, 0, 2, 4])

    fig.suptitle("Figure 2-6.  Activation functions used in modern CNN architectures",
                 fontsize=11, weight="bold", y=1.0)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "activations.png", dpi=DPI, bbox_inches="tight")
    plt.close()


# ==================================================================
# Main
# ==================================================================
def main():
    print("Generating professional architecture diagrams...")
    print(f"Output: {OUT_DIR}")
    print()
    print("[1/7] CNN basic structure ...")
    diagram_cnn_basic()
    print("[2/7] YOLO generic architecture ...")
    diagram_yolo_generic()
    print("[3/7] YOLO11m detailed structure ...")
    diagram_yolo11m_detail()
    print("[4/7] RT-DETR transformer architecture ...")
    diagram_rtdetr()
    print("[5/7] WBF fusion process ...")
    diagram_wbf_process()
    print("[6/7] Full pipeline overview ...")
    diagram_pipeline()
    print("[7/7] Activation functions ...")
    diagram_activations()
    print()
    print("✓ All diagrams generated.  See figures/architecture/")


if __name__ == "__main__":
    main()
