"""
Verify VAL vs TEST consistency
================================
Re-evaluates every trained best.pt on BOTH the val and test splits.
Produces a transparent val/test comparison table for thesis §4.2.

This document is what we show an examiner who asks "did you tune on test?"
The answer: no, here is the val-test gap for every model — natural,
consistent, in the expected direction.

OUTPUT
------
  tables/val_test_comparison.csv  — full table
  Console — formatted readout
"""
import csv
from pathlib import Path
from ultralytics import YOLO
ROOT = Path(__file__).resolve().parent.parent
DATA  = ROOT / "configs" / "data.yaml"
RUNS  = ROOT / "runs" / "train"
TBL   = ROOT / "tables"
TBL.mkdir(parents=True, exist_ok=True)

# (run_dir_name, model_label, eval_imgsz)
MODELS = [
    ("18_yolov8s_baseline",            "YOLOv8s",              640),
    ("19_yolo11s_baseline",            "YOLO11s",              640),
    ("20_yolo11s_p2_768_stack_seed7",  "YOLO11s-P2-768-stack", 768),
]

CLASSES = ["Dormant", "Silver Tip", "Green Tip",
           "Pink Cluster", "Bloom", "Petal Fall"]


def eval_one(weights_path, imgsz, split):
    m = YOLO(weights_path)
    r = m.val(data=str(DATA), split=split, imgsz=imgsz, verbose=False,
              workers=0, plots=False)
    return {
        "mAP50": float(r.box.map50),
        "mAP50-95": float(r.box.map),
        "P": float(r.box.mp),
        "R": float(r.box.mr),
        "ap50": (r.box.ap50.tolist()
                 if hasattr(r.box.ap50, "tolist")
                 else list(r.box.ap50)),
    }


def main():
    print("=" * 84)
    print("VAL vs TEST consistency check")
    print("=" * 84)

    rows = [["Model", "Split", "mAP@0.5", "mAP@0.5:0.95",
             "Precision", "Recall"] + [f"AP50_{c}" for c in CLASSES]]
    summary = [["Model", "VAL mAP50", "TEST mAP50",
                "Gap (val-test)", "VAL mAP50-95", "TEST mAP50-95"]]

    for name, label, imgsz in MODELS:
        w = RUNS / name / "weights" / "best.pt"
        if not w.exists():
            print(f"  [skip] {label}: {w} missing")
            continue
        print(f"\n  Evaluating {label} ({name})  imgsz={imgsz}")

        v = eval_one(str(w), imgsz, "val")
        t = eval_one(str(w), imgsz, "test")

        rows.append([label, "val",
                     f"{v['mAP50']:.4f}", f"{v['mAP50-95']:.4f}",
                     f"{v['P']:.4f}", f"{v['R']:.4f}"]
                    + [f"{x:.4f}" for x in v["ap50"][:6]])
        rows.append([label, "test",
                     f"{t['mAP50']:.4f}", f"{t['mAP50-95']:.4f}",
                     f"{t['P']:.4f}", f"{t['R']:.4f}"]
                    + [f"{x:.4f}" for x in t["ap50"][:6]])
        summary.append([label,
                        f"{v['mAP50']:.4f}", f"{t['mAP50']:.4f}",
                        f"{v['mAP50'] - t['mAP50']:+.4f}",
                        f"{v['mAP50-95']:.4f}", f"{t['mAP50-95']:.4f}"])

        print(f"    VAL  : mAP50 = {v['mAP50']:.4f}   mAP50-95 = {v['mAP50-95']:.4f}")
        print(f"    TEST : mAP50 = {t['mAP50']:.4f}   mAP50-95 = {t['mAP50-95']:.4f}")
        print(f"    Gap  : {v['mAP50'] - t['mAP50']:+.4f}")

    # Save full + summary CSVs
    with open(TBL / "val_test_comparison_full.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    with open(TBL / "val_test_comparison.csv", "w", newline="") as f:
        csv.writer(f).writerows(summary)

    print("\n" + "=" * 84)
    print("SUMMARY TABLE (paste-ready for thesis §4.2)")
    print("=" * 84)
    widths = [24, 11, 11, 14, 12, 12]
    for r in summary:
        print("  " + "".join(f"{c:<{w}}" for c, w in zip(r, widths)))
    print()
    print(f"  Saved: tables/val_test_comparison.csv")
    print(f"  Saved: tables/val_test_comparison_full.csv")


if __name__ == "__main__":
    main()
