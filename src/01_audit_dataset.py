"""
SCRIPT 01 — Raw Dataset Audit (Apple Flower Bud Detection)
==========================================================

PURPOSE
-------
Inspect the raw 9-folder dataset and produce thesis-ready outputs:
  1. Per-date statistics (image count, box count, class distribution)
  2. Overall class balance (severe imbalance check)
  3. Bounding box size distribution (small/medium/large per COCO)
  4. Suspicious annotation flags (huge/tiny/extreme aspect ratio)
  5. Missing-label detection (092520 expected to have no labels)

OUTPUTS (will be auto-saved)
----------------------------
  eda/audit_report.txt              -> human-readable summary (cite in thesis)
  eda/suspicious_annotations.csv    -> list of likely mistakes
  figures/class_distribution.png    -> THESIS Figure 3-2
  figures/bbox_size_histogram.png   -> THESIS Figure 3-3
  tables/class_distribution.md      -> THESIS Table 3-1
  tables/dataset_summary.md         -> THESIS Table 3-2

HOW TO RUN
----------
  cd C:\\AppleBud_MasterThesis
  .\\venv\\Scripts\\activate
  python scripts/01_audit_dataset.py
"""
import os
import glob
import csv
from pathlib import Path
from collections import defaultdict, Counter

import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend (saves PNG without GUI)
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "dataset_raw"
DATES = ["041920", "042320", "042820", "050220", "050720",
         "051320", "051620", "052120", "092520"]

# Class names (apple flower bud phenology stages)
NAMES = {
    0: "Dormant",
    1: "Silver Tip",
    2: "Green Tip",
    3: "Pink Cluster",
    4: "Bloom",
    5: "Petal Fall",
}

EDA_DIR = ROOT / "eda"
FIG_DIR = (ROOT / "results" / "figures") if (ROOT / "results" / "figures").exists() else (ROOT / "figures")
TBL_DIR = ROOT / "tables"
EDA_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)
TBL_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# Logger that writes to console + report file
# ------------------------------------------------------------------
report_lines = []
def log(msg: str):
    print(msg)
    report_lines.append(msg)


# ------------------------------------------------------------------
# Audit
# ------------------------------------------------------------------
log("=" * 78)
log("APPLE FLOWER BUD DATASET — RAW AUDIT REPORT")
log("=" * 78)

total_imgs, total_boxes = 0, 0
date_class_counts = defaultdict(Counter)
date_image_counts = {}
date_box_counts = {}
all_box_areas = []
all_box_aspects = []
suspicious = []
unlabeled_dates = []

for d in DATES:
    src = RAW_DIR / d
    if not src.exists():
        log(f"\n[WARN] Missing date folder: {d}")
        continue

    jpgs = sorted(glob.glob(str(src / "*.jpg")))
    n_img = len(jpgs)
    n_box = 0
    n_empty = 0

    for jpg in jpgs:
        txt = jpg.replace(".jpg", ".txt")
        if not os.path.exists(txt):
            n_empty += 1
            continue

        try:
            with open(txt, "r", encoding="utf-8") as f:
                lines = [ln.strip() for ln in f.readlines() if ln.strip()]
        except Exception as e:
            log(f"[WARN] Failed to read {txt}: {e}")
            continue

        if not lines:
            n_empty += 1
            continue

        for ln in lines:
            parts = ln.split()
            if len(parts) != 5:
                continue
            try:
                c = int(parts[0])
                cx, cy, w, h = map(float, parts[1:])
            except ValueError:
                continue

            date_class_counts[d][c] += 1
            n_box += 1
            area = w * h
            all_box_areas.append(area)
            if h > 0:
                all_box_aspects.append(w / h)

            # Suspicious annotation flags
            if area > 0.25:
                suspicious.append((jpg, "huge_box", area))
            elif area < 1e-5:
                suspicious.append((jpg, "tiny_box", area))
            if h > 0 and (w / h > 8 or h / w > 8):
                suspicious.append((jpg, "extreme_aspect", w / h))

    date_image_counts[d] = n_img
    date_box_counts[d] = n_box
    total_imgs += n_img
    total_boxes += n_box

    if n_box == 0 and n_img > 0:
        unlabeled_dates.append(d)
        log(f"\n[{d}]  images={n_img:5d}  boxes={n_box:6d}  → UNLABELED (holdout candidate)")
    else:
        log(f"\n[{d}]  images={n_img:5d}  boxes={n_box:6d}  empty_label_imgs={n_empty}")
        for c in sorted(date_class_counts[d]):
            log(f"        class {c} ({NAMES.get(c, '?'):14}): {date_class_counts[d][c]:6d}")

log("\n" + "=" * 78)
log(f"TOTAL: {total_imgs} images   {total_boxes} boxes")
log("=" * 78)

# ------------------------------------------------------------------
# Overall class balance
# ------------------------------------------------------------------
overall = Counter()
for d in DATES:
    overall.update(date_class_counts[d])

total_b = sum(overall.values()) or 1
log("\nOVERALL CLASS DISTRIBUTION:")
for c in sorted(overall):
    pct = overall[c] / total_b * 100
    log(f"  class {c} ({NAMES.get(c, '?'):14}): {overall[c]:6d}  ({pct:5.2f}%)")

if overall:
    mn = min(overall.values())
    mx = max(overall.values())
    log(f"\nImbalance ratio (max / min) = {mx / mn:.1f}x")
    if mx / mn > 50:
        log("  → SEVERE class imbalance (will require careful handling)")
    elif mx / mn > 10:
        log("  → SIGNIFICANT class imbalance")

# ------------------------------------------------------------------
# COCO-style bbox size groups
# ------------------------------------------------------------------
if all_box_areas:
    areas = np.array(all_box_areas)
    # In normalized YOLO format; convert thresholds for 1920x1080 image
    small_thr = 1024 / (1920 * 1080)       # 32 x 32 px
    medium_thr = 9216 / (1920 * 1080)      # 96 x 96 px
    n_s = int((areas < small_thr).sum())
    n_m = int(((areas >= small_thr) & (areas < medium_thr)).sum())
    n_l = int((areas >= medium_thr).sum())

    log("\nBBOX SIZE DISTRIBUTION (COCO definition, 1920x1080):")
    log(f"  small  (<32x32 px) : {n_s:6d}  ({n_s / len(areas) * 100:5.2f}%)")
    log(f"  medium (<96x96 px) : {n_m:6d}  ({n_m / len(areas) * 100:5.2f}%)")
    log(f"  large            : {n_l:6d}  ({n_l / len(areas) * 100:5.2f}%)")

# ------------------------------------------------------------------
# Suspicious annotations
# ------------------------------------------------------------------
log(f"\nSUSPICIOUS ANNOTATIONS: {len(suspicious)}")
with open(EDA_DIR / "suspicious_annotations.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["path", "reason", "value"])
    for jpg, kind, val in suspicious:
        w.writerow([jpg, kind, f"{val:.4f}"])

# ------------------------------------------------------------------
# THESIS FIGURE 3-2 — Class distribution bar chart
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.5))
classes = sorted(overall.keys())
counts = [overall[c] for c in classes]
labels = [NAMES.get(c, str(c)) for c in classes]
bars = ax.bar(labels, counts,
              color=["#3a3a3a", "#7a7a7a", "#5cb85c", "#e8a0d0", "#f0883e", "#9c8fbf"],
              edgecolor="black", linewidth=0.7)
for b, n in zip(bars, counts):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() * 1.01,
            f"{n:,}", ha="center", va="bottom", fontsize=10, fontweight="bold")
ax.set_ylabel("Number of instances", fontsize=12)
ax.set_xlabel("Phenology stage", fontsize=12)
ax.set_title("Apple Flower Bud — Class Distribution (8 labeled dates)", fontsize=13, fontweight="bold")
ax.set_yscale("log")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(FIG_DIR / "class_distribution.png", dpi=200)
plt.close()

# ------------------------------------------------------------------
# THESIS FIGURE 3-3 — Bounding box size histogram
# ------------------------------------------------------------------
if all_box_areas:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    side_lengths = np.sqrt(areas) * 1920  # approx side in pixels
    ax.hist(side_lengths, bins=60, color="steelblue", edgecolor="black", linewidth=0.5)
    ax.axvline(32, color="red", ls="--", lw=2, label="COCO small threshold (32 px)")
    ax.axvline(96, color="green", ls="--", lw=2, label="COCO medium threshold (96 px)")
    ax.set_xlabel("Bounding box equivalent side length (pixels @ 1920x1080)", fontsize=12)
    ax.set_ylabel("Count", fontsize=12)
    ax.set_title("Apple Flower Bud — Bounding Box Size Distribution", fontsize=13, fontweight="bold")
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "bbox_size_histogram.png", dpi=200)
    plt.close()

# ------------------------------------------------------------------
# THESIS TABLE 3-1 — Class distribution markdown table
# ------------------------------------------------------------------
with open(TBL_DIR / "class_distribution.md", "w", encoding="utf-8") as f:
    f.write("# Table 3-1: Class Distribution (8 Labeled Dates)\n\n")
    f.write("| Class ID | Class Name | Instances | Percentage |\n")
    f.write("|:--------:|:-----------|----------:|-----------:|\n")
    for c in classes:
        pct = overall[c] / total_b * 100
        f.write(f"| {c} | {NAMES.get(c, '?')} | {overall[c]:,} | {pct:.2f}% |\n")
    f.write(f"| **Total** | — | **{total_b:,}** | **100.00%** |\n\n")
    if overall:
        f.write(f"\n*Imbalance ratio (max/min) = {mx / mn:.1f}x*\n")

# ------------------------------------------------------------------
# THESIS TABLE 3-2 — Per-date dataset summary
# ------------------------------------------------------------------
with open(TBL_DIR / "dataset_summary.md", "w", encoding="utf-8") as f:
    f.write("# Table 3-2: Per-Date Dataset Summary\n\n")
    f.write("| Date | Images | Boxes | Status |\n")
    f.write("|:-----|-------:|------:|:-------|\n")
    for d in DATES:
        n_img = date_image_counts.get(d, 0)
        n_box = date_box_counts.get(d, 0)
        status = "Holdout (unlabeled)" if d in unlabeled_dates else "Labeled"
        f.write(f"| {d} | {n_img:,} | {n_box:,} | {status} |\n")
    f.write(f"| **Total** | **{total_imgs:,}** | **{total_boxes:,}** | — |\n")

# ------------------------------------------------------------------
# Save full audit report
# ------------------------------------------------------------------
with open(EDA_DIR / "audit_report.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

log("\n" + "=" * 78)
log("AUDIT COMPLETE — outputs ready for thesis Chapter 3.1")
log("=" * 78)
log(f"  eda/audit_report.txt              -> read me first")
log(f"  eda/suspicious_annotations.csv    -> review by hand")
log(f"  figures/class_distribution.png    -> THESIS Figure 3-2")
log(f"  figures/bbox_size_histogram.png   -> THESIS Figure 3-3")
log(f"  tables/class_distribution.md      -> THESIS Table 3-1")
log(f"  tables/dataset_summary.md         -> THESIS Table 3-2")
if unlabeled_dates:
    log(f"\n  Unlabeled holdout dates: {unlabeled_dates}  (will move later)")
