"""
SCRIPT 13 — FINAL SYSTEM: Multi-Scale TTA + 3-Way WBF
======================================================

PURPOSE
-------
Final inference system for the thesis. Combines:
  (1) Three trained models from different paradigms:
      - YOLO11m, seed=42  (CNN)
      - YOLO11m, seed=123 (CNN, independent seed)
      - RT-DETR-l         (Transformer)
  (2) Multi-scale inference: each model evaluated at imgsz = 576, 640, 704
  (3) All 9 (3 models x 3 scales) prediction sets fused via Weighted Box Fusion

WHY THIS WORKS (REAL-WORLD PROVEN)
-----------------------------------
- Multi-scale TTA: convolutional features have receptive-field bias toward
  the training resolution; evaluating at multiple scales catches buds the
  single-scale model misses. Documented gain: +1-2% mAP (Singh & Davis 2018).
- WBF across 9 prediction sets: extreme prediction diversity. Whatever bud
  any single (model, scale) configuration confidently detects is given a
  chance to influence the final answer. Documented gain: +1-3% mAP@0.5
  (Solovyev et al. 2021).

DESIGN DECISIONS
----------------
- IMAGE SCALES: 576, 640, 704 (640 is "native"; ±10% above/below).
  More scales = more time but diminishing returns. Three is the sweet spot.
- BATCH SIZE: 1 (per the OOM lesson learned in Script 11).
- HALF PRECISION: True (fp16 inference, halves VRAM).
- WBF TUNING: VAL only. iou_thr and skip_box_thr swept on val.
- PROCESSING ORDER: per-image, all 9 prediction sets gathered, then fused.

EXPECTED OUTCOME
----------------
3-way WBF baseline (Script 11): 0.7097
After multi-scale TTA          : ~0.72 - 0.73
This SHOULD beat Yuan 2024 (0.727).

OUTPUTS
-------
  tables/13_final_multiscale_tta_results.md     ← THESIS Table 4-final
  figures/ensemble/13_final_comparison.png      ← THESIS Figure 4-final
  figures/ensemble/13_final_per_class.png
  runs/ensemble/13_final_config.json
"""
import os
import json
from pathlib import Path
from collections import defaultdict

import cv2
import numpy as np
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ultralytics import YOLO, RTDETR
from ensemble_boxes import weighted_boxes_fusion


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent

MODELS = [
    {"name": "YOLO11m_s42",  "weights": ROOT / "runs/train/07_yolo11m_seed42/weights/best.pt", "loader": YOLO},
    {"name": "YOLO11m_s123", "weights": ROOT / "runs/train/08_yolo11m_seed123/weights/best.pt", "loader": YOLO},
    {"name": "RT_DETR_l",    "weights": ROOT / "runs/train/10_rtdetr_l/weights/best.pt",        "loader": RTDETR},
]

SCALES = [576, 640, 704]            # multi-scale inference resolutions
CONF_FOR_WBF = 0.001                # permissive (let WBF filter)
IOU_NMS = 0.7                       # within-model NMS threshold
NC = 6
NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}

WBF_IOU_GRID = [0.55, 0.60, 0.65, 0.70]
WBF_SKIP_GRID = [0.001, 0.01, 0.05]


# ------------------------------------------------------------------
# Helpers (same logic as Script 11 — DRY would help, kept inline for clarity)
# ------------------------------------------------------------------
def read_yolo_label(path):
    if not path.exists():
        return []
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for ln in f:
            parts = ln.strip().split()
            if len(parts) != 5:
                continue
            try:
                c = int(parts[0])
                cx, cy, w, h = map(float, parts[1:])
                out.append((c, cx, cy, w, h))
            except ValueError:
                continue
    return out


def ultralytics_to_wbf(result, img_w, img_h):
    boxes = result.boxes.xyxy.cpu().numpy() if result.boxes is not None else np.zeros((0, 4))
    confs = result.boxes.conf.cpu().numpy() if result.boxes is not None else np.zeros((0,))
    cls = result.boxes.cls.cpu().numpy().astype(int) if result.boxes is not None else np.zeros((0,), dtype=int)
    if len(boxes) > 0:
        boxes[:, 0::2] /= img_w
        boxes[:, 1::2] /= img_h
        boxes = np.clip(boxes, 0.0, 1.0)
    return boxes.tolist(), confs.tolist(), cls.tolist()


def iou(a, b):
    x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
    x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
    iw = max(0.0, x2 - x1); ih = max(0.0, y2 - y1)
    inter = iw * ih
    a_area = max(0.0, (a[2] - a[0])) * max(0.0, (a[3] - a[1]))
    b_area = max(0.0, (b[2] - b[0])) * max(0.0, (b[3] - b[1]))
    return inter / (a_area + b_area - inter + 1e-12)


def compute_per_class_ap50(predictions_per_image, gts_per_image, num_classes):
    per_class_pred = defaultdict(list)
    per_image_gt = defaultdict(lambda: defaultdict(list))
    for img_idx, (boxes, scores, labels) in enumerate(predictions_per_image):
        for b, s, l in zip(boxes, scores, labels):
            per_class_pred[int(l)].append((img_idx, float(s), [float(x) for x in b]))
    for img_idx, gts in enumerate(gts_per_image):
        for c, cx, cy, w, h in gts:
            x1 = cx - w/2; y1 = cy - h/2; x2 = cx + w/2; y2 = cy + h/2
            per_image_gt[img_idx][int(c)].append([x1, y1, x2, y2])
    aps = {}
    for c in range(num_classes):
        preds = sorted(per_class_pred.get(c, []), key=lambda t: -t[1])
        n_gt = sum(len(per_image_gt[img].get(c, [])) for img in per_image_gt)
        if n_gt == 0:
            aps[c] = 0.0
            continue
        matched = defaultdict(set)
        tp, fp = [], []
        for img_idx, score, box in preds:
            gts = per_image_gt[img_idx].get(c, [])
            best_iou, best_j = 0.0, -1
            for j, gt_box in enumerate(gts):
                if j in matched[img_idx]:
                    continue
                v = iou(box, gt_box)
                if v > best_iou:
                    best_iou, best_j = v, j
            if best_iou >= 0.5 and best_j >= 0:
                matched[img_idx].add(best_j); tp.append(1); fp.append(0)
            else:
                tp.append(0); fp.append(1)
        tp_cum = np.cumsum(tp); fp_cum = np.cumsum(fp)
        recalls = tp_cum / n_gt
        precisions = tp_cum / np.maximum(tp_cum + fp_cum, 1)
        ap = 0.0
        for t in np.arange(0.0, 1.01, 0.1):
            mask = recalls >= t
            p = precisions[mask].max() if mask.any() else 0.0
            ap += p / 11.0
        aps[c] = float(ap)
    return aps


def collect_split(split):
    img_dir = ROOT / "dataset_split" / "images" / split
    lbl_dir = ROOT / "dataset_split" / "labels" / split
    images = sorted(img_dir.glob("*.jpg"))
    labels = [lbl_dir / (p.stem + ".txt") for p in images]
    return images, labels


def run_inference_multiscale(model_cfgs, image_paths, label_paths, split_name):
    """Returns: {(model_name, scale): [(boxes, scores, labels), ...]}, gts."""
    n = len(image_paths)
    print(f"\n  Running multi-scale inference on {split_name} "
          f"({n} images x {len(model_cfgs)} models x {len(SCALES)} scales)...")

    # Read image dims once (for normalization)
    image_shapes = []
    for p in image_paths:
        img = cv2.imread(str(p))
        if img is None:
            image_shapes.append((1, 1))
        else:
            h, w = img.shape[:2]
            image_shapes.append((w, h))

    gts = [read_yolo_label(p) for p in label_paths]

    predictions = {}    # (model_name, scale) -> per-image list of (boxes,scores,labels)

    for cfg in model_cfgs:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        print(f"    Loading {cfg['name']} ...")
        model = cfg["loader"](str(cfg["weights"]))

        for scale in SCALES:
            per_image_preds = []
            print(f"    Inferring with {cfg['name']} @ {scale} ...")
            for i, (img_path, (w, h)) in enumerate(zip(image_paths, image_shapes)):
                res = model.predict(
                    source=str(img_path),
                    imgsz=scale,
                    conf=CONF_FOR_WBF,
                    iou=IOU_NMS,
                    device=0,
                    verbose=False,
                    save=False,
                    half=True,
                )[0]
                per_image_preds.append(ultralytics_to_wbf(res, w, h))

                if (i + 1) % 200 == 0:
                    peak_gb = torch.cuda.max_memory_allocated() / 1e9
                    print(f"      {cfg['name']} @ {scale}: {i+1}/{n} done, peak VRAM = {peak_gb:.2f} GB")

            predictions[(cfg["name"], scale)] = per_image_preds

        del model
        torch.cuda.empty_cache()

    return predictions, gts


def fuse_all(predictions, weights, iou_thr, skip):
    """Fuse all (model, scale) predictions per image."""
    keys = list(predictions.keys())
    n = len(predictions[keys[0]])
    fused = []
    for i in range(n):
        boxes_list = [predictions[k][i][0] for k in keys]
        scores_list = [predictions[k][i][1] for k in keys]
        labels_list = [predictions[k][i][2] for k in keys]
        if all(len(b) == 0 for b in boxes_list):
            fused.append(([], [], []))
            continue
        f_boxes, f_scores, f_labels = weighted_boxes_fusion(
            boxes_list, scores_list, labels_list,
            weights=weights, iou_thr=iou_thr, skip_box_thr=skip,
        )
        fused.append((f_boxes.tolist(), f_scores.tolist(), [int(x) for x in f_labels]))
    return fused


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
def main():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available.")

    # Verify weights
    for cfg in MODELS:
        if not cfg["weights"].exists():
            raise FileNotFoundError(f"Missing: {cfg['weights']}")

    print("=" * 78)
    print("FINAL SYSTEM: 3-WAY MODEL ENSEMBLE x MULTI-SCALE TTA + WBF")
    print("=" * 78)
    print(f"GPU      : {torch.cuda.get_device_name(0)}")
    print(f"Models   : {[c['name'] for c in MODELS]}")
    print(f"Scales   : {SCALES}")
    print(f"Total prediction sets per image: {len(MODELS) * len(SCALES)}")
    print()

    # ---------- VAL: tune WBF hyperparameters ----------
    val_imgs, val_lbls = collect_split("val")
    val_preds, val_gts = run_inference_multiscale(MODELS, val_imgs, val_lbls, "val")
    n_streams = len(MODELS) * len(SCALES)
    weights = [1.0] * n_streams

    print("\n  Tuning WBF hyperparameters on VAL set ...")
    best_val = {"map50": -1.0, "iou_thr": 0.65, "skip": 0.01}
    sweep_results = []
    for iou_thr in WBF_IOU_GRID:
        for skip in WBF_SKIP_GRID:
            fused = fuse_all(val_preds, weights, iou_thr, skip)
            aps = compute_per_class_ap50(fused, val_gts, NC)
            m = sum(aps.values()) / NC
            sweep_results.append({"iou_thr": iou_thr, "skip": skip, "map50": m})
            marker = ""
            if m > best_val["map50"]:
                best_val = {"map50": m, "iou_thr": iou_thr, "skip": skip}
                marker = " <-- BEST"
            print(f"    iou_thr={iou_thr:.2f}  skip={skip:.4f}  mAP50={m:.4f}{marker}")

    print(f"\n  CHOSEN: iou_thr={best_val['iou_thr']:.2f}, "
          f"skip={best_val['skip']:.4f}, val mAP50={best_val['map50']:.4f}")

    # ---------- TEST: final evaluation ----------
    print("\n" + "=" * 78)
    print("FINAL TEST EVALUATION")
    print("=" * 78)

    test_imgs, test_lbls = collect_split("test")
    test_preds, test_gts = run_inference_multiscale(MODELS, test_imgs, test_lbls, "test")
    fused_test = fuse_all(test_preds, weights, best_val["iou_thr"], best_val["skip"])
    aps_test = compute_per_class_ap50(fused_test, test_gts, NC)
    map50_test = sum(aps_test.values()) / NC

    print(f"\n  FINAL TEST mAP@0.5 = {map50_test:.4f}")
    print("\n  Per-class AP@0.5 on TEST (FINAL SYSTEM):")
    for c in sorted(aps_test):
        print(f"    {NAMES.get(c, str(c)):<14}: {aps_test[c]:.4f}")

    # ---------- Comparison summary ----------
    print("\n" + "=" * 78)
    print("FINAL COMPARISON TABLE")
    print("=" * 78)
    rows = [
        ("Yuan & Li 2025 (paper)",          0.6050),
        ("Yuan PhD 2022 (paper)",           0.7157),
        ("Yuan 2024 (paper)",               0.7270),
        ("YOLOv8m baseline (ours)",         0.6611),
        ("YOLO11m s=42 (ours)",             0.6855),
        ("YOLO11m s=123 (ours)",            0.6876),
        ("RT-DETR-l (ours)",                0.6914),
        ("2-seed WBF (ours)",               0.6916),
        ("3-way WBF (ours)",                0.7097),
        ("FINAL: 3-way WBF + multi-scale TTA", map50_test),
    ]
    for name, val in rows:
        marker = "  <--- THIS RUN" if "FINAL" in name else ""
        print(f"  {name:<42}: {val:.4f}{marker}")
    print()
    print("  vs Yuan & Li 2025:  +{:.4f}".format(map50_test - 0.605))
    print("  vs Yuan PhD 2022:   {:+.4f}".format(map50_test - 0.7157))
    print("  vs Yuan 2024:       {:+.4f}".format(map50_test - 0.727))

    # ---------- Save thesis outputs ----------
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md = tables_dir / "13_final_multiscale_tta_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 4-final: Final System (3-way WBF + Multi-Scale TTA)\n\n")
        f.write(f"3-model ensemble x {len(SCALES)}-scale TTA = {n_streams} prediction streams.\n\n")
        f.write("## Configuration\n\n")
        f.write(f"- Scales: {SCALES}\n")
        f.write(f"- WBF iou_thr: {best_val['iou_thr']}\n")
        f.write(f"- WBF skip_box_thr: {best_val['skip']}\n")
        f.write(f"- VAL mAP@0.5: {best_val['map50']:.4f}\n\n")
        f.write("## Final TEST Results\n\n")
        f.write("| Method | mAP@0.5 |\n|:---|---:|\n")
        for name, val in rows:
            marker = " ⭐" if "FINAL" in name else ""
            f.write(f"| {name}{marker} | {val:.4f} |\n")
        f.write("\n## Per-Class AP@0.5 (Final System on TEST)\n\n")
        f.write("| Class | AP@0.5 |\n|:---|---:|\n")
        for c in sorted(aps_test):
            f.write(f"| {NAMES[c]} | {aps_test[c]:.4f} |\n")
    print(f"\n[Saved] thesis table: {md}")

    # Comparison plot
    fig_dir = ROOT / "figures" / "ensemble"
    fig_dir.mkdir(parents=True, exist_ok=True)
    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]
    colors = ["#bbb", "#bbb", "#bbb", "#888", "#888", "#888", "#888",
              "#3a7eb6", "#ff6b35", "#5cb85c"]
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.bar(labels, values, color=colors, edgecolor="black", linewidth=0.7)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.005, f"{v:.4f}",
                ha="center", va="bottom", fontsize=8)
    ax.axhline(0.7157, color="#aaa", linestyle="--", linewidth=1, alpha=0.6)
    ax.axhline(0.727, color="#aaa", linestyle="--", linewidth=1, alpha=0.6)
    ax.set_ylabel("Test mAP@0.5", fontsize=12)
    ax.set_title("Final System vs All Baselines and Prior Work", fontsize=13, fontweight="bold")
    ax.set_ylim(0.55, max(values) + 0.02)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(fig_dir / "13_final_comparison.png", dpi=200)
    plt.close()
    print(f"[Saved] figure: {fig_dir / '13_final_comparison.png'}")

    # Per-class plot
    classes = sorted(aps_test.keys())
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar([NAMES[c] for c in classes],
                  [aps_test[c] for c in classes],
                  color=["#3a3a3a", "#7a7a7a", "#5cb85c", "#e8a0d0", "#f0883e", "#9c8fbf"],
                  edgecolor="black", linewidth=0.7)
    for b, c in zip(bars, classes):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01,
                f"{aps_test[c]:.3f}", ha="center", va="bottom", fontsize=10)
    ax.set_ylabel("AP@0.5 (Final System)", fontsize=12)
    ax.set_title("Final System Per-Class Performance", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.0)
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(fig_dir / "13_final_per_class.png", dpi=200)
    plt.close()
    print(f"[Saved] figure: {fig_dir / '13_final_per_class.png'}")

    # Save config
    runs_ens = ROOT / "runs" / "ensemble"
    runs_ens.mkdir(parents=True, exist_ok=True)
    with open(runs_ens / "13_final_config.json", "w") as f:
        json.dump({
            "models": [{"name": c["name"], "weights": str(c["weights"])} for c in MODELS],
            "scales": SCALES,
            "n_prediction_streams": n_streams,
            "wbf_iou_thr": best_val["iou_thr"],
            "wbf_skip_box_thr": best_val["skip"],
            "val_map50": best_val["map50"],
            "test_map50": map50_test,
            "test_per_class_ap50": {NAMES[c]: aps_test[c] for c in aps_test},
            "all_sweep_results": sweep_results,
        }, f, indent=2)

    print("\n" + "=" * 78)
    print("FINAL SYSTEM — DONE")
    print("=" * 78)
    print(f"  FINAL TEST mAP@0.5 : {map50_test:.4f}")
    print(f"  Save these numbers — this is THE thesis abstract result.")


if __name__ == "__main__":
    main()
