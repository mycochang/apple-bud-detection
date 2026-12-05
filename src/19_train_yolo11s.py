"""
SCRIPT 19 — YOLO11s Baseline (s-variant family, modern reference)
==================================================================
Trains YOLO11s vanilla on AppleBud's clean stratified split.

ROLE IN THE THESIS
------------------
This run is the direct fair-comparison vs Yuan 2024 (YOLOv8x mAP@0.5 = 0.727)
at the *s-variant* scale. It also serves as the no-P2 ablation point for
the hero contribution — Table 4-X will compare YOLO11s vs YOLO11s-P2-768
to isolate the P2 head's contribution.

HARDWARE
--------
YOLO11s @ 640 fits at batch=8 on 6 GB VRAM with AMP.
Expected wall-clock ~3 hours.
"""
from ultralytics import YOLO
import os, glob, csv

if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATA = os.path.join(ROOT, "configs", "data.yaml")
    RUNS = os.path.join(ROOT, "runs", "train")
    RES  = os.path.join(ROOT, "tables")
    NAME = "19_yolo11s_baseline"

    os.makedirs(RES, exist_ok=True)
    print("=" * 72)
    print("YOLO11s baseline  —  s-variant family, modern CNN reference")
    print("=" * 72)

    model = YOLO("yolo11s.pt")  # auto-downloads if missing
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
        workers=0,
        cos_lr=True,
        close_mosaic=15,
        mosaic=1.0,
        fliplr=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
    )

    weights = glob.glob(os.path.join(RUNS, NAME, "weights", "best.pt"))
    if not weights:
        raise FileNotFoundError("best.pt not found after training")
    best = YOLO(weights[0])
    m = best.val(data=DATA, split="test", imgsz=640, verbose=False, workers=0)

    print("\n" + "=" * 72)
    print("YOLO11s BASELINE — TEST RESULTS")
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
            ["model", "YOLO11s"]]
    ap50 = m.box.ap50.tolist() if hasattr(m.box.ap50, "tolist") else m.box.ap50
    for i, name in best.names.items():
        rows.append([f"AP50_{name}",
                     f"{float(ap50[i]) if i < len(ap50) else 0:.4f}"])

    out_csv = os.path.join(RES, "19_yolo11s_baseline.csv")
    with open(out_csv, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\nSaved: {out_csv}")
