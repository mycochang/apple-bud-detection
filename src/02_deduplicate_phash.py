"""
SCRIPT 02 — Perceptual Hash Deduplication
==========================================

PURPOSE
-------
UAV video produces frames that are nearly identical (high temporal correlation).
If near-duplicate frames end up in both train and test sets, model accuracy looks
artificially high. This script removes near-duplicates using perceptual hashing.

ALGORITHM
---------
For each image, compute a 64-bit perceptual hash (pHash). Compare each new image
against all previously-kept hashes within the same date folder. If hamming
distance <= 5 (≈98% visual similarity), discard it.

OUTPUT
------
  dataset_clean/<date>/   ← deduplicated images + matching .txt labels
  eda/dedup_report.txt    ← summary for thesis methodology

EXPECTED REMOVAL RATE
---------------------
0–30% per date depending on UAV flight pattern.
"""
import os
import glob
import shutil
from pathlib import Path

from PIL import Image
import imagehash
from tqdm import tqdm

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "dataset_raw"
DST_ROOT = ROOT / "dataset_clean"
DATES = ["041920", "042320", "042820", "050220", "050720",
         "051320", "051620", "052120"]  # exclude 092520 (holdout, unlabeled)

HASH_THR = 5  # hamming distance threshold; 0 = identical, 5 ≈ 98% similar

DST_ROOT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# Run dedup
# ------------------------------------------------------------------
report_lines = []
def log(msg: str):
    print(msg)
    report_lines.append(msg)


log("=" * 78)
log("PERCEPTUAL HASH DEDUPLICATION")
log("=" * 78)
log(f"Source: {SRC_ROOT}")
log(f"Output: {DST_ROOT}")
log(f"Hamming distance threshold: {HASH_THR}")
log("")

kept_total, removed_total = 0, 0
date_stats = {}

for d in DATES:
    src = SRC_ROOT / d
    dst = DST_ROOT / d
    dst.mkdir(parents=True, exist_ok=True)

    if not src.exists():
        log(f"[WARN] Missing date folder: {d} — skipping")
        continue

    jpgs = sorted(glob.glob(str(src / "*.jpg")))
    log(f"\n[{d}]  scanning {len(jpgs)} frames...")

    kept_hashes = []
    kept_files = []

    for jpg in tqdm(jpgs, desc=f"  {d}", ncols=80, leave=False):
        try:
            h = imagehash.phash(Image.open(jpg))
        except Exception:
            continue

        is_dup = any((h - kh) <= HASH_THR for kh in kept_hashes)
        if not is_dup:
            kept_hashes.append(h)
            kept_files.append(jpg)

    # Copy kept image + label pairs
    for jpg in kept_files:
        shutil.copy2(jpg, dst / os.path.basename(jpg))
        txt = jpg.replace(".jpg", ".txt")
        if os.path.exists(txt):
            shutil.copy2(txt, dst / os.path.basename(txt))

    n_kept = len(kept_files)
    n_removed = len(jpgs) - n_kept
    removed_pct = (n_removed / max(1, len(jpgs))) * 100
    date_stats[d] = (len(jpgs), n_kept, n_removed, removed_pct)
    log(f"  kept {n_kept}  removed {n_removed}  ({removed_pct:.1f}% duplicates)")

    kept_total += n_kept
    removed_total += n_removed

# ------------------------------------------------------------------
# Summary
# ------------------------------------------------------------------
total = kept_total + removed_total
log("\n" + "=" * 78)
log("SUMMARY")
log("=" * 78)
log(f"Total scanned : {total}")
log(f"Kept          : {kept_total}")
log(f"Removed       : {removed_total}  ({removed_total / max(1, total) * 100:.1f}%)")
log(f"Output        : {DST_ROOT}")

# ------------------------------------------------------------------
# Save report
# ------------------------------------------------------------------
ROOT.joinpath("eda").mkdir(exist_ok=True)
with open(ROOT / "eda" / "dedup_report.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

log("\nReport saved: eda/dedup_report.txt")
log("Next step: blur/exposure quality filter")
