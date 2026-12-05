"""
Chapter 4 Figure Generator
============================
Generates publication-quality figures for thesis Chapter 4:

  F4-2  Per-class AP@0.5 comparison across the three s-variants
  F4-3  Headline mAP@0.5 + mAP@0.5:0.95 bar chart
  F4-4  P2-head contribution waterfall (YOLO11s → +P2 → +768 → +stack)
  F4-5  Architecture comparison radar (per-class strengths)

All figures saved to figures/chapter4/ at 300 dpi for thesis embedding.
"""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
TBL  = ROOT / "tables"
FIG  = ROOT / "figures" / "chapter4"
FIG.mkdir(parents=True, exist_ok=True)

# Style — consistent across thesis
plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "legend.fontsize": 10,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

CLASSES = ["Dormant", "Silver Tip", "Green Tip",
           "Pink Cluster", "Bloom", "Petal Fall"]

# Color palette — colorblind-safe
COLORS = {
    "YOLOv8s":       "#999999",   # gray   — legacy baseline
    "YOLO11s":       "#E69F00",   # orange — modern baseline
    "YOLO11s-P2":    "#D55E00",   # red    — hero contribution
    "RT-DETR-l":     "#56B4E9",   # blue   — transformer
    "Ensemble":      "#009E73",   # green  — final system
}


def read_csv(path):
    out = {}
    if not path.exists():
        return out
    with open(path) as f:
        for row in csv.reader(f):
            if len(row) >= 2:
                out[row[0]] = row[1]
    return out


def load_results():
    return {
        "YOLOv8s":    read_csv(TBL / "18_yolov8s_baseline.csv"),
        "YOLO11s":    read_csv(TBL / "19_yolo11s_baseline.csv"),
        "YOLO11s-P2": read_csv(TBL / "20_yolo11s_p2_768_stack_seed7.csv"),
    }


# ---------------------------------------------------------------
# Figure 4-2 — Per-class AP@0.5 grouped bar
# ---------------------------------------------------------------
def figure_4_2(results):
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(CLASSES))
    w = 0.27
    for i, (model, color) in enumerate(
        [("YOLOv8s",    COLORS["YOLOv8s"]),
         ("YOLO11s",    COLORS["YOLO11s"]),
         ("YOLO11s-P2", COLORS["YOLO11s-P2"])]
    ):
        vals = [float(results[model].get(f"AP50_{c}", 0)) for c in CLASSES]
        bars = ax.bar(x + (i - 1) * w, vals, w, label=model,
                      color=color, edgecolor="black", linewidth=0.5)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.012,
                    f"{v:.3f}", ha="center", va="bottom",
                    fontsize=8, rotation=0)

    ax.set_xticks(x)
    ax.set_xticklabels(CLASSES, rotation=0)
    ax.set_ylabel("AP@0.5 (TEST split)")
    ax.set_title("Figure 4-2  Per-class AP@0.5 across the s-variant lineup")
    ax.set_ylim(0, 1.0)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left", framealpha=0.95)

    out = FIG / "F4-2_per_class_AP50.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


# ---------------------------------------------------------------
# Figure 4-3 — Headline mAP comparison
# ---------------------------------------------------------------
def figure_4_3(results):
    fig, ax = plt.subplots(figsize=(8, 5))
    models = ["YOLOv8s", "YOLO11s", "YOLO11s-P2"]
    map50  = [float(results[m].get("mAP50", 0))     for m in models]
    map95  = [float(results[m].get("mAP50-95", 0))  for m in models]

    x = np.arange(len(models))
    w = 0.35
    b1 = ax.bar(x - w/2, map50, w, label="mAP@0.5",
                color=COLORS["YOLO11s-P2"], edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x + w/2, map95, w, label="mAP@0.5:0.95",
                color=COLORS["RT-DETR-l"], edgecolor="black", linewidth=0.5)
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.008,
                    f"{b.get_height():.4f}", ha="center", va="bottom", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_ylabel("mAP")
    ax.set_title("Figure 4-3  Headline TEST mAP across the s-variant lineup")
    ax.set_ylim(0, max(max(map50), max(map95)) * 1.18)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left", framealpha=0.95)

    out = FIG / "F4-3_headline_mAP.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


# ---------------------------------------------------------------
# Figure 4-4 — Contribution waterfall
# ---------------------------------------------------------------
def figure_4_4(results):
    """Decompose the gain from YOLOv8s → YOLO11s → YOLO11s-P2."""
    yv8s = float(results["YOLOv8s"].get("mAP50", 0))
    y11s = float(results["YOLO11s"].get("mAP50", 0))
    p2   = float(results["YOLO11s-P2"].get("mAP50", 0))

    fig, ax = plt.subplots(figsize=(9, 5))
    stages = ["YOLOv8s\nbaseline", "YOLO11s\nbaseline",
              "+ P2 head\n+ 768 px\n+ cls=1.5 stack"]
    cum    = [yv8s, y11s, p2]
    delta  = [yv8s, y11s - yv8s, p2 - y11s]
    colors = [COLORS["YOLOv8s"], COLORS["YOLO11s"], COLORS["YOLO11s-P2"]]
    bases  = [0, yv8s, y11s]

    for i, (s, d, c, b) in enumerate(zip(stages, delta, colors, bases)):
        ax.bar(i, d, bottom=b, color=c, edgecolor="black", linewidth=0.6, width=0.6)
        # value label
        ax.text(i, b + d + 0.012, f"{cum[i]:.4f}",
                ha="center", va="bottom", fontsize=10, fontweight="bold")
        # delta label
        if i > 0:
            sign = "+" if d >= 0 else ""
            ax.text(i, b + d / 2, f"{sign}{d:.4f}",
                    ha="center", va="center", fontsize=9, color="white",
                    fontweight="bold")

    ax.set_xticks(range(len(stages)))
    ax.set_xticklabels(stages)
    ax.set_ylabel("TEST mAP@0.5")
    ax.set_title("Figure 4-4  Contribution waterfall: architectural evolution + targeted stack")
    ax.set_ylim(0, p2 * 1.15)
    ax.grid(axis="y", alpha=0.3)

    out = FIG / "F4-4_contribution_waterfall.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


# ---------------------------------------------------------------
# Figure 4-5 — Per-class radar
# ---------------------------------------------------------------
def figure_4_5(results):
    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    angles = np.linspace(0, 2 * np.pi, len(CLASSES), endpoint=False).tolist()
    angles += angles[:1]  # close polygon

    for model, color in [
        ("YOLOv8s",    COLORS["YOLOv8s"]),
        ("YOLO11s",    COLORS["YOLO11s"]),
        ("YOLO11s-P2", COLORS["YOLO11s-P2"]),
    ]:
        vals = [float(results[model].get(f"AP50_{c}", 0)) for c in CLASSES]
        vals += vals[:1]
        ax.plot(angles, vals, color=color, linewidth=2, label=model)
        ax.fill(angles, vals, color=color, alpha=0.12)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(CLASSES)
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8", "1.0"])
    ax.set_title("Figure 4-5  Per-class strength profile of the s-variant lineup",
                 pad=20)
    ax.grid(True, alpha=0.4)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.08), framealpha=0.95)

    out = FIG / "F4-5_per_class_radar.png"
    plt.savefig(out)
    plt.close()
    print(f"  Saved: {out}")


# ---------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 72)
    print("CHAPTER 4 FIGURE GENERATION")
    print("=" * 72)
    res = load_results()
    for k, v in res.items():
        print(f"  Loaded {k}: mAP50 = {v.get('mAP50', '—')}")
    print()
    figure_4_2(res)
    figure_4_3(res)
    figure_4_4(res)
    figure_4_5(res)
    print()
    print("All figures saved to figures/chapter4/")
