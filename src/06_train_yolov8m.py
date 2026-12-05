"""
SCRIPT 06 — YOLOv8m Baseline Training (Real Run)
=================================================

PURPOSE
-------
Train YOLOv8m as the FIRST baseline model for thesis Chapter 4 comparison.
This script produces all artifacts needed for thesis writing:

OUTPUTS (auto-saved by Ultralytics)
-----------------------------------
  runs/train/06_yolov8m_baseline/
    weights/
      best.pt               -> THE trained model (used for inference)
      last.pt               -> Last epoch checkpoint
    results.csv             -> Loss + metrics per epoch (plot in thesis)
    results.png             -> Training curves (THESIS FIGURE 4-x)
    confusion_matrix.png    -> Per-class confusion (THESIS FIGURE 4-x)
    confusion_matrix_normalized.png
    P_curve.png             -> Precision-Confidence curve
    R_curve.png             -> Recall-Confidence curve
    PR_curve.png            -> Precision-Recall curve
    F1_curve.png            -> F1-Confidence curve
    train_batch0.jpg ...    -> Augmentation samples (THESIS FIGURE 3-x)
    val_batch0_labels.jpg   -> Val GT vs predictions
    val_batch0_pred.jpg

OUR CUSTOM OUTPUTS (added by this script)
-----------------------------------------
  tables/06_yolov8m_results.md      -> THESIS TABLE 4-x (per-class AP + summary)
  figures/loss_curves/06_yolov8m.png -> copy of results.png renamed for thesis

MODEL & HYPERPARAMETERS (locked, proven safe on RTX 3060 6GB)
-------------------------------------------------------------
  Model      : yolov8m.pt (25.9M params, 78.9 GFLOPs)
  Image size : 640
  Batch      : 8         (6GB VRAM safe with AMP)
  Epochs     : 100
  Patience   : 25        (early stop if no improvement)
  Optimizer  : auto      (Ultralytics picks SGD/AdamW + auto lr)
  LR schedule: cosine + 3-epoch warmup
  AMP        : True      (mandatory for 6GB)
  workers    : 0         (Windows + OneDrive safe)

AUGMENTATION (Ultralytics default + close_mosaic for stability)
---------------------------------------------------------------
  mosaic       : 1.0
  mixup        : 0.10
  close_mosaic : 15      (last 15 epochs without mosaic - more stable)
  fliplr       : 0.5
  hsv_h, _s, _v: 0.015, 0.7, 0.4
  translate    : 0.1
  scale        : 0.5
  degrees      : 5.0

EXPECTED OUTCOME
----------------
  TEST mAP@0.5     ≈ 0.70 - 0.74
  TEST mAP@0.5:0.95 ≈ 0.40 - 0.45
  Training time    ≈ 6-8 hours

HOW TO RUN
----------
  cd C:\\AppleBud_MasterThesis
  .\\venv\\Scripts\\activate
  python scripts/06_train_yolov8m.py
"""
import os
import shutil
from pathlib import Path

import torch
from ultralytics import YOLO


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RUN_NAME = "06_yolov8m_baseline"
DATA_YAML = ROOT / "configs" / "data.yaml"

# Force absolute paths (avoids the runs/detect/runs/train nesting issue)
PROJECT_DIR = ROOT / "runs" / "train"
PROJECT_DIR.mkdir(parents=True, exist_ok=True)
RUN_DIR = PROJECT_DIR / RUN_NAME
WEIGHTS_DIR = RUN_DIR / "weights"

# Class names (for thesis-ready report)
NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}


def main():
    # --------------------------------------------------------------
    # 1) Verify environment
    # --------------------------------------------------------------
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available - cannot train.")

    print("=" * 78)
    print("YOLOv8m Baseline Training - Apple Flower Bud Detection")
    print("=" * 78)
    print(f"GPU       : {torch.cuda.get_device_name(0)}")
    print(f"VRAM      : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print(f"Project   : {PROJECT_DIR}")
    print(f"Run       : {RUN_NAME}")
    print(f"Data      : {DATA_YAML}")
    print("=" * 78)

    # --------------------------------------------------------------
    # 2) Load YOLOv8m with COCO pretrained weights
    # --------------------------------------------------------------
    model = YOLO("yolov8m.pt")  # auto-downloads if missing

    # --------------------------------------------------------------
    # 3) Train (locked safe hyperparameters for 6GB)
    # --------------------------------------------------------------
    model.train(
        # Data & duration
        data         = str(DATA_YAML),
        epochs       = 100,
        patience     = 25,

        # Image & batch
        imgsz        = 640,
        batch        = 8,
        amp          = True,

        # Hardware
        device       = 0,
        workers      = 0,           # Windows safe
        seed         = 42,

        # Output paths (absolute -> avoids Ultralytics path nesting)
        project      = str(PROJECT_DIR),
        name         = RUN_NAME,
        exist_ok     = True,
        save         = True,
        save_period  = -1,          # only save best+last (saves disk)
        plots        = True,        # auto-generate results.png, conf matrix
        verbose      = True,

        # Optimizer
        optimizer    = "auto",      # picks SGD with tuned lr
        cos_lr       = True,
        warmup_epochs= 3,

        # Augmentation (proven safe + thesis-justifiable)
        mosaic       = 1.0,
        mixup        = 0.10,
        close_mosaic = 15,
        fliplr       = 0.5,
        hsv_h        = 0.015,
        hsv_s        = 0.7,
        hsv_v        = 0.4,
        degrees      = 5.0,
        translate    = 0.1,
        scale        = 0.5,
    )

    # --------------------------------------------------------------
    # 4) Final evaluation on TEST split (held out)
    # --------------------------------------------------------------
    best_pt = WEIGHTS_DIR / "best.pt"
    if not best_pt.exists():
        raise RuntimeError(f"best.pt not found at {best_pt}")

    print("\n" + "=" * 78)
    print("FINAL EVALUATION ON TEST SET")
    print("=" * 78)

    best_model = YOLO(str(best_pt))
    metrics = best_model.val(
        data    = str(DATA_YAML),
        split   = "test",
        imgsz   = 640,
        batch   = 8,
        device  = 0,
        workers = 0,
        plots   = True,
        verbose = False,
    )

    # --------------------------------------------------------------
    # 5) Print + save thesis-ready summary
    # --------------------------------------------------------------
    map50    = float(metrics.box.map50)
    map50_95 = float(metrics.box.map)
    precision = float(metrics.box.mp)
    recall    = float(metrics.box.mr)
    ap50_per_class = [float(x) for x in metrics.box.ap50]

    print(f"\nTEST mAP@0.5      : {map50:.4f}")
    print(f"TEST mAP@0.5:0.95 : {map50_95:.4f}")
    print(f"TEST Precision    : {precision:.4f}")
    print(f"TEST Recall       : {recall:.4f}")
    print("\nPer-class AP@0.5 on TEST set:")
    for i, name in NAMES.items():
        ap = ap50_per_class[i] if i < len(ap50_per_class) else 0.0
        print(f"  {name:<14}: {ap:.4f}")

    # --------------------------------------------------------------
    # 6) Write thesis-ready Markdown table
    # --------------------------------------------------------------
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md = tables_dir / "06_yolov8m_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-x: YOLOv8m Baseline Results (Apple Flower Bud Detection)\n\n")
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
        f.write("\n## Hyperparameters\n\n")
        f.write("| Parameter | Value |\n|:---|---:|\n")
        f.write("| Image size | 640 |\n")
        f.write("| Batch size | 8 |\n")
        f.write("| Epochs | 100 |\n")
        f.write("| Optimizer | auto (SGD/AdamW) |\n")
        f.write("| LR schedule | cosine + 3-epoch warmup |\n")
        f.write("| Mixed precision | True |\n")
        f.write("| Mosaic / Mixup | 1.0 / 0.10 |\n")
        f.write("| close_mosaic | 15 epochs |\n")
        f.write("| fliplr / scale | 0.5 / 0.5 |\n")
    print(f"\n[Saved] thesis table: {md}")

    # --------------------------------------------------------------
    # 7) Copy results.png + confusion matrix into figures/loss_curves/
    # --------------------------------------------------------------
    fig_dir = ROOT / "figures" / "loss_curves"
    fig_dir.mkdir(parents=True, exist_ok=True)

    src_results = RUN_DIR / "results.png"
    if src_results.exists():
        dst = fig_dir / "06_yolov8m_training_curves.png"
        shutil.copy2(src_results, dst)
        print(f"[Saved] thesis figure: {dst}")

    cm_dir = ROOT / "figures" / "confusion_matrix"
    cm_dir.mkdir(parents=True, exist_ok=True)
    src_cm = RUN_DIR / "confusion_matrix.png"
    if src_cm.exists():
        dst = cm_dir / "06_yolov8m_confusion_matrix.png"
        shutil.copy2(src_cm, dst)
        print(f"[Saved] thesis figure: {dst}")

    src_cm_norm = RUN_DIR / "confusion_matrix_normalized.png"
    if src_cm_norm.exists():
        dst = cm_dir / "06_yolov8m_confusion_matrix_normalized.png"
        shutil.copy2(src_cm_norm, dst)
        print(f"[Saved] thesis figure: {dst}")

    # --------------------------------------------------------------
    # 8) Final summary
    # --------------------------------------------------------------
    print("\n" + "=" * 78)
    print("YOLOv8m BASELINE — TRAINING COMPLETE")
    print("=" * 78)
    print(f"  best weights : {best_pt}")
    print(f"  thesis table : {md}")
    print(f"  results.png  : runs/train/{RUN_NAME}/results.png")
    print(f"  confusion mx : runs/train/{RUN_NAME}/confusion_matrix.png")
    print()
    print("  Reference points to compare:")
    print("    Yuan & Li 2025 (paper)  : 0.605 mAP@0.5")
    print("    Yuan PhD 2022 (PhD)     : 0.7157 mAP@0.5")
    print("    Yuan 2024 (paper)       : 0.727 mAP@0.5")
    print(f"    OURS (this run)         : {map50:.4f} mAP@0.5")
    print()
    print("  Next: train YOLO11m baseline (Step 9)")


if __name__ == "__main__":
    main()
