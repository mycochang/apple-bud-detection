"""
SCRIPT 18 — YOLOv8s Baseline (s-variant family, legacy reference)
==================================================================
Trains YOLOv8s on AppleBud's clean stratified split. This is the first
of three s-variant baselines used to demonstrate the all-s consistency
of the final thesis lineup.

ROLE IN THE THESIS
------------------
This run anchors the "legacy s-variant" reference point. The compounding
gains from YOLO11s vanilla (script 19) and YOLO11s-P2-768-stack (script
20) are measured against this baseline.

HARDWARE
--------
RTX 3060 Laptop, 6 GB VRAM. YOLOv8s @ 640 fits comfortably at batch=8
with AMP enabled. Expected wall-clock ~3 hours.
"""
from ultralytics import YOLO
import os, glob, csv

if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATA = os.path.join(ROOT, "configs", "data.yaml")
    RUNS = os.path.join(ROOT, "runs", "train")
    RES  = os.path.join(ROOT, "tables")
    NAME = "18_yolov8s_baseline"

    os.makedirs(RES, exist_ok=True)
    print("=" * 72)
    print("YOLOv8s baseline  —  s-variant family, legacy reference")
    print("=" * 72)

    model = YOLO("yolov8s.pt")  # auto-downloads if missing
    model.train(
        data=DATA,
        epochs=100,
        imgsz=640,
        batch=8,
        amp=True,
        device=0,
        seed=7,
        patience=20,
        project=RUNS,
        name=NAME,
        exist_ok=True,
        workers=0,           # Windows + OneDrive safety
        cos_lr=True,
        close_mosaic=15,
        mosaic=1.0,
        fliplr=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
    )

    # Evaluate on TEST
    weights = glob.glob(os.path.join(RUNS, NAME, "weights", "best.pt"))
    if not weights:
        raise FileNotFoundError("best.pt not found after training")
    best = YOLO(weights[0])
    m = best.val(data=DATA, split="test", imgsz=640, verbose=False, workers=0)

    print("\n" + "=" * 72)
    print("YOLOv8s BASELINE — TEST RESULTS")
    print("=" * 72)
    print(f"mAP@0.5      : {m.box.map50:.4f}")
    print(f"mAP@0.5:0.95 : {m.box.map:.4f}")
    print(f"Precision    : {m.box.mp:.4f}")
    print(f"Recall       : {m.box.mr:.4f}")

    rows = [["Metric", "Value"],
            ["mAP50", f"{m.box.map50:.4f}"],
            ["mAP50-95", f"{m.box.map:.4f}"],
            ["Precision", f"{m.box.mp:.4f}"],
            ["Recall", f"{m.box.mr:.4f}"],
            ["model", "YOLOv8s"]]
    ap50 = m.box.ap50.tolist() if hasattr(m.box.ap50, "tolist") else m.box.ap50
    for i, name in best.names.items():
        rows.append([f"AP50_{name}",
                     f"{float(ap50[i]) if i < len(ap50) else 0:.4f}"])

    out_csv = os.path.join(RES, "18_yolov8s_baseline.csv")
    with open(out_csv, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\nSaved: {out_csv}")
