"""
SCRIPT 04 — Stratified Train/Val/Test Split (70/15/15)
========================================================

PURPOSE
-------
Split the cleaned dataset into train / val / test with stratification by
rarest class. This guarantees that even severely under-represented classes
(Dormant, Silver Tip) appear proportionally in every split.

ALGORITHM
---------
1. For each labeled image, find the SET of class IDs in its labels.
2. Use the RAREST class (lowest global frequency) as stratification key.
3. Within each stratification bucket, randomly split 70/15/15.

OUTPUTS
-------
  dataset_split/images/train/   ← training images
  dataset_split/images/val/     ← validation images
  dataset_split/images/test/    ← test images (held out)
  dataset_split/labels/{train,val,test}/  ← matching .txt labels
  configs/data.yaml             ← YOLO data config
  tables/split_summary.md       ← THESIS Table 3-3 (split balance)
  eda/split_class_balance.png   ← THESIS Figure 3-4 (per-split class balance)

WHY 70/15/15 (NOT 70/20/10)
---------------------------
Equal val and test sizes = symmetric model selection vs final report.
Larger test set → less noisy final mAP measurement.
"""
import os
import glob
import random
import shutil
from pathlib import Path
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "dataset_quality"
DST_ROOT = ROOT / "dataset_split"
DATES = ["041920", "042320", "042820", "050220", "050720",
         "051320", "051620", "052120"]

NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}

TRAIN_R = 0.70
VAL_R = 0.15
SEED = 42

random.seed(SEED)

# ------------------------------------------------------------------
# Prepare output folders
# ------------------------------------------------------------------
for split in ("train", "val", "test"):
    (DST_ROOT / "images" / split).mkdir(parents=True, exist_ok=True)
    (DST_ROOT / "labels" / split).mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# Collect all images and their class sets
# ------------------------------------------------------------------
print("Scanning images...")
records = []  # list of (jpg_path, txt_path, set_of_classes)
for d in DATES:
    src = SRC_ROOT / d
    if not src.exists():
        continue
    for jpg in sorted(glob.glob(str(src / "*.jpg"))):
        txt = jpg.replace(".jpg", ".txt")
        if not os.path.exists(txt):
            continue
        classes = set()
        with open(txt, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) == 5:
                    try:
                        classes.add(int(parts[0]))
                    except ValueError:
                        pass
        if not classes:
            continue
        records.append((jpg, txt, classes))

print(f"Total labeled images: {len(records)}")

# ------------------------------------------------------------------
# Compute global class frequency to determine rarest-per-image
# ------------------------------------------------------------------
global_count = Counter()
for _, _, classes in records:
    for c in classes:
        global_count[c] += 1

print("\nGlobal class image-frequency (#images containing class):")
for c in sorted(global_count):
    print(f"  class {c} ({NAMES.get(c, '?'):14}): {global_count[c]:5d} images")

# ------------------------------------------------------------------
# Bucket by rarest class
# ------------------------------------------------------------------
buckets = defaultdict(list)
for jpg, txt, classes in records:
    rarest = min(classes, key=lambda c: global_count[c])
    buckets[rarest].append((jpg, txt))

# ------------------------------------------------------------------
# Stratified random split
# ------------------------------------------------------------------
splits = {"train": [], "val": [], "test": []}
print("\nStratified split by rarest class:")
for c, items in sorted(buckets.items()):
    random.shuffle(items)
    n = len(items)
    n_train = int(n * TRAIN_R)
    n_val = int(n * VAL_R)
    splits["train"] += items[:n_train]
    splits["val"]   += items[n_train:n_train + n_val]
    splits["test"]  += items[n_train + n_val:]
    n_test = n - n_train - n_val
    print(f"  rarest={c} ({NAMES.get(c, '?'):14}): "
          f"total={n:4d}  train={n_train:4d}  val={n_val:4d}  test={n_test:4d}")

# ------------------------------------------------------------------
# Copy files into split folders
# ------------------------------------------------------------------
print("\nCopying files...")
for split, items in splits.items():
    random.shuffle(items)
    for jpg, txt in items:
        shutil.copy2(jpg, DST_ROOT / "images" / split / os.path.basename(jpg))
        shutil.copy2(txt, DST_ROOT / "labels" / split / os.path.basename(txt))

# ------------------------------------------------------------------
# Per-split class balance
# ------------------------------------------------------------------
def count_per_class(split_dir):
    c = Counter()
    for txt in glob.glob(str(DST_ROOT / "labels" / split_dir / "*.txt")):
        with open(txt, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) == 5:
                    try:
                        c[int(parts[0])] += 1
                    except ValueError:
                        pass
    return c


train_c = count_per_class("train")
val_c   = count_per_class("val")
test_c  = count_per_class("test")

print("\n" + "=" * 78)
print("SPLIT CLASS BALANCE (instances per class)")
print("=" * 78)
print(f"{'Class':<14}{'Train':>10}{'Val':>10}{'Test':>10}")
for c in sorted(set(train_c) | set(val_c) | set(test_c)):
    name = NAMES.get(c, str(c))
    print(f"{name:<14}{train_c[c]:>10}{val_c[c]:>10}{test_c[c]:>10}")

n_train = len(splits["train"])
n_val   = len(splits["val"])
n_test  = len(splits["test"])
print(f"\nImages: train={n_train}  val={n_val}  test={n_test}  total={n_train + n_val + n_test}")

# ------------------------------------------------------------------
# THESIS TABLE 3-3 — split summary markdown
# ------------------------------------------------------------------
ROOT.joinpath("tables").mkdir(exist_ok=True)
with open(ROOT / "tables" / "split_summary.md", "w", encoding="utf-8") as f:
    f.write("# Table 3-3: Train / Val / Test Split (Stratified Random, 70/15/15)\n\n")
    f.write("## Image Counts\n\n")
    f.write("| Split | Images | Percentage |\n")
    f.write("|:------|------:|-----------:|\n")
    total = n_train + n_val + n_test
    f.write(f"| Train | {n_train:,} | {n_train/total*100:.1f}% |\n")
    f.write(f"| Val   | {n_val:,} | {n_val/total*100:.1f}% |\n")
    f.write(f"| Test  | {n_test:,} | {n_test/total*100:.1f}% |\n")
    f.write(f"| **Total** | **{total:,}** | **100.0%** |\n\n")

    f.write("## Per-Split Class Distribution (instances)\n\n")
    f.write("| Class | Train | Val | Test |\n")
    f.write("|:------|------:|----:|-----:|\n")
    for c in sorted(set(train_c) | set(val_c) | set(test_c)):
        name = NAMES.get(c, str(c))
        f.write(f"| {name} | {train_c[c]:,} | {val_c[c]:,} | {test_c[c]:,} |\n")

# ------------------------------------------------------------------
# THESIS FIGURE 3-4 — per-split class balance bar chart
# ------------------------------------------------------------------
import numpy as np
classes = sorted(set(train_c) | set(val_c) | set(test_c))
labels = [NAMES.get(c, str(c)) for c in classes]
x = np.arange(len(labels))
w = 0.27

fig, ax = plt.subplots(figsize=(10, 4.8))
ax.bar(x - w, [train_c[c] for c in classes], width=w, label="Train", color="#3a7eb6", edgecolor="black")
ax.bar(x,     [val_c[c]   for c in classes], width=w, label="Val",   color="#f0a830", edgecolor="black")
ax.bar(x + w, [test_c[c]  for c in classes], width=w, label="Test",  color="#5cb85c", edgecolor="black")
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=15)
ax.set_ylabel("Instances", fontsize=12)
ax.set_title("Class Distribution Across Train / Val / Test Splits", fontsize=13, fontweight="bold")
ax.set_yscale("log")
ax.legend()
plt.tight_layout()
plt.savefig(ROOT / "figures" / "split_class_balance.png", dpi=200)
plt.close()

# ------------------------------------------------------------------
# Generate configs/data.yaml
# ------------------------------------------------------------------
ROOT.joinpath("configs").mkdir(exist_ok=True)
yaml_text = f"""# Apple Flower Bud Detection - Stratified 70/15/15 split
# Generated by scripts/04_stratified_split.py
path: {DST_ROOT.as_posix()}
train: images/train
val: images/val
test: images/test

nc: 6

names:
  0: Dormant
  1: Silver Tip
  2: Green Tip
  3: Pink Cluster
  4: Bloom
  5: Petal Fall
"""
(ROOT / "configs" / "data.yaml").write_text(yaml_text, encoding="utf-8")

print("\n" + "=" * 78)
print("STEP 6 COMPLETE")
print("=" * 78)
print(f"  Dataset folder : {DST_ROOT}")
print(f"  YOLO config    : configs/data.yaml")
print(f"  Thesis table   : tables/split_summary.md")
print(f"  Thesis figure  : figures/split_class_balance.png")
print("\nNext step: train YOLOv8m baseline overnight")
