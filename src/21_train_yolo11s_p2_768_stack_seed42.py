"""
SCRIPT 21 — YOLO11s-P2-768-stack  (seed=42, multi-seed validation)
====================================================================
Re-runs the hero recipe of script 20 with seed=42. Identical
hyperparameters, identical dataset, identical model. The only thing
that changes is the random initialization seed and the data shuffle
order. This is the second of three seeds required for the σ < 0.005
stability claim in §4.4.

EXPECTED OUTCOME
----------------
mAP@0.5 within ±0.005 of script 20's 0.6973 → 0.692–0.702 range.
Any larger deviation indicates training instability and requires
investigation (loss curve, gradient norms).

WALL-CLOCK
----------
~7 hours overnight on RTX 3060 Laptop GPU, 6 GB VRAM.
"""
from ultralytics import YOLO
import os, glob, csv

if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATA  = os.path.join(ROOT, "configs", "data.yaml")
    ARCH  = os.path.join(ROOT, "configs", "yolo11s-p2.yaml")
    RUNS  = os.path.join(ROOT, "runs", "train")
    RES   = os.path.join(ROOT, "tables")
    NAME  = "21_yolo11s_p2_768_stack_seed42"

    os.makedirs(RES, exist_ok=True)
    print("=" * 72)
    print("YOLO11s-P2 + 768 + cls=1.5 stack  —  HERO  (seed=42)")
    print("=" * 72)

    model = YOLO(ARCH).load("yolo11s.pt")
    model.train(
        data=DATA, epochs=100, imgsz=768, batch=2, nbs=16, amp=True,
        device=0, seed=42, patience=25,
        project=RUNS, name=NAME, exist_ok=True, workers=0,
        cos_lr=True, cls=1.5, label_smoothing=0.1,
        close_mosaic=15, mosaic=1.0, fliplr=0.5,
        hsv_h=0.015, hsv_s=0.7, hsv_v=0.4,
    )

    weights = glob.glob(os.path.join(RUNS, NAME, "weights", "best.pt"))
    if not weights:
        raise FileNotFoundError("best.pt not found after training")
    best = YOLO(weights[0])
    m = best.val(data=DATA, split="test", imgsz=768, verbose=False, workers=0)

    print("\n" + "=" * 72)
    print(f"YOLO11s-P2-768-STACK (seed=42) — TEST RESULTS")
    print("=" * 72)
    print(f"mAP@0.5      : {m.box.map50:.4f}")
    print(f"mAP@0.5:0.95 : {m.box.map:.4f}")

    rows = [["Metric", "Value"],
            ["mAP50", f"{m.box.map50:.4f}"],
            ["mAP50-95", f"{m.box.map:.4f}"],
            ["Precision", f"{m.box.mp:.4f}"],
            ["Recall", f"{m.box.mr:.4f}"],
            ["model", "YOLO11s-P2-768-stack"],
            ["seed", "42"]]
    ap50 = m.box.ap50.tolist() if hasattr(m.box.ap50, "tolist") else m.box.ap50
    for i, name in best.names.items():
        rows.append([f"AP50_{name}",
                     f"{float(ap50[i]) if i < len(ap50) else 0:.4f}"])
    out_csv = os.path.join(RES, "21_yolo11s_p2_768_stack_seed42.csv")
    with open(out_csv, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\nSaved: {out_csv}")
