"""
Chapter 3 — Architecture Diagrams
==================================
Renders two side-by-side diagrams:

  (a) YOLO11s vanilla         — standard P3/P4/P5 feature pyramid
  (b) YOLO11s-P2-768-stack    — adds P2 stride-4 head (highlighted in red)

The diagrams emphasize that the only architectural change is the addition
of a single stride-4 detection branch — a focused, defendable contribution.

Output:
  figures/architecture/F3-1_yolo11s_vanilla.png
  figures/architecture/F3-2_yolo11s_p2.png
  figures/architecture/F3-3_side_by_side.png  (composite)
"""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
ROOT = Path(__file__).resolve().parent.parent
FIG  = ROOT / "figures" / "architecture"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 10,
    "axes.titlesize": 13,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# Colors
C_INPUT     = "#EFEFEF"
C_BACKBONE  = "#A6CEE3"
C_NECK      = "#FDBF6F"
C_HEAD      = "#B2DF8A"
C_P2_HEAD   = "#FB9A99"   # red highlight for the contribution
C_OUTPUT    = "#CAB2D6"


def _block(ax, x, y, w, h, text, color, edge="black", lw=1.0, fontsize=9,
            fontweight="normal"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor=color, edgecolor=edge, linewidth=lw,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, fontweight=fontweight)


def _arrow(ax, x1, y1, x2, y2, color="black", lw=1.4):
    ar = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="->", mutation_scale=15,
        color=color, linewidth=lw,
    )
    ax.add_patch(ar)


def draw_yolo11s_vanilla(ax):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("(a) YOLO11s — baseline", fontsize=12, pad=8)

    # Input
    _block(ax, 0.3, 8.2, 1.6, 0.9, "Input\n640×640", C_INPUT, fontsize=9)
    # Backbone stages
    _block(ax, 0.3, 6.8, 1.6, 0.9, "Backbone\nstride-2", C_BACKBONE)
    _block(ax, 0.3, 5.4, 1.6, 0.9, "Backbone\nstride-4 (layer 4)", C_BACKBONE)
    _block(ax, 0.3, 4.0, 1.6, 0.9, "Backbone\nstride-8 (layer 6)", C_BACKBONE)
    _block(ax, 0.3, 2.6, 1.6, 0.9, "Backbone\nstride-16 (layer 9)", C_BACKBONE)
    _block(ax, 0.3, 1.2, 1.6, 0.9, "Backbone\nstride-32 (layer 11)", C_BACKBONE)

    # Neck (FPN/PANet)
    _block(ax, 3.0, 4.0, 1.8, 0.9, "Neck (FPN)\nP3 fuse", C_NECK)
    _block(ax, 3.0, 2.6, 1.8, 0.9, "Neck (FPN)\nP4 fuse", C_NECK)
    _block(ax, 3.0, 1.2, 1.8, 0.9, "Neck (FPN)\nP5 fuse", C_NECK)

    # Detection heads
    _block(ax, 5.8, 4.0, 1.6, 0.9, "Head P3\nstride 8", C_HEAD, fontweight="bold")
    _block(ax, 5.8, 2.6, 1.6, 0.9, "Head P4\nstride 16", C_HEAD, fontweight="bold")
    _block(ax, 5.8, 1.2, 1.6, 0.9, "Head P5\nstride 32", C_HEAD, fontweight="bold")

    # Detect
    _block(ax, 8.0, 2.6, 1.6, 0.9, "Detect\n[P3,P4,P5]", C_OUTPUT, fontweight="bold")

    # Arrows
    for y_from, y_to in [(8.2, 7.7), (6.8, 6.3), (5.4, 4.9), (4.0, 3.5),
                          (2.6, 2.1)]:
        _arrow(ax, 1.1, y_from, 1.1, y_to + 0.3)
    _arrow(ax, 1.9, 4.4, 3.0, 4.4)
    _arrow(ax, 1.9, 3.0, 3.0, 3.0)
    _arrow(ax, 1.9, 1.6, 3.0, 1.6)
    _arrow(ax, 4.8, 4.4, 5.8, 4.4)
    _arrow(ax, 4.8, 3.0, 5.8, 3.0)
    _arrow(ax, 4.8, 1.6, 5.8, 1.6)
    _arrow(ax, 7.4, 4.4, 8.0, 3.4)
    _arrow(ax, 7.4, 3.0, 8.0, 3.0)
    _arrow(ax, 7.4, 1.6, 8.0, 2.6)

    # Annotation
    ax.text(5, 0.4, "Minimum detection scale: stride-8 receptive field",
            ha="center", fontsize=9, style="italic", color="#666666")


def draw_yolo11s_p2(ax):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("(b) YOLO11s-P2-768-stack — proposed (P2 head highlighted)",
                 fontsize=12, pad=8)

    # Input  (768 — emphasized)
    _block(ax, 0.3, 8.2, 1.6, 0.9, "Input\n768×768", C_INPUT,
           fontweight="bold")
    # Backbone stages (same)
    _block(ax, 0.3, 6.8, 1.6, 0.9, "Backbone\nstride-2", C_BACKBONE)
    _block(ax, 0.3, 5.4, 1.6, 0.9, "Backbone\nstride-4 (layer 4)", C_BACKBONE,
           edge="red", lw=2.0)
    _block(ax, 0.3, 4.0, 1.6, 0.9, "Backbone\nstride-8 (layer 6)", C_BACKBONE)
    _block(ax, 0.3, 2.6, 1.6, 0.9, "Backbone\nstride-16 (layer 9)", C_BACKBONE)
    _block(ax, 0.3, 1.2, 1.6, 0.9, "Backbone\nstride-32 (layer 11)", C_BACKBONE)

    # Neck (FPN/PANet) — adds P2 fuse
    _block(ax, 3.0, 5.4, 1.8, 0.9, "Neck (FPN)\nP2 fuse + Concat",
           C_NECK, edge="red", lw=2.0)
    _block(ax, 3.0, 4.0, 1.8, 0.9, "Neck (FPN)\nP3 fuse", C_NECK)
    _block(ax, 3.0, 2.6, 1.8, 0.9, "Neck (FPN)\nP4 fuse", C_NECK)
    _block(ax, 3.0, 1.2, 1.8, 0.9, "Neck (FPN)\nP5 fuse", C_NECK)

    # Detection heads — adds NEW P2 stride-4 head
    _block(ax, 5.8, 5.4, 1.6, 0.9, "Head P2\nstride 4  ★", C_P2_HEAD,
           edge="red", lw=2.5, fontweight="bold")
    _block(ax, 5.8, 4.0, 1.6, 0.9, "Head P3\nstride 8", C_HEAD)
    _block(ax, 5.8, 2.6, 1.6, 0.9, "Head P4\nstride 16", C_HEAD)
    _block(ax, 5.8, 1.2, 1.6, 0.9, "Head P5\nstride 32", C_HEAD)

    # Detect
    _block(ax, 8.0, 3.3, 1.6, 0.9, "Detect\n[P2,P3,P4,P5]", C_OUTPUT,
           fontweight="bold")

    # Arrows
    for y_from, y_to in [(8.2, 7.7), (6.8, 6.3), (5.4, 4.9), (4.0, 3.5),
                          (2.6, 2.1)]:
        _arrow(ax, 1.1, y_from, 1.1, y_to + 0.3)
    _arrow(ax, 1.9, 5.8, 3.0, 5.8, color="red", lw=2.0)
    _arrow(ax, 1.9, 4.4, 3.0, 4.4)
    _arrow(ax, 1.9, 3.0, 3.0, 3.0)
    _arrow(ax, 1.9, 1.6, 3.0, 1.6)
    _arrow(ax, 4.8, 5.8, 5.8, 5.8, color="red", lw=2.0)
    _arrow(ax, 4.8, 4.4, 5.8, 4.4)
    _arrow(ax, 4.8, 3.0, 5.8, 3.0)
    _arrow(ax, 4.8, 1.6, 5.8, 1.6)
    _arrow(ax, 7.4, 5.8, 8.0, 4.2, color="red", lw=2.0)
    _arrow(ax, 7.4, 4.4, 8.0, 3.9)
    _arrow(ax, 7.4, 3.0, 8.0, 3.5)
    _arrow(ax, 7.4, 1.6, 8.0, 3.4)

    # Annotation
    ax.text(5, 0.4,
            "Minimum detection scale: stride-4 receptive field  "
            "(2× spatial fidelity)",
            ha="center", fontsize=9, style="italic", color="#990000",
            fontweight="bold")


def draw_combined():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    draw_yolo11s_vanilla(axes[0])
    draw_yolo11s_p2(axes[1])

    fig.suptitle(
        "Figure 3-2  Architectural contribution of the proposed YOLO11s-P2-768-stack\n"
        "                  (red elements = additions vs YOLO11s baseline)",
        fontsize=13, y=1.02,
    )
    out = FIG / "F3-2_side_by_side.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


def draw_single_p2():
    fig, ax = plt.subplots(figsize=(8, 6))
    draw_yolo11s_p2(ax)
    out = FIG / "F3-2_yolo11s_p2_only.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


def draw_single_vanilla():
    fig, ax = plt.subplots(figsize=(8, 6))
    draw_yolo11s_vanilla(ax)
    out = FIG / "F3-1_yolo11s_vanilla_only.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


if __name__ == "__main__":
    print("=" * 72)
    print("CHAPTER 3 ARCHITECTURE DIAGRAMS")
    print("=" * 72)
    draw_single_vanilla()
    draw_single_p2()
    draw_combined()
    print("\nAll diagrams saved to figures/architecture/")
