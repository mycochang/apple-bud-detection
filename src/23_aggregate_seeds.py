"""
SCRIPT 23 — Multi-Seed Aggregation
===================================
Computes mean ± std across seeds {7, 42, 1} from scripts 20, 21, 22.
Decides whether to report multi-seed (σ < 0.005) or single-seed claim.

OUTPUT
------
  tables/23_multi_seed_summary.csv  — full table
  Console — abstract-ready sentence
"""
import csv, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RES  = ROOT / "tables"

SOURCES = [
    ("seed=7",  "20_yolo11s_p2_768_stack_seed7.csv"),
    ("seed=42", "21_yolo11s_p2_768_stack_seed42.csv"),
    ("seed=1",  "22_yolo11s_p2_768_stack_seed1.csv"),
]

CLASSES = ["Dormant", "Silver Tip", "Green Tip",
           "Pink Cluster", "Bloom", "Petal Fall"]


def read_metric(path: Path, key: str):
    if not path.exists():
        return None
    with open(path, "r") as f:
        for row in csv.reader(f):
            if row and row[0].strip() == key:
                try:
                    return float(row[1])
                except ValueError:
                    return None
    return None


def main():
    print("=" * 72)
    print("MULTI-SEED AGGREGATION  —  YOLO11s-P2-768-stack")
    print("=" * 72)

    map50_vals, map5095_vals = [], []
    per_class_vals = {c: [] for c in CLASSES}
    rows = [["Seed", "mAP@0.5", "mAP@0.5:0.95"]]
    for seed, fname in SOURCES:
        p = RES / fname
        m50 = read_metric(p, "mAP50")
        m95 = read_metric(p, "mAP50-95")
        if m50 is None:
            print(f"  [skip] {fname} not found — re-run after training finishes")
            rows.append([seed, "—", "—"])
            continue
        rows.append([seed, f"{m50:.4f}", f"{m95:.4f}" if m95 else "—"])
        map50_vals.append(m50)
        if m95:
            map5095_vals.append(m95)
        for c in CLASSES:
            v = read_metric(p, f"AP50_{c}")
            if v is not None:
                per_class_vals[c].append(v)
        print(f"  {seed:<8s}  mAP@0.5 = {m50:.4f}   mAP@0.5:0.95 = "
              f"{m95:.4f}" if m95 else f"  {seed:<8s}  mAP@0.5 = {m50:.4f}")

    print()
    if len(map50_vals) >= 2:
        mean50 = statistics.mean(map50_vals)
        std50  = statistics.stdev(map50_vals)
        rows.append(["mean", f"{mean50:.4f}", f"{statistics.mean(map5095_vals):.4f}" if map5095_vals else "—"])
        rows.append(["std",  f"{std50:.4f}", f"{statistics.stdev(map5095_vals):.4f}" if len(map5095_vals) >= 2 else "—"])

        print(f"  mAP@0.5      mean ± std : {mean50:.4f} ± {std50:.4f}")
        if len(map5095_vals) >= 2:
            mean95 = statistics.mean(map5095_vals)
            std95  = statistics.stdev(map5095_vals)
            print(f"  mAP@0.5:0.95 mean ± std : {mean95:.4f} ± {std95:.4f}")

        print()
        if std50 < 0.005:
            print("  ✓ STABLE  (σ < 0.005)")
            print(f"  → Abstract update:")
            print(f"    'multi-seed validation: {mean50:.4f} ± {std50:.4f}")
            print(f"     across seeds {{7, 42, 1}}'")
        else:
            print("  ⚠  σ ≥ 0.005  — keep as 'single-seed empirical validation'")

        # Per-class table
        print()
        print(f"  {'Class':<14}{'mean':>10}{'std':>10}")
        for c in CLASSES:
            vals = per_class_vals[c]
            if len(vals) >= 2:
                print(f"  {c:<14}{statistics.mean(vals):>10.4f}"
                      f"{statistics.stdev(vals):>10.4f}")
    else:
        print("  Not enough seeds finished. Re-run after script 21 and 22.")

    out = RES / "23_multi_seed_summary.csv"
    with open(out, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\n  Saved: {out}")


if __name__ == "__main__":
    main()
