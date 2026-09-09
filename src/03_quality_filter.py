"""
SCRIPT 03 — Image Quality Filter (Blur + Exposure)
====================================================

PURPOSE
-------
Remove ONLY truly broken images:
  - Severely blurry (Laplacian variance < 20)
  - Extremely dark (mean intensity < 25)
  - Completely white-out (mean intensity > 230)

DESIGN DECISION (KEY)
---------------------
UAV aerial images are naturally less sharp than ground photos. Using an
aggressive Laplacian threshold (e.g. 60) discards usable frames and hurts
training. We use threshold = 20 to keep UAV-typical frames and only remove
the truly unusable ones.

EXPECTED REMOVAL RATE: 1-5% (vs 30% in earlier aggressive attempts).

I/O
---
Input : dataset_clean/<date>/   (output from Script 02)
Output: dataset_quality/<date>/ (kept good images + matching .txt labels)
Report: eda/quality_filter_report.txt

NOTE
----
We COPY good files into a new folder. Originals in dataset_clean/ are
NEVER deleted. If we want a different threshold, we can re-run safely.
"""
import os
import glob
import shutil
from pathlib import Path

import cv2
from tqdm import tqdm

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "dataset_clean"
DST_ROOT = ROOT / "dataset_quality"
DATES = ["041920", "042320", "042820", "050220", "050720",
         "051320", "051620", "052120"]

BLUR_THR = 20.0   # Laplacian variance threshold — MILD (keeps UAV softness)
DARK_THR = 25     # mean intensity below this = too dark
BRIGHT_THR = 230  # mean intensity above this = white-out

DST_ROOT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# Logger
# ------------------------------------------------------------------
report_lines = []
removed_records = []

def log(msg: str):
    print(msg)
    report_lines.append(msg)


log("=" * 78)
log("IMAGE QUALITY FILTER (Blur + Exposure)")
log("=" * 78)
log(f"Source: {SRC_ROOT}")
log(f"Output: {DST_ROOT}")
log(f"Blur threshold (Laplacian var): < {BLUR_THR}")
log(f"Dark threshold (mean int)     : < {DARK_THR}")
log(f"Bright threshold (mean int)   : > {BRIGHT_THR}")
log("")

kept_total, blur_total, dark_total, bright_total = 0, 0, 0, 0

for d in DATES:
    src = SRC_ROOT / d
    dst = DST_ROOT / d
    dst.mkdir(parents=True, exist_ok=True)

    if not src.exists():
        log(f"[WARN] Missing date folder: {d} — skipping")
        continue

    jpgs = sorted(glob.glob(str(src / "*.jpg")))
    n_kept, n_blur, n_dark, n_bright = 0, 0, 0, 0

    for jpg in tqdm(jpgs, desc=f"  {d}", ncols=80, leave=False):
        img_gray = cv2.imread(jpg, cv2.IMREAD_GRAYSCALE)
        if img_gray is None:
            continue

        lap_var = cv2.Laplacian(img_gray, cv2.CV_64F).var()
        mean_int = float(img_gray.mean())

        # Quality decisions
        if lap_var < BLUR_THR:
            n_blur += 1
            removed_records.append((jpg, "blur", lap_var))
            continue
        if mean_int < DARK_THR:
            n_dark += 1
            removed_records.append((jpg, "dark", mean_int))
            continue
        if mean_int > BRIGHT_THR:
            n_bright += 1
            removed_records.append((jpg, "bright", mean_int))
            continue

        # Image passed — copy + matching label
        shutil.copy2(jpg, dst / os.path.basename(jpg))
        txt = jpg.replace(".jpg", ".txt")
        if os.path.exists(txt):
            shutil.copy2(txt, dst / os.path.basename(txt))
        n_kept += 1

    log(f"[{d}]  kept {n_kept}  blur {n_blur}  dark {n_dark}  bright {n_bright}  (total {len(jpgs)})")
    kept_total += n_kept
    blur_total += n_blur
    dark_total += n_dark
    bright_total += n_bright

# ------------------------------------------------------------------
# Summary
# ------------------------------------------------------------------
removed_total = blur_total + dark_total + bright_total
total = kept_total + removed_total
log("\n" + "=" * 78)
log("SUMMARY")
log("=" * 78)
log(f"Total scanned : {total}")
log(f"Kept          : {kept_total}")
log(f"Removed       : {removed_total}  ({removed_total / max(1, total) * 100:.1f}%)")
log(f"  blur        : {blur_total}")
log(f"  dark        : {dark_total}")
log(f"  bright      : {bright_total}")
log(f"Output        : {DST_ROOT}")

# ------------------------------------------------------------------
# Save report + removed-files CSV
# ------------------------------------------------------------------
ROOT.joinpath("eda").mkdir(exist_ok=True)
with open(ROOT / "eda" / "quality_filter_report.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

import csv
with open(ROOT / "eda" / "quality_removed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["path", "reason", "value"])
    for path, reason, val in removed_records:
        w.writerow([path, reason, f"{val:.2f}"])

log("\nReport: eda/quality_filter_report.txt")
log("Detail: eda/quality_removed.csv")
log("Next step: stratified train/val/test split")
