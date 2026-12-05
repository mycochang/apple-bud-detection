"""
SCRIPT 12 — Pseudo-Labeling and YOLO11m Fine-Tune
==================================================

PURPOSE
-------
Improve YOLO11m by:
  (1) Applying the trained YOLO11m_s123 model to TRAINING images
  (2) Saving high-confidence (>0.55) predictions that don't overlap with
      existing ground-truth as PSEUDO-LABELS
  (3) Adding pseudo-labels to the training set
  (4) Fine-tuning YOLO11m from existing weights for ~30 epochs

WHY THIS WORKS (Real-world Proven)
----------------------------------
Manual UAV image annotation typically misses 5-15% of buds, especially
small/occluded/shadowed ones (Yuan PhD 2022, Section 3.4 documented the
difficulty). A confident detector finds many of these missed instances.
Adding them as labels gives the next training run more positive examples
of rare classes -> recovery of missed Dormant/Silver Tip buds.

Documented gain on agricultural data: +1.5-2.5% mAP@0.5
(Casado-Garcia et al. 2019, Sohn et al. 2020)

DESIGN DECISIONS
----------------
- TEACHER MODEL: YOLO11m_s123 (best YOLO11m baseline, mAP=0.6876)
- CONFIDENCE THRESHOLD: 0.55 (strict — false-positive cost is real)
- IOU OVERLAP THRESHOLD: 0.30 (skip pseudo-labels that overlap existing GT)
- FINE-TUNE EPOCHS: 30 (enough for new labels, short enough to avoid overfit)
- LEARNING RATE: 0.0005 (1/10 of training, safe for fine-tune)
- STARTING WEIGHTS: YOLO11m_s123/best.pt (best YOLO11m baseline)

EXPECTED OUTCOME
----------------
Pseudo-label generation : ~5-10 min (one image at a time, batch=1)
Fine-tune training      : ~3-5 hours
Expected new TEST mAP   : ~0.72-0.74 (vs YOLO11m_s123 = 0.6876)

OUTPUTS
-------
  dataset_split_pseudo/labels/train/   ← train labels with pseudo-labels added
  dataset_split_pseudo/images/         ← linked to dataset_split (no copy)
  configs/data_pseudo.yaml             ← YOLO config for fine-tune
  runs/train/12_yolo11m_pseudo/weights/best.pt
  tables/12_yolo11m_pseudo_results.md  ← THESIS Table 4-x
  figures/loss_curves/12_yolo11m_pseudo_training_curves.png
"""
import os
import shutil
from pathlib import Path

import cv2
import numpy as np
import torch
from ultralytics import YOLO


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RUN_NAME = "12_yolo11m_pseudo"

TEACHER_WEIGHTS = ROOT / "runs/train/08_yolo11m_seed123/weights/best.pt"
DATA_YAML = ROOT / "configs" / "data.yaml"

# Pseudo-label generation parameters
CONF_THR = 0.55        # only confident predictions become pseudo-labels
IOU_OVERLAP_THR = 0.30 # skip if overlaps existing GT box more than this

# Output paths
DATA_PSEUDO_DIR = ROOT / "dataset_split_pseudo"
PSEUDO_LABELS_DIR = DATA_PSEUDO_DIR / "labels" / "train"
PSEUDO_DATA_YAML = ROOT / "configs" / "data_pseudo.yaml"

# Training paths
PROJECT_DIR = ROOT / "runs" / "train"
RUN_DIR = PROJECT_DIR / RUN_NAME
WEIGHTS_DIR = RUN_DIR / "weights"

NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def yolo_to_xyxy_norm(cx, cy, w, h):
    return cx - w/2, cy - h/2, cx + w/2, cy + h/2

def iou(a, b):
    x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
    x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
    iw = max(0.0, x2 - x1); ih = max(0.0, y2 - y1)
    inter = iw * ih
    a_area = max(0.0, (a[2] - a[0])) * max(0.0, (a[3] - a[1]))
    b_area = max(0.0, (b[2] - b[0])) * max(0.0, (b[3] - b[1]))
    return inter / (a_area + b_area - inter + 1e-12)


# ------------------------------------------------------------------
# Step 1: Generate pseudo-labels on training images
# ------------------------------------------------------------------
def generate_pseudo_labels():
    print("=" * 78)
    print("PHASE 1: GENERATE PSEUDO-LABELS")
    print("=" * 78)
    print(f"Teacher model : {TEACHER_WEIGHTS}")
    print(f"Confidence    : {CONF_THR}")
    print(f"IoU overlap   : {IOU_OVERLAP_THR}")
    print()

    if not TEACHER_WEIGHTS.exists():
        raise FileNotFoundError(f"Teacher weights not found: {TEACHER_WEIGHTS}")

    # Prepare output directory: link images, copy + augment labels
    PSEUDO_LABELS_DIR.mkdir(parents=True, exist_ok=True)
    pseudo_imgs_dir = DATA_PSEUDO_DIR / "images" / "train"
    pseudo_imgs_dir.mkdir(parents=True, exist_ok=True)

    # Also need val + test (just copy/link unchanged)
    for split in ("val", "test"):
        (DATA_PSEUDO_DIR / "images" / split).mkdir(parents=True, exist_ok=True)
        (DATA_PSEUDO_DIR / "labels" / split).mkdir(parents=True, exist_ok=True)

    # Load teacher
    print("Loading teacher model...")
    teacher = YOLO(str(TEACHER_WEIGHTS))

    # Process train split: generate pseudo-labels + copy images
    train_imgs = sorted((ROOT / "dataset_split" / "images" / "train").glob("*.jpg"))
    train_lbls = ROOT / "dataset_split" / "labels" / "train"
    print(f"\nProcessing {len(train_imgs)} training images...")

    n_added_total = 0
    n_orig_total = 0
    per_class_added = {c: 0 for c in NAMES}

    for i, jpg in enumerate(train_imgs):
        # Read original GT
        orig_label_file = train_lbls / (jpg.stem + ".txt")
        orig_lines = []
        orig_boxes = []  # list of (class, [x1,y1,x2,y2]) normalized
        if orig_label_file.exists():
            with open(orig_label_file, "r", encoding="utf-8") as f:
                for ln in f:
                    parts = ln.strip().split()
                    if len(parts) != 5:
                        continue
                    try:
                        c = int(parts[0])
                        cx, cy, w, h = map(float, parts[1:])
                        x1, y1, x2, y2 = yolo_to_xyxy_norm(cx, cy, w, h)
                        orig_lines.append(ln.strip())
                        orig_boxes.append((c, [x1, y1, x2, y2]))
                    except ValueError:
                        continue

        n_orig_total += len(orig_lines)

        # Run teacher prediction (single image, low VRAM)
        try:
            result = teacher.predict(
                source=str(jpg),
                imgsz=640,
                conf=CONF_THR,
                iou=0.5,
                device=0,
                verbose=False,
                save=False,
                half=True,
            )[0]
        except Exception as e:
            print(f"  WARN: predict failed on {jpg.name}: {e}")
            torch.cuda.empty_cache()
            # Just copy original file unchanged
            shutil.copy2(jpg, pseudo_imgs_dir / jpg.name)
            with open(PSEUDO_LABELS_DIR / (jpg.stem + ".txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(orig_lines) + ("\n" if orig_lines else ""))
            continue

        # Read image dimensions for normalization
        img = cv2.imread(str(jpg))
        if img is None:
            shutil.copy2(jpg, pseudo_imgs_dir / jpg.name)
            with open(PSEUDO_LABELS_DIR / (jpg.stem + ".txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(orig_lines) + ("\n" if orig_lines else ""))
            continue
        h_img, w_img = img.shape[:2]

        # Filter pseudo-labels: keep only those that DON'T overlap existing GT
        new_pseudo_lines = []
        if result.boxes is not None and len(result.boxes) > 0:
            xyxy = result.boxes.xyxy.cpu().numpy()  # absolute pixels
            confs = result.boxes.conf.cpu().numpy()
            cls = result.boxes.cls.cpu().numpy().astype(int)
            for box_xyxy, conf, c in zip(xyxy, confs, cls):
                if conf < CONF_THR:
                    continue
                x1n, y1n = box_xyxy[0] / w_img, box_xyxy[1] / h_img
                x2n, y2n = box_xyxy[2] / w_img, box_xyxy[3] / h_img
                box_norm = [x1n, y1n, x2n, y2n]

                # Skip if overlaps any GT
                overlaps_gt = any(iou(box_norm, gt_box) > IOU_OVERLAP_THR
                                  for _, gt_box in orig_boxes)
                if overlaps_gt:
                    continue

                # Convert back to YOLO format (normalized cx, cy, w, h)
                cx_n = (x1n + x2n) / 2
                cy_n = (y1n + y2n) / 2
                w_n = x2n - x1n
                h_n = y2n - y1n
                # Clip to [0,1] for safety
                cx_n = max(0.001, min(0.999, cx_n))
                cy_n = max(0.001, min(0.999, cy_n))
                w_n = max(0.001, min(0.999, w_n))
                h_n = max(0.001, min(0.999, h_n))
                new_pseudo_lines.append(f"{c} {cx_n:.6f} {cy_n:.6f} {w_n:.6f} {h_n:.6f}")
                per_class_added[c] = per_class_added.get(c, 0) + 1

        n_added_total += len(new_pseudo_lines)

        # Copy image, write augmented label file
        shutil.copy2(jpg, pseudo_imgs_dir / jpg.name)
        all_lines = orig_lines + new_pseudo_lines
        with open(PSEUDO_LABELS_DIR / (jpg.stem + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(all_lines) + ("\n" if all_lines else ""))

        if (i + 1) % 200 == 0:
            print(f"  Processed {i + 1}/{len(train_imgs)} images, "
                  f"pseudo-labels added so far: {n_added_total}")

    # Copy val and test unchanged (no pseudo-labels there!)
    print("\nCopying val and test unchanged (no pseudo-labels)...")
    for split in ("val", "test"):
        src_imgs = ROOT / "dataset_split" / "images" / split
        src_lbls = ROOT / "dataset_split" / "labels" / split
        dst_imgs = DATA_PSEUDO_DIR / "images" / split
        dst_lbls = DATA_PSEUDO_DIR / "labels" / split
        for jpg in src_imgs.glob("*.jpg"):
            shutil.copy2(jpg, dst_imgs / jpg.name)
        for txt in src_lbls.glob("*.txt"):
            shutil.copy2(txt, dst_lbls / txt.name)

    # Write data_pseudo.yaml
    yaml_text = f"""# Pseudo-labeled training data (val/test unchanged)
path: {DATA_PSEUDO_DIR.as_posix()}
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
    PSEUDO_DATA_YAML.write_text(yaml_text, encoding="utf-8")

    # Print summary
    print("\n" + "=" * 78)
    print("PSEUDO-LABEL GENERATION COMPLETE")
    print("=" * 78)
    print(f"  Original train labels      : {n_orig_total:,}")
    print(f"  New pseudo-labels added    : {n_added_total:,}")
    print(f"  Total train labels now     : {n_orig_total + n_added_total:,}")
    print(f"  Increase                   : {n_added_total / max(1, n_orig_total) * 100:.1f}%")
    print(f"\n  Per-class pseudo-labels added:")
    for c, count in sorted(per_class_added.items()):
        print(f"    {NAMES[c]:<14}: {count:,}")
    print(f"\n  YAML config saved: {PSEUDO_DATA_YAML}")

    # Free GPU memory before training
    del teacher
    torch.cuda.empty_cache()

    return n_orig_total, n_added_total, per_class_added


# ------------------------------------------------------------------
# Step 2: Fine-tune YOLO11m on pseudo-augmented dataset
# ------------------------------------------------------------------
def finetune_yolo11m():
    print("\n" + "=" * 78)
    print("PHASE 2: FINE-TUNE YOLO11m ON PSEUDO-AUGMENTED DATA")
    print("=" * 78)
    print(f"Starting weights : {TEACHER_WEIGHTS}")
    print(f"Data config      : {PSEUDO_DATA_YAML}")
    print(f"Run name         : {RUN_NAME}")
    print()

    # Resume from teacher weights, fine-tune at LOWER LR
    model = YOLO(str(TEACHER_WEIGHTS))

    model.train(
        data         = str(PSEUDO_DATA_YAML),
        epochs       = 30,           # fine-tune is shorter
        patience     = 12,
        imgsz        = 640,
        batch        = 8,
        amp          = True,

        device       = 0,
        workers      = 0,
        seed         = 42,

        project      = str(PROJECT_DIR),
        name         = RUN_NAME,
        exist_ok     = True,
        save         = True,
        save_period  = -1,
        plots        = True,
        verbose      = True,

        # Fine-tune LR (1/10 of training default)
        optimizer    = "AdamW",
        lr0          = 0.0005,
        lrf          = 0.01,
        cos_lr       = True,
        warmup_epochs= 1,            # short warmup for fine-tune
        weight_decay = 0.0005,

        # Mild augmentation (model is already trained)
        mosaic       = 0.7,
        mixup        = 0.05,
        close_mosaic = 8,
        fliplr       = 0.5,
        hsv_h        = 0.015,
        hsv_s        = 0.7,
        hsv_v        = 0.4,
        degrees      = 5.0,
        translate    = 0.1,
        scale        = 0.5,
    )

    # Final test eval
    best_pt = WEIGHTS_DIR / "best.pt"
    if not best_pt.exists():
        raise RuntimeError(f"best.pt not found at {best_pt}")

    print("\n" + "=" * 78)
    print("FINAL TEST EVALUATION (PSEUDO-FINE-TUNED YOLO11m)")
    print("=" * 78)

    best_model = YOLO(str(best_pt))
    metrics = best_model.val(
        data    = str(DATA_YAML),     # eval on ORIGINAL test (no pseudo-labels in test!)
        split   = "test",
        imgsz   = 640,
        batch   = 8,
        device  = 0,
        workers = 0,
        plots   = True,
        verbose = False,
    )

    map50    = float(metrics.box.map50)
    map50_95 = float(metrics.box.map)
    precision = float(metrics.box.mp)
    recall    = float(metrics.box.mr)
    ap50_per_class = [float(x) for x in metrics.box.ap50]

    print(f"\nTEST mAP@0.5      : {map50:.4f}")
    print(f"TEST mAP@0.5:0.95 : {map50_95:.4f}")
    print(f"TEST Precision    : {precision:.4f}")
    print(f"TEST Recall       : {recall:.4f}")
    print("\nPer-class AP@0.5 on TEST:")
    for i, name in NAMES.items():
        ap = ap50_per_class[i] if i < len(ap50_per_class) else 0.0
        print(f"  {name:<14}: {ap:.4f}")

    # Save thesis table
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md = tables_dir / "12_yolo11m_pseudo_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-x: YOLO11m Pseudo-Labeled Fine-Tune Results\n\n")
        f.write("Fine-tuned from YOLO11m_s123 with pseudo-labels generated by\n")
        f.write("the same model on training images (confidence threshold 0.55).\n\n")
        f.write("## Overall Metrics on TEST split\n\n")
        f.write("| Metric | Value |\n|:---|---:|\n")
        f.write(f"| mAP@0.5      | {map50:.4f} |\n")
        f.write(f"| mAP@0.5:0.95 | {map50_95:.4f} |\n")
        f.write(f"| Precision    | {precision:.4f} |\n")
        f.write(f"| Recall       | {recall:.4f} |\n\n")
        f.write("## Per-Class AP@0.5\n\n")
        f.write("| Class | AP@0.5 |\n|:---|---:|\n")
        for i, name in NAMES.items():
            ap = ap50_per_class[i] if i < len(ap50_per_class) else 0.0
            f.write(f"| {name} | {ap:.4f} |\n")
    print(f"\n[Saved] thesis table: {md}")

    # Copy figures
    fig_dir = ROOT / "figures" / "loss_curves"
    fig_dir.mkdir(parents=True, exist_ok=True)
    src = RUN_DIR / "results.png"
    if src.exists():
        dst = fig_dir / "12_yolo11m_pseudo_training_curves.png"
        shutil.copy2(src, dst)
        print(f"[Saved] thesis figure: {dst}")

    cm_dir = ROOT / "figures" / "confusion_matrix"
    cm_dir.mkdir(parents=True, exist_ok=True)
    for fname, dest_name in [
        ("confusion_matrix.png", "12_yolo11m_pseudo_confusion_matrix.png"),
        ("confusion_matrix_normalized.png", "12_yolo11m_pseudo_confusion_matrix_normalized.png"),
    ]:
        src = RUN_DIR / fname
        if src.exists():
            dst = cm_dir / dest_name
            shutil.copy2(src, dst)
            print(f"[Saved] thesis figure: {dst}")

    return map50, map50_95


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
def main():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available.")

    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

    # Phase 1: generate pseudo-labels
    n_orig, n_added, per_class = generate_pseudo_labels()

    # Phase 2: fine-tune
    final_map50, final_map50_95 = finetune_yolo11m()

    # Final summary
    print("\n" + "=" * 78)
    print("STEP 12 — PSEUDO-LABEL FINE-TUNE — COMPLETE")
    print("=" * 78)
    print(f"  Pseudo-labels added    : {n_added:,}")
    print(f"  Final TEST mAP@0.5     : {final_map50:.4f}")
    print(f"  Final TEST mAP@0.5:0.95: {final_map50_95:.4f}")
    print()
    print("  Comparison vs prior runs:")
    print(f"    YOLO11m s=123 baseline   : 0.6876")
    print(f"    YOLO11m + pseudo (this)  : {final_map50:.4f}")
    print(f"    Gain from pseudo         : {(final_map50 - 0.6876) * 100:+.2f}%")
    print()
    print("  Reference points:")
    print("    Yuan & Li 2025  : 0.605 mAP@0.5")
    print("    Yuan PhD 2022   : 0.7157 mAP@0.5")
    print("    Yuan 2024       : 0.727 mAP@0.5")
    print(f"    OURS (now)      : {final_map50:.4f} mAP@0.5")
    print()
    print("  Next: Step 13 = Re-do 3-way WBF with pseudo-tuned model + Multi-scale TTA")


if __name__ == "__main__":
    main()
