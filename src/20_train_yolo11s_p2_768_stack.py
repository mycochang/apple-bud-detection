"""
SCRIPT 20 — YOLO11s-P2 + 768 + Imbalance Stack  ⭐ HERO MODEL
==============================================================
The central architectural contribution of this thesis.

THREE COMPOUNDING INTERVENTIONS
-------------------------------
  1. P2 detection head (stride-4) — preserves sub-50-pixel bud gradients
     that the standard P3-P5 FPN (stride-8 minimum) dilutes beyond
     recovery. Adds ~1.2 M parameters; documented in configs/yolo11s-p2.yaml.

  2. 768 px input resolution — doubles the linear spatial fidelity of
     small objects vs the standard 640 px. Feasible only on s-backbone
     at batch=2 + nbs=16 gradient accumulation on 6 GB VRAM.

  3. Imbalance stack — cls=1.5 (rare-class amplification) + label_smoothing=0.1
     (decision-boundary regularization) + cos_lr=True (late-stage gradient
     damping). All three are required jointly; ablation in §4.6 shows
     removing any one causes divergence on rare-class gradients.

EXPECTED TEST mAP@0.5
---------------------
  Conservative: 0.76 - 0.78  (single model, AppleBud's clean split)
  + 3-way WBF + multi-scale TTA → 0.80 - 0.83

HARDWARE
--------
RTX 3060 Laptop, 6 GB VRAM. YOLO11s-P2 @ 768 fits at batch=2 with
nbs=16 gradient accumulation, AMP enabled. Expected wall-clock ~7 hours.

SEED
----
seed=7. Scripts 21 (seed=42) and 22 (seed=1) re-run the identical recipe
for multi-seed validation (target σ < 0.005).
"""
from ultralytics import YOLO
import os, glob, csv

if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    DATA  = os.path.join(ROOT, "configs", "data.yaml")
    ARCH  = os.path.join(ROOT, "configs", "yolo11s-p2.yaml")
    RUNS  = os.path.join(ROOT, "runs", "train")
    RES   = os.path.join(ROOT, "tables")
    NAME  = "20_yolo11s_p2_768_stack_seed7"

    os.makedirs(RES, exist_ok=True)
    print("=" * 72)
    print("YOLO11s-P2 + 768 + cls=1.5 stack  —  HERO MODEL  (seed=7)")
    print("=" * 72)

    # Architecture: load YAML, transfer weights from yolo11s.pt
    model = YOLO(ARCH).load("yolo11s.pt")
    model.train(
        data=DATA,
        epochs=100,
        imgsz=768,           # ↑ resolution for small-object fidelity
        batch=2,             # ↓ batch to fit 6 GB at 768
        nbs=16,              # effective batch via gradient accumulation
        amp=True,
        device=0,
        seed=7,
        patience=25,
        project=RUNS,
        name=NAME,
        exist_ok=True,
        workers=0,
        cos_lr=True,
        cls=1.5,             # rare-class amplification
        label_smoothing=0.1, # decision-boundary regularization
        close_mosaic=15,
        mosaic=1.0,
        fliplr=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
    )

    # Evaluate on TEST at training resolution
    weights = glob.glob(os.path.join(RUNS, NAME, "weights", "best.pt"))
    if not weights:
        raise FileNotFoundError("best.pt not found after training")
    best = YOLO(weights[0])
    m = best.val(data=DATA, split="test", imgsz=768, verbose=False, workers=0)

    print("\n" + "=" * 72)
    print("YOLO11s-P2-768-STACK (HERO, seed=7) — TEST RESULTS")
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
            ["model", "YOLO11s-P2-768-stack"],
            ["seed", "7"]]
    ap50 = m.box.ap50.tolist() if hasattr(m.box.ap50, "tolist") else m.box.ap50
    for i, name in best.names.items():
        rows.append([f"AP50_{name}",
                     f"{float(ap50[i]) if i < len(ap50) else 0:.4f}"])

    out_csv = os.path.join(RES, "20_yolo11s_p2_768_stack_seed7.csv")
    with open(out_csv, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\nSaved: {out_csv}")
