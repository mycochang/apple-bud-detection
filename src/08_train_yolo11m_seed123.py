"""
SCRIPT 08 — YOLO11m Seed=123 (Ensemble Member)
================================================

PURPOSE
-------
Train a SECOND YOLO11m model with a different random seed (123 vs 42).
This produces an independent model that we will later combine with
script 07's model via Weighted Box Fusion (WBF) ensemble.

WHY THIS WORKS (real-world proven)
----------------------------------
Two models with identical architecture but different random initializations
learn slightly different decision boundaries. Their classification errors
are partially independent. Combining their predictions via WBF cancels out
random mistakes, achieving 1.5-3% mAP improvement.

This is the technique used by:
  - Kaggle competition winners (object detection contests)
  - Tesla Autopilot (production)
  - Waymo (autonomous driving)

FAIR COMPARISON RULE
--------------------
EVERY hyperparameter identical to script 07 EXCEPT seed.
Only the random initialization changes -> only stochastic variation differs.

EXPECTED OUTCOME
----------------
TEST mAP@0.5 alone   ≈ 0.66 - 0.71  (similar to seed=42, natural variance)
After WBF ensemble   ≈ +1.5 - 3% gain over seed=42 alone

OUTPUTS
-------
  runs/train/08_yolo11m_seed123/weights/best.pt   ← ensemble member
  tables/08_yolo11m_seed123_results.md
  figures/loss_curves/08_yolo11m_seed123_training_curves.png
  figures/confusion_matrix/08_yolo11m_seed123_confusion_matrix.png
"""
import shutil
from pathlib import Path

import torch
from ultralytics import YOLO


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RUN_NAME = "08_yolo11m_seed123"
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
    print("YOLO11m Ensemble Member - Seed=123")
    print("=" * 78)
    print(f"GPU       : {torch.cuda.get_device_name(0)}")
    print(f"VRAM      : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print(f"Run       : {RUN_NAME}")
    print(f"Seed      : 123  (vs 42 in script 07)")
    print("=" * 78)

    model = YOLO("yolo11m.pt")

    # ALL HYPERPARAMETERS IDENTICAL TO SCRIPT 07 — only seed changes.
    model.train(
        data         = str(DATA_YAML),
        epochs       = 100,
        patience     = 25,

        imgsz        = 640,
        batch        = 8,
        amp          = True,

        device       = 0,
        workers      = 0,
        seed         = 123,        # <-- ONLY DIFFERENCE FROM SCRIPT 07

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
    md = tables_dir / "08_yolo11m_seed123_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-z: YOLO11m Seed=123 (Ensemble Member)\n\n")
        f.write("Identical hyperparameters to script 07; only random seed differs.\n\n")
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

    # ------- Copy figures -------
    fig_dir = ROOT / "figures" / "loss_curves"
    fig_dir.mkdir(parents=True, exist_ok=True)
    src = RUN_DIR / "results.png"
    if src.exists():
        dst = fig_dir / "08_yolo11m_seed123_training_curves.png"
        shutil.copy2(src, dst)
        print(f"[Saved] thesis figure: {dst}")

    cm_dir = ROOT / "figures" / "confusion_matrix"
    cm_dir.mkdir(parents=True, exist_ok=True)
    for fname, dest_name in [
        ("confusion_matrix.png", "08_yolo11m_seed123_confusion_matrix.png"),
        ("confusion_matrix_normalized.png", "08_yolo11m_seed123_confusion_matrix_normalized.png"),
    ]:
        src = RUN_DIR / fname
        if src.exists():
            dst = cm_dir / dest_name
            shutil.copy2(src, dst)
            print(f"[Saved] thesis figure: {dst}")

    # ------- Final summary -------
    print("\n" + "=" * 78)
    print("YOLO11m SEED=123 — TRAINING COMPLETE")
    print("=" * 78)
    print(f"  best weights : {best_pt}")
    print(f"  thesis table : {md}")
    print()
    print("  Comparison vs other baselines:")
    print(f"    YOLOv8m baseline    : 0.6611")
    print(f"    YOLO11m seed=42     : 0.6855")
    print(f"    YOLO11m seed=123    : {map50:.4f}")
    print()
    print("  Reference points:")
    print("    Yuan & Li 2025  : 0.605")
    print("    Yuan PhD 2022   : 0.7157")
    print("    Yuan 2024       : 0.727")
    print()
    print("  Next: train RT-DETR-l (Step 11) — third architecture for thesis comparison")


if __name__ == "__main__":
    main()
