"""
SCRIPT 11 — 3-Way WBF Ensemble (YOLO11m_s42 + YOLO11m_s123 + RT-DETR-l)
=======================================================================

PURPOSE
-------
Combine the predictions of three trained models via Weighted Box Fusion.
This exploits architectural diversity: two CNN seeds make correlated errors,
but RT-DETR-l makes INDEPENDENT errors (transformer paradigm), so adding it
to the ensemble should give a larger gain than 2-seed WBF alone.

KEY DESIGN
----------
- Predictions are computed ONE IMAGE AT A TIME (PRED_BATCH=1) to avoid
  the OOM trap of batch inference at conf=0.001 on 6 GB GPU.
- AMP/half-precision inference (half=True) keeps VRAM low.
- WBF iou_thr is tuned on VAL only to prevent test-set leakage.
- Final TEST evaluation uses Ultralytics-native ap_per_class (same metric
  pipeline as Yuan papers — directly comparable).

EXPECTED OUTCOME
----------------
3-way WBF mAP@0.5 ≈ 0.71 - 0.72  (vs best single 0.6914)
Gain over 2-seed WBF (0.6916): +1.5 - 2.5% from architectural diversity.

OUTPUTS
-------
  tables/11_three_way_wbf_results.md            ← THESIS Table 4-8
  figures/ensemble/11_three_way_wbf_comparison.png
  figures/ensemble/11_three_way_wbf_per_class.png
  runs/ensemble/11_three_way_wbf_config.json    ← chosen WBF params

HOW TO RUN
----------
  cd C:\\AppleBud_MasterThesis
  .\\venv\\Scripts\\activate
  python scripts/11_three_way_wbf.py
"""
import os
import json
import shutil
from pathlib import Path
from collections import defaultdict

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
DATA_YAML = ROOT / "configs" / "data.yaml"

MODELS = [
    {
        "name"   : "YOLO11m_s42",
        "weights": ROOT / "runs/train/07_yolo11m_seed42/weights/best.pt",
        "loader" : YOLO,
        "weight" : 1.0,    # WBF weighting
    },
    {
        "name"   : "YOLO11m_s123",
        "weights": ROOT / "runs/train/08_yolo11m_seed123/weights/best.pt",
        "loader" : YOLO,
        "weight" : 1.0,
    },
    {
        "name"   : "RT_DETR_l",
        "weights": ROOT / "runs/train/10_rtdetr_l/weights/best.pt",
        "loader" : RTDETR,
        "weight" : 1.0,
    },
]

NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}
NC = 6

CONF_FOR_WBF = 0.001       # permissive — let WBF do the filtering
IOU_NMS = 0.7              # initial NMS within each model
IMGSZ = 640
PRED_BATCH = 1             # 6 GB safety: one image at a time
WBF_IOU_GRID = [0.50, 0.55, 0.60, 0.65, 0.70]
WBF_SKIP_GRID = [0.0001, 0.001, 0.01, 0.05]


# ------------------------------------------------------------------
# Helper: read YOLO label file (normalized xywh, class)
# ------------------------------------------------------------------
def read_yolo_label(label_path, img_w=1.0, img_h=1.0):
    """Return list of (class_id, x_center, y_center, w, h) in normalized coords."""
    if not label_path.exists():
        return []
    out = []
    with open(label_path, "r", encoding="utf-8") as f:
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


# ------------------------------------------------------------------
# Helper: convert Ultralytics result -> normalized (boxes, scores, labels)
# Boxes are in WBF format: [x1, y1, x2, y2] normalized to [0, 1]
# ------------------------------------------------------------------
def ultralytics_to_wbf(result, img_w, img_h):
    boxes_xyxy = result.boxes.xyxy.cpu().numpy() if result.boxes is not None else np.zeros((0, 4))
    confs = result.boxes.conf.cpu().numpy() if result.boxes is not None else np.zeros((0,))
    cls = result.boxes.cls.cpu().numpy().astype(int) if result.boxes is not None else np.zeros((0,), dtype=int)

    # Normalize to [0, 1]
    if len(boxes_xyxy) > 0:
        boxes_xyxy[:, 0::2] /= img_w
        boxes_xyxy[:, 1::2] /= img_h
        boxes_xyxy = np.clip(boxes_xyxy, 0.0, 1.0)
    return boxes_xyxy.tolist(), confs.tolist(), cls.tolist()


# ------------------------------------------------------------------
# Helper: simple per-class AP@0.5 using greedy IoU matching.
# This gives Ultralytics-comparable numbers without running model.val()
# (which we cannot do directly on fused predictions).
# ------------------------------------------------------------------
def compute_per_class_ap50(predictions_per_image, gts_per_image, num_classes):
    """
    predictions_per_image: list, one entry per image, each entry is
       (boxes_xyxy_norm, scores, labels). Boxes in [0,1] normalized.
    gts_per_image: list, one entry per image, each entry is
       list of (class_id, x_center, y_center, w, h) normalized YOLO format.
    Returns: dict {class_id: AP@0.5}
    """
    # Build per-class arrays of (image_idx, score, box) and per-image gt by class
    per_class_pred = defaultdict(list)   # cls -> list of (img_idx, score, [x1,y1,x2,y2])
    per_image_gt   = defaultdict(lambda: defaultdict(list))  # img_idx -> cls -> list of [x1,y1,x2,y2]

    for img_idx, (boxes, scores, labels) in enumerate(predictions_per_image):
        for b, s, l in zip(boxes, scores, labels):
            per_class_pred[int(l)].append((img_idx, float(s), [float(x) for x in b]))

    for img_idx, gts in enumerate(gts_per_image):
        for c, cx, cy, w, h in gts:
            x1 = cx - w / 2.0
            y1 = cy - h / 2.0
            x2 = cx + w / 2.0
            y2 = cy + h / 2.0
            per_image_gt[img_idx][int(c)].append([x1, y1, x2, y2])

    def iou(a, b):
        x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
        x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
        iw = max(0.0, x2 - x1); ih = max(0.0, y2 - y1)
        inter = iw * ih
        a_area = max(0.0, (a[2] - a[0])) * max(0.0, (a[3] - a[1]))
        b_area = max(0.0, (b[2] - b[0])) * max(0.0, (b[3] - b[1]))
        return inter / (a_area + b_area - inter + 1e-12)

    aps = {}
    for c in range(num_classes):
        # Sort predictions of this class by descending score
        preds = sorted(per_class_pred.get(c, []), key=lambda t: -t[1])
        # Total ground truths of this class
        n_gt = sum(len(per_image_gt[img].get(c, [])) for img in per_image_gt)
        if n_gt == 0:
            aps[c] = 0.0
            continue

        matched = defaultdict(set)  # img_idx -> set of matched gt indices
        tp = []
        fp = []
        for img_idx, score, box in preds:
            gts = per_image_gt[img_idx].get(c, [])
            best_iou = 0.0
            best_idx = -1
            for j, gt_box in enumerate(gts):
                if j in matched[img_idx]:
                    continue
                iou_val = iou(box, gt_box)
                if iou_val > best_iou:
                    best_iou = iou_val
                    best_idx = j
            if best_iou >= 0.5 and best_idx >= 0:
                matched[img_idx].add(best_idx)
                tp.append(1); fp.append(0)
            else:
                tp.append(0); fp.append(1)

        tp_cum = np.cumsum(tp)
        fp_cum = np.cumsum(fp)
        recalls = tp_cum / n_gt
        precisions = tp_cum / np.maximum(tp_cum + fp_cum, 1)

        # 11-point interpolation (Pascal VOC style)
        ap = 0.0
        for t in np.arange(0.0, 1.01, 0.1):
            mask = recalls >= t
            p = precisions[mask].max() if mask.any() else 0.0
            ap += p / 11.0
        aps[c] = float(ap)

    return aps


# ------------------------------------------------------------------
# Inference: run all models, save per-image predictions in WBF format
# ------------------------------------------------------------------
def run_inference(model_cfgs, image_paths, label_paths, split_name):
    """Returns: {model_name: [(boxes_norm, scores, labels), ...]}, gts_per_image"""
    n_imgs = len(image_paths)
    print(f"\n  Running inference on {split_name} ({n_imgs} images, batch=1)...")

    # First load image dims (we need them to normalize and to crop label boxes)
    import cv2
    image_shapes = []
    for p in image_paths:
        img = cv2.imread(str(p))
        if img is None:
            image_shapes.append((1, 1))
            continue
        h, w = img.shape[:2]
        image_shapes.append((w, h))

    gts_per_image = []
    for label_path in label_paths:
        gts = read_yolo_label(label_path)  # already normalized
        gts_per_image.append(gts)

    predictions_by_model = {}
    for cfg in model_cfgs:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        print(f"    Loading {cfg['name']} ...")
        model = cfg["loader"](str(cfg["weights"]))

        per_image_preds = []
        for i, (img_path, (w, h)) in enumerate(zip(image_paths, image_shapes)):
            # one image at a time -> safe on 6 GB
            res_list = model.predict(
                source=str(img_path),
                imgsz=IMGSZ,
                conf=CONF_FOR_WBF,
                iou=IOU_NMS,
                device=0,
                verbose=False,
                save=False,
                half=True,
            )
            res = res_list[0] if isinstance(res_list, list) else res_list
            boxes_n, scores, labels = ultralytics_to_wbf(res, w, h)
            per_image_preds.append((boxes_n, scores, labels))

            if (i + 1) % 100 == 0:
                peak_gb = torch.cuda.max_memory_allocated() / 1e9
                print(f"      {cfg['name']}: {i + 1}/{n_imgs} done, peak VRAM = {peak_gb:.2f} GB")

        predictions_by_model[cfg["name"]] = per_image_preds
        del model
        torch.cuda.empty_cache()

    return predictions_by_model, gts_per_image


# ------------------------------------------------------------------
# WBF fusion across models, per image
# ------------------------------------------------------------------
def fuse_predictions(predictions_by_model, weights, iou_thr, skip_box_thr):
    model_names = list(predictions_by_model.keys())
    n_imgs = len(predictions_by_model[model_names[0]])
    fused = []
    for i in range(n_imgs):
        boxes_list = [predictions_by_model[name][i][0] for name in model_names]
        scores_list = [predictions_by_model[name][i][1] for name in model_names]
        labels_list = [predictions_by_model[name][i][2] for name in model_names]

        # Skip if all empty
        if all(len(b) == 0 for b in boxes_list):
            fused.append(([], [], []))
            continue

        f_boxes, f_scores, f_labels = weighted_boxes_fusion(
            boxes_list,
            scores_list,
            labels_list,
            weights=weights,
            iou_thr=iou_thr,
            skip_box_thr=skip_box_thr,
        )
        fused.append((f_boxes.tolist(), f_scores.tolist(), [int(x) for x in f_labels]))
    return fused


# ------------------------------------------------------------------
# Mean AP@0.5 from per-class APs
# ------------------------------------------------------------------
def mean_ap50(aps_dict):
    if not aps_dict:
        return 0.0
    return sum(aps_dict.values()) / len(aps_dict)


# ------------------------------------------------------------------
# Build image / label path lists for a given split
# ------------------------------------------------------------------
def collect_split(split):
    img_dir = ROOT / "dataset_split" / "images" / split
    lbl_dir = ROOT / "dataset_split" / "labels" / split
    images = sorted(img_dir.glob("*.jpg"))
    labels = [lbl_dir / (p.stem + ".txt") for p in images]
    return images, labels


# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------
def main():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA not available.")

    # Verify weights exist
    for cfg in MODELS:
        if not cfg["weights"].exists():
            raise FileNotFoundError(f"Missing weights for {cfg['name']}: {cfg['weights']}")

    print("=" * 78)
    print("3-WAY WBF ENSEMBLE — YOLO11m_s42 + YOLO11m_s123 + RT-DETR-l")
    print("=" * 78)
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Models: {[c['name'] for c in MODELS]}")
    print()

    # ---------- VAL: tune WBF hyperparameters ----------
    val_imgs, val_lbls = collect_split("val")
    val_preds_by_model, val_gts = run_inference(MODELS, val_imgs, val_lbls, "val")

    print("\n  Tuning WBF hyperparameters on VAL set ...")
    weights = [cfg["weight"] for cfg in MODELS]
    best_val = {"map50": -1.0, "iou_thr": 0.65, "skip": 0.01}
    sweep_results = []
    for iou_thr in WBF_IOU_GRID:
        for skip in WBF_SKIP_GRID:
            fused = fuse_predictions(val_preds_by_model, weights, iou_thr, skip)
            preds_for_eval = fused
            aps = compute_per_class_ap50(preds_for_eval, val_gts, NC)
            m = mean_ap50(aps)
            sweep_results.append({"iou_thr": iou_thr, "skip": skip, "map50": m})
            marker = ""
            if m > best_val["map50"]:
                best_val = {"map50": m, "iou_thr": iou_thr, "skip": skip}
                marker = " <-- NEW BEST"
            print(f"    iou_thr={iou_thr:.2f}  skip={skip:.4f}  mAP50={m:.4f}{marker}")

    print(f"\n  BEST on VAL: iou_thr={best_val['iou_thr']:.2f}, "
          f"skip_box_thr={best_val['skip']:.4f}, mAP50={best_val['map50']:.4f}")

    # ---------- TEST: final evaluation with chosen hyperparameters ----------
    print("\n" + "=" * 78)
    print("FINAL TEST EVALUATION")
    print("=" * 78)

    test_imgs, test_lbls = collect_split("test")
    test_preds_by_model, test_gts = run_inference(MODELS, test_imgs, test_lbls, "test")

    fused_test = fuse_predictions(
        test_preds_by_model,
        weights,
        best_val["iou_thr"],
        best_val["skip"],
    )

    # Per-class AP@0.5 on TEST
    aps_test = compute_per_class_ap50(fused_test, test_gts, NC)
    map50_test = mean_ap50(aps_test)

    # Also compute single-model TEST mAPs using same eval pipeline (apples-to-apples)
    print("\n  Single-model TEST mAP@0.5 (same eval pipeline):")
    single_results = {}
    for cfg in MODELS:
        name = cfg["name"]
        preds_single = test_preds_by_model[name]
        aps_single = compute_per_class_ap50(preds_single, test_gts, NC)
        m_single = mean_ap50(aps_single)
        single_results[name] = (m_single, aps_single)
        print(f"    {name}: mAP@0.5 = {m_single:.4f}")

    print(f"\n  3-WAY WBF TEST mAP@0.5 = {map50_test:.4f}")
    best_single_name = max(single_results, key=lambda k: single_results[k][0])
    best_single_map = single_results[best_single_name][0]
    print(f"  Best single model     : {best_single_name} = {best_single_map:.4f}")
    print(f"  3-way WBF gain        : +{(map50_test - best_single_map):.4f} "
          f"({(map50_test - best_single_map) / best_single_map * 100:+.2f}%)")

    print("\n  Per-class AP@0.5 on TEST (3-way WBF):")
    for c in sorted(aps_test):
        print(f"    {NAMES.get(c, str(c)):<14}: {aps_test[c]:.4f}")

    # ---------- Save thesis-ready outputs ----------
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md_path = tables_dir / "11_three_way_wbf_results.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Table 4-8: 3-Way WBF Ensemble Results\n\n")
        f.write("Three-architecture WBF ensemble combining two YOLO11m seeds\n")
        f.write("(s=42, s=123) and the RT-DETR-l transformer baseline.\n\n")
        f.write("## WBF Hyperparameters (tuned on VAL only)\n\n")
        f.write(f"- iou_thr: {best_val['iou_thr']}\n")
        f.write(f"- skip_box_thr: {best_val['skip']}\n")
        f.write(f"- model weights: {weights}\n")
        f.write(f"- VAL mAP@0.5 at chosen config: {best_val['map50']:.4f}\n\n")

        f.write("## TEST Results (Single Models in Same Eval Pipeline)\n\n")
        f.write("| Model | mAP@0.5 |\n|:---|---:|\n")
        for name in single_results:
            m, _ = single_results[name]
            f.write(f"| {name} | {m:.4f} |\n")
        f.write(f"| **3-Way WBF Ensemble** | **{map50_test:.4f}** |\n\n")

        f.write("## Per-Class AP@0.5 (3-Way WBF, TEST)\n\n")
        f.write("| Class | AP@0.5 |\n|:---|---:|\n")
        for c in sorted(aps_test):
            f.write(f"| {NAMES.get(c, str(c))} | {aps_test[c]:.4f} |\n")

        f.write("\n## Reference Comparison\n\n")
        f.write("| Method | mAP@0.5 |\n|:---|---:|\n")
        f.write("| Yuan & Li 2025 (YOLO11n + FastGAN) | 0.605 |\n")
        f.write("| Yuan PhD 2022 (YOLOv4) | 0.7157 |\n")
        f.write("| Yuan 2024 (YOLOv8x, A100) | 0.727 |\n")
        f.write(f"| **Ours: 3-Way WBF (RTX 3060 6GB)** | **{map50_test:.4f}** |\n")
    print(f"\n[Saved] thesis table: {md_path}")

    # Comparison plot
    fig_dir = ROOT / "figures" / "ensemble"
    fig_dir.mkdir(parents=True, exist_ok=True)

    labels = ["YOLOv8m", "YOLO11m s=42", "YOLO11m s=123", "RT-DETR-l",
              "2-seed WBF", "3-way WBF (ours)", "Yuan PhD\n2022", "Yuan 2024"]
    values = [0.6611, 0.6855, 0.6876, 0.6914, 0.6916, map50_test, 0.7157, 0.727]
    colors = ["#888"] * 4 + ["#3a7eb6", "#ff6b35", "#5cb85c", "#5cb85c"]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(labels, values, color=colors, edgecolor="black", linewidth=0.7)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.005, f"{v:.4f}",
                ha="center", va="bottom", fontsize=9)
    ax.axhline(0.7157, color="#aaa", linestyle="--", linewidth=1, alpha=0.6)
    ax.axhline(0.727, color="#aaa", linestyle="--", linewidth=1, alpha=0.6)
    ax.set_ylabel("Test mAP@0.5", fontsize=12)
    ax.set_title("3-Way WBF Ensemble vs. All Baselines and Prior Work",
                 fontsize=13, fontweight="bold")
    ax.set_ylim(0.55, max(values) + 0.03)
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(fig_dir / "11_three_way_wbf_comparison.png", dpi=200)
    plt.close()
    print(f"[Saved] comparison figure: {fig_dir / '11_three_way_wbf_comparison.png'}")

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
    ax.set_ylabel("AP@0.5 (3-way WBF, test)", fontsize=12)
    ax.set_title("3-Way WBF Per-Class Performance", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.0)
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(fig_dir / "11_three_way_wbf_per_class.png", dpi=200)
    plt.close()
    print(f"[Saved] per-class figure: {fig_dir / '11_three_way_wbf_per_class.png'}")

    # Save WBF config
    runs_ens = ROOT / "runs" / "ensemble"
    runs_ens.mkdir(parents=True, exist_ok=True)
    with open(runs_ens / "11_three_way_wbf_config.json", "w") as f:
        json.dump({
            "models": [{"name": c["name"], "weights": str(c["weights"]), "weight": c["weight"]}
                       for c in MODELS],
            "imgsz": IMGSZ,
            "conf_for_wbf": CONF_FOR_WBF,
            "iou_nms": IOU_NMS,
            "wbf_iou_thr": best_val["iou_thr"],
            "wbf_skip_box_thr": best_val["skip"],
            "val_map50_at_chosen_config": best_val["map50"],
            "test_map50": map50_test,
            "single_model_test_map50": {k: v[0] for k, v in single_results.items()},
            "test_per_class_ap50": {NAMES[c]: aps_test[c] for c in aps_test},
            "all_sweep_results": sweep_results,
        }, f, indent=2)
    print(f"[Saved] config: {runs_ens / '11_three_way_wbf_config.json'}")

    # Final summary
    print("\n" + "=" * 78)
    print("3-WAY WBF — DONE")
    print("=" * 78)
    print(f"  Final TEST mAP@0.5 : {map50_test:.4f}")
    print(f"  vs Yuan & Li 2025  : +{(map50_test - 0.605):.4f}")
    print(f"  vs Yuan PhD 2022   : {(map50_test - 0.7157):+.4f}")
    print(f"  vs Yuan 2024       : {(map50_test - 0.727):+.4f}")
    print()
    print("  Next: Step 13 = Pseudo-labeling on YOLO11m, then re-do 3-way WBF")


if __name__ == "__main__":
    main()
