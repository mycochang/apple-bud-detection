"""
Figure 4-6 — Inference-Stage Progression (no external comparisons)
====================================================================
Shows the cumulative mean-average-precision progression from the
strongest single-seed model through the paradigm-diverse ensemble
and the multi-scale test-time augmentation, with the documented
negative-result SAHI experiments shown to the right in light gray.

This version contains no external reference lines and no comparisons
to prior published work. The figure stands on its own as a record of
the inference-stage progression developed in this thesis.

Output: figures/chapter4/F4-6_inference_progression.png  (300 dpi)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
FIG  = ROOT / "figures" / "chapter4"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 12,
    "legend.fontsize": 9,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# Five stages of the pipeline + two excluded SAHI experiments
stages = [
    ("YOLO11s-P2-768\nseed = 1\n(strongest single)", 0.7124, "#D55E00", "single"),
    ("All-s CNN WBF\nensemble",                      0.6982, "#CC79A7", "regressed"),
    ("Paradigm-diverse\nWBF ensemble",               0.7160, "#56B4E9", "ensemble"),
    ("+ Multi-scale TTA\n(9 streams)",               0.7229, "#009E73", "final"),
    ("SAHI v1\n(excluded)",                          0.6047, "#CCCCCC", "excluded"),
    ("SAHI v2\n(excluded)",                          0.6785, "#CCCCCC", "excluded"),
]

fig, ax = plt.subplots(figsize=(12, 6.2))
x = np.arange(len(stages))
heights = [s[1] for s in stages]
colors  = [s[2] for s in stages]

bars = ax.bar(x, heights, color=colors, edgecolor="black", linewidth=0.7,
              width=0.65)

# Value labels and styling per stage
for i, (label, val, color, tag) in enumerate(stages):
    if tag == "final":
        # Final result — strongest visual treatment
        bars[i].set_edgecolor("#000000")
        bars[i].set_linewidth(2.5)
        ax.text(i, val + 0.014, f"{val:.4f}", ha="center", va="bottom",
                fontsize=12, fontweight="bold", color="#009E73")
        ax.text(i, val + 0.040, "★", ha="center", va="bottom",
                fontsize=20, color="#009E73")
    elif tag == "excluded":
        ax.text(i, val + 0.012, f"{val:.4f}", ha="center", va="bottom",
                fontsize=9, color="gray", style="italic")
    elif tag == "regressed":
        ax.text(i, val + 0.012, f"{val:.4f}", ha="center", va="bottom",
                fontsize=10, color="#990066")
    elif tag == "single":
        ax.text(i, val + 0.012, f"{val:.4f}", ha="center", va="bottom",
                fontsize=10, fontweight="bold", color="#D55E00")
    else:
        ax.text(i, val + 0.012, f"{val:.4f}", ha="center", va="bottom",
                fontsize=10)

# Annotate the +1.05 pp progression from single to final
ax.annotate("", xy=(3, 0.7229), xytext=(0, 0.7124),
            arrowprops=dict(arrowstyle="->", color="#009E73", lw=1.6,
                            connectionstyle="arc3,rad=-0.25"))
ax.text(1.5, 0.7330, "+1.05 pp progression",
        fontsize=10, color="#009E73", fontweight="bold", ha="center")

# Visual separator between pipeline and excluded experiments
ax.axvline(x=3.55, color="#888888", linestyle=":", linewidth=1.0, alpha=0.6)
ax.text(3.55, 0.585, "excluded ⟶", fontsize=8, color="#888888",
        ha="left", style="italic")

ax.set_xticks(x)
ax.set_xticklabels([s[0] for s in stages], fontsize=9.5)
ax.set_ylabel("TEST mAP@0.5", fontsize=12)
ax.set_title("Figure 4-6  Inference-stage progression on the held-out test split",
             pad=14)
ax.set_ylim(0.55, 0.78)
ax.grid(axis="y", alpha=0.3)

# Legend
legend_handles = [
    mpatches.Patch(color="#D55E00",  label="Strongest single seed"),
    mpatches.Patch(color="#CC79A7",  label="Ensemble (regressed)"),
    mpatches.Patch(color="#56B4E9",  label="Paradigm-diverse ensemble"),
    mpatches.Patch(color="#009E73",  label="Final pipeline (★)"),
    mpatches.Patch(color="#CCCCCC",  label="Documented negative result"),
]
ax.legend(handles=legend_handles, loc="lower right", framealpha=0.95)

out = FIG / "F4-6_inference_progression.png"
plt.savefig(out)
plt.close()
print(f"Saved (clean, no comparisons): {out}")
