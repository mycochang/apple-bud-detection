"""
SCRIPT 05 — Sanity Training (Pipeline Verification)
=====================================================

PURPOSE
-------
Quick 5-epoch YOLOv8n training to verify:
  - Data paths in configs/data.yaml are correct
  - GPU + AMP + workers=0 work together
  - Train/val splits load successfully
  - No corrupt labels
  - Augmentation pipeline is valid

This is NOT a real training run — just a smoke test before overnight runs.
Total runtime: ~15-20 minutes.

EXPECTED OUTCOME
---------------
After 5 epochs you should see val mAP@0.5 around 0.30-0.45.
That's enough to confirm the pipeline works.
"""
import torch
from ultralytics import YOLO


def main():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available — fix drivers first.")
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

    # YOLOv8n is smallest & fastest — perfect for sanity
    model = YOLO("yolov8n.pt")  # auto-downloads pretrained weights

    model.train(
        data       = "configs/data.yaml",
        epochs     = 5,
        imgsz      = 640,
        batch      = 16,
        amp        = True,
        device     = 0,
        seed       = 42,
        project    = "runs/train",
        name       = "00_sanity_yolov8n",
        exist_ok   = True,
        workers    = 0,         # Windows fix
        verbose    = True,
        patience   = 100,       # don't early-stop a 5-epoch sanity run
    )

    print("\n" + "=" * 70)
    print("✅ SANITY TRAIN PASSED — Pipeline is wired correctly.")
    print("=" * 70)
    print("Next: launch real YOLOv8m baseline training overnight.")


if __name__ == "__main__":
    main()
