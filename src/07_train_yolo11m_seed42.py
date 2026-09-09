"""
SCRIPT 07 — YOLO11m Baseline Training (Champion Candidate)
============================================================

PURPOSE
-------
Train YOLO11m as the SECOND baseline for thesis Chapter 4 comparison.
YOLO11m is the 2024 SOTA single-stage CNN detector.
This is our champion candidate (we will later add pseudo-label + ensemble).

FAIR COMPARISON RULE
--------------------
ALL hyperparameters identical to scripts/06_train_yolov8m.py.
ONLY the model architecture changes (yolov8m.pt -> yolo11m.pt).
This isolates the architecture effect and satisfies the same-scale rule.

OUTPUTS (auto-saved by Ultralytics + this script)
-------------------------------------------------
  runs/train/07_yolo11m_seed42/
    weights/best.pt                ← champion candidate weights
    results.png                    ← THESIS Figure 4-y
    confusion_matrix.png           ← THESIS Figure 4-y
    confusion_matrix_normalized.png
    PR_curve.png, P_curve.png, R_curve.png, F1_curve.png

  tables/07_yolo11m_results.md     ← THESIS Table 4-y
  figures/loss_curves/07_yolo11m_training_curves.png
  figures/confusion_matrix/07_yolo11m_confusion_matrix.png

EXPECTED OUTCOME
----------------
TEST mAP@0.5     ≈ 0.70 - 0.74 (typically beats YOLOv8m by 2-4% on this dataset)
mAP@0.5:0.95     ≈ 0.40 - 0.45
Training time    ≈ 6-8 hours

HOW TO RUN
----------
  cd C:\\AppleBud_MasterThesis
  .\\venv\\Scripts\\activate
  python scripts/07_train_yolo11m_seed42.py
"""
import shutil
from pathlib import Path

import torch
from ultralytics import YOLO


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RUN_NAME = "07_yolo11m_seed42"
DATA_YAML = ROOT / "configs" / "data.yaml"

PROJECT_DIR = ROOT / "runs" / "train"
PROJECT_DIR.mkdir(parents=True, exist_ok=True)
RUN_DIR = PROJECT_DIR / RUN_NAME
WEIGHTS_DIR = RUN_DIR / "weights"

NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}


def main():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available - cannot train.")

    print("=" * 78)
    print("YOLO11m Baseline Training - Champion Candidate")
    print("=" * 78)
    print(f"GPU       : {torch.cuda.get_device_name(0)}")
    print(f"VRAM      : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print(f"Project   : {PROJECT_DIR}")
    print(f"Run       : {RUN_NAME}")
    print(f"Data      : {DATA_YAML}")
    print(f"Seed      : 42")
    print("=" * 78)

    # YOLO11m with COCO pretrained weights (auto-downloads)
    model = YOLO("yolo11m.pt")

    # IDENTICAL hyperparameters to YOLOv8m for fair comparison
    model.train(
        data         = str(DATA_YAML),
        epochs       = 100,
        patience     = 25,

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

        optimizer    = "auto",
        cos_lr       = True,
        warmup_epochs= 3,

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

    # ------- Final test evaluation -------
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

    # ------- Thesis-ready Markdown table -------
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md = tables_dir / "07_yolo11m_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-y: YOLO11m Baseline Results (Champion Candidate)\n\n")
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
        f.write("\n## Hyperparameters (identical to YOLOv8m for fair comparison)\n\n")
        f.write("| Parameter | Value |\n|:---|---:|\n")
        f.write("| Image size | 640 |\n")
        f.write("| Batch size | 8 |\n")
        f.write("| Epochs | 100 (patience=25) |\n")
        f.write("| Optimizer | auto (SGD/AdamW) |\n")
        f.write("| LR schedule | cosine + 3-epoch warmup |\n")
        f.write("| Mixed precision | True |\n")
        f.write("| Mosaic / Mixup | 1.0 / 0.10 |\n")
        f.write("| close_mosaic | 15 epochs |\n")
        f.write("| Random seed | 42 |\n")
    print(f"\n[Saved] thesis table: {md}")

    # ------- Copy figures to thesis folder -------
    fig_dir = ROOT / "figures" / "loss_curves"
    fig_dir.mkdir(parents=True, exist_ok=True)
    src_results = RUN_DIR / "results.png"
    if src_results.exists():
        dst = fig_dir / "07_yolo11m_training_curves.png"
        shutil.copy2(src_results, dst)
        print(f"[Saved] thesis figure: {dst}")

    cm_dir = ROOT / "figures" / "confusion_matrix"
    cm_dir.mkdir(parents=True, exist_ok=True)
    src_cm = RUN_DIR / "confusion_matrix.png"
    if src_cm.exists():
        dst = cm_dir / "07_yolo11m_confusion_matrix.png"
        shutil.copy2(src_cm, dst)
        print(f"[Saved] thesis figure: {dst}")

    src_cm_norm = RUN_DIR / "confusion_matrix_normalized.png"
    if src_cm_norm.exists():
        dst = cm_dir / "07_yolo11m_confusion_matrix_normalized.png"
        shutil.copy2(src_cm_norm, dst)
        print(f"[Saved] thesis figure: {dst}")

    # ------- Final summary -------
    print("\n" + "=" * 78)
    print("YOLO11m BASELINE — TRAINING COMPLETE")
    print("=" * 78)
    print(f"  best weights : {best_pt}")
    print(f"  thesis table : {md}")
    print()
    print("  Comparison vs YOLOv8m baseline (script 06):")
    print(f"    YOLOv8m  : 0.6611 mAP@0.5")
    print(f"    YOLO11m  : {map50:.4f} mAP@0.5  ", end="")
    if map50 > 0.6611:
        print(f"(+{(map50 - 0.6611) * 100:.2f}%)")
    else:
        print(f"({(map50 - 0.6611) * 100:.2f}%)")
    print()
    print("  Reference points:")
    print("    Yuan & Li 2025          : 0.605")
    print("    Yuan PhD 2022           : 0.7157")
    print("    Yuan 2024               : 0.727")
    print(f"    OURS YOLO11m baseline   : {map50:.4f}")
    print()
    print("  Next: train YOLO11m seed=123 for ensemble (Step 10)")


if __name__ == "__main__":
    main()
