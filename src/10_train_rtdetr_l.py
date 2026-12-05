"""
SCRIPT 10 — RT-DETR-l (Transformer Baseline)
=============================================

PURPOSE
-------
Train RT-DETR-l (Real-Time DEtection TRansformer, large variant) as the
THIRD architecture for thesis Chapter 4 comparison. RT-DETR uses transformer
encoder-decoder architecture instead of CNN-only (YOLO), providing genuine
paradigm diversity for ensemble.

WHY RT-DETR FOR YOUR THESIS
---------------------------
- Yuan 2024, Yuan & Li 2025, Yuan PhD 2022 do NOT use transformers
- This is your ARCHITECTURAL NOVELTY contribution
- Different error patterns -> stronger 3-way WBF ensemble in Step 13
- Real-time speed (40+ FPS) -> good for deployment narrative

HARDWARE NOTE
-------------
RT-DETR-l has ~32M params (vs YOLO11m's 20M). Memory hungrier in inference.
Safe batch on RTX 3060 6GB: 4 (proven). With AMP enabled.

EXPECTED OUTCOME
----------------
TEST mAP@0.5     ≈ 0.66 - 0.72
mAP@0.5:0.95     ≈ 0.40 - 0.45
Training time    ≈ 6-8 hours

OUTPUTS
-------
  runs/train/10_rtdetr_l/weights/best.pt        ← transformer baseline
  tables/10_rtdetr_l_results.md                 ← THESIS Table 4-z
  figures/loss_curves/10_rtdetr_l_training_curves.png
  figures/confusion_matrix/10_rtdetr_l_confusion_matrix.png
"""
import shutil
from pathlib import Path

import torch
from ultralytics import RTDETR


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
RUN_NAME = "10_rtdetr_l"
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
    print("RT-DETR-l Baseline Training (Transformer Architecture)")
    print("=" * 78)
    print(f"GPU       : {torch.cuda.get_device_name(0)}")
    print(f"VRAM      : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    print(f"Run       : {RUN_NAME}")
    print(f"Architecture: Transformer encoder-decoder (paradigm diversity)")
    print("=" * 78)

    # Auto-downloads rtdetr-l.pt (~70 MB) on first run
    model = RTDETR("rtdetr-l.pt")

    # Hyperparameters: same as YOLO11m where possible, adjusted for RT-DETR.
    # RT-DETR doesn't support all YOLO augmentations, so we use what's compatible.
    model.train(
        data         = str(DATA_YAML),
        epochs       = 100,
        patience     = 25,

        imgsz        = 640,
        batch        = 4,           # RT-DETR-l is heavier; batch=4 safe for 6GB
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

        # Augmentations supported by RT-DETR
        mosaic       = 1.0,
        close_mosaic = 15,
        fliplr       = 0.5,
        hsv_h        = 0.015,
        hsv_s        = 0.7,
        hsv_v        = 0.4,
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

    best_model = RTDETR(str(best_pt))
    metrics = best_model.val(
        data    = str(DATA_YAML),
        split   = "test",
        imgsz   = 640,
        batch   = 4,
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
    md = tables_dir / "10_rtdetr_l_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-z: RT-DETR-l Baseline (Transformer Architecture)\n\n")
        f.write("Real-Time DEtection TRansformer, large variant. Provides architectural\n")
        f.write("paradigm diversity (transformer vs CNN-only YOLO) for thesis comparison.\n\n")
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
        f.write("| Architecture | RT-DETR-l (transformer encoder-decoder) |\n")
        f.write("| Image size | 640 |\n")
        f.write("| Batch size | 4 (smaller than YOLO due to transformer cost) |\n")
        f.write("| Epochs | 100 (patience=25) |\n")
        f.write("| Optimizer | auto (AdamW with tuned lr) |\n")
        f.write("| LR schedule | cosine + 3-epoch warmup |\n")
        f.write("| Mixed precision | True |\n")
        f.write("| Random seed | 42 |\n")
    print(f"\n[Saved] thesis table: {md}")

    # ------- Copy figures to thesis folder -------
    fig_dir = ROOT / "figures" / "loss_curves"
    fig_dir.mkdir(parents=True, exist_ok=True)
    src = RUN_DIR / "results.png"
    if src.exists():
        dst = fig_dir / "10_rtdetr_l_training_curves.png"
        shutil.copy2(src, dst)
        print(f"[Saved] thesis figure: {dst}")

    cm_dir = ROOT / "figures" / "confusion_matrix"
    cm_dir.mkdir(parents=True, exist_ok=True)
    for fname, dest_name in [
        ("confusion_matrix.png", "10_rtdetr_l_confusion_matrix.png"),
        ("confusion_matrix_normalized.png", "10_rtdetr_l_confusion_matrix_normalized.png"),
    ]:
        src = RUN_DIR / fname
        if src.exists():
            dst = cm_dir / dest_name
            shutil.copy2(src, dst)
            print(f"[Saved] thesis figure: {dst}")

    # ------- Final summary -------
    print("\n" + "=" * 78)
    print("RT-DETR-l BASELINE — TRAINING COMPLETE")
    print("=" * 78)
    print()
    print("  Comparison vs ALL baselines:")
    print(f"    YOLOv8m (CNN)            : 0.6611 mAP@0.5")
    print(f"    YOLO11m seed=42 (CNN)    : 0.6855 mAP@0.5")
    print(f"    YOLO11m seed=123 (CNN)   : 0.6876 mAP@0.5")
    print(f"    WBF ensemble (CNN×2)     : 0.6916 mAP@0.5")
    print(f"    RT-DETR-l (Transformer)  : {map50:.4f} mAP@0.5  <--- THIS RUN")
    print()
    print("  Reference points:")
    print("    Yuan & Li 2025  : 0.605")
    print("    Yuan PhD 2022   : 0.7157")
    print("    Yuan 2024       : 0.727")
    print()
    print("  Next: Step 12 = Pseudo-labeling on YOLO11m + 3-way WBF ensemble")


if __name__ == "__main__":
    main()
