"""
SCRIPT 09 — Weighted Box Fusion Ensemble (YOLO11m seed=42 + seed=123)
======================================================================

PURPOSE
-------
Combine the predictions of two independently trained YOLO11m models (scripts
07 and 08) with Weighted Box Fusion. Independent random seeds produce models
that disagree on hard examples; WBF averages overlapping boxes and cancels
random per-model errors. This is the standard SOTA-stacking trick used by
Kaggle detection winners and by Ultralytics' own competition recipes.

PROTOCOL (thesis-grade, no test-set tuning)
-------------------------------------------
1. Run BOTH models on VAL and TEST with a permissive conf threshold so WBF
   has enough candidate boxes to vote on.
2. Sweep WBF (iou_thr, skip_box_thr) on VAL only.
3. Pick best config by VAL mAP@0.5:0.95 (the stricter, COCO-primary metric).
4. Lock that config and report TEST mAP@0.5 / mAP@0.5:0.95 / per-class AP@0.5.
5. Report deltas vs. each single seed and vs. prior published work.

WHY mAP@0.5:0.95 IS THE PRIMARY SELECTION METRIC
------------------------------------------------
mAP@0.5 saturates quickly on this dataset (loose IoU). mAP@0.5:0.95 reflects
localization quality and is what COCO and Ultralytics use as their headline
number. Selecting on it gives a more honest read of WBF's contribution.

EVALUATION
----------
Metrics computed with torchmetrics' MeanAveragePrecision (COCO-compatible,
matches the protocol used by Ultralytics and by Yuan 2024 / Yuan & Li 2025).

OUTPUTS
-------
  tables/09_ensemble_wbf_results.md           ← thesis table
  figures/ensemble/09_ensemble_comparison.png ← bar chart vs baselines
  figures/ensemble/09_ensemble_per_class.png  ← per-class AP@0.5
  runs/ensemble/09_ensemble_wbf_config.json   ← locked config (for script 10)
"""

import json
import time
from pathlib import Path

import numpy as np
import torch
import matplotlib.pyplot as plt
from PIL import Image
from ultralytics import YOLO
from ensemble_boxes import weighted_boxes_fusion
from ultralytics.utils.metrics import ap_per_class, box_iou


# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "dataset_split"
RUN_NAME = "09_ensemble_wbf_seed42_seed123"

WEIGHTS = [
    ROOT / "runs" / "train" / "07_yolo11m_seed42"  / "weights" / "best.pt",
    ROOT / "runs" / "train" / "08_yolo11m_seed123" / "weights" / "best.pt",
]
MODEL_NAMES = ["YOLO11m_seed42", "YOLO11m_seed123"]

NAMES = {0: "Dormant", 1: "Silver Tip", 2: "Green Tip",
         3: "Pink Cluster", 4: "Bloom", 5: "Petal Fall"}

# Inference settings — permissive on purpose so WBF has voters
IMGSZ      = 640
INFER_CONF = 0.001
INFER_IOU  = 0.7
MAX_DET    = 300
PRED_BATCH = 1   # 6 GB VRAM: streaming one image at a time avoids OOM with conf=0.001

# WBF sweep grid
IOU_THRS    = [0.50, 0.55, 0.60, 0.65]
SKIP_THRS   = [0.001, 0.01]
WEIGHTS_WBF = [1.0, 1.0]   # equal weights — both models, same architecture

# Ultralytics-native COCO IoU grid (10 thresholds 0.5:0.05:0.95) — identical to model.val()
IOU_GRID = torch.linspace(0.5, 0.95, 10)

DEVICE = 0 if torch.cuda.is_available() else "cpu"

# Reference numbers from earlier scripts and prior papers
REF = {
    "YOLOv8m baseline (script 06)": 0.6611,
    "YOLO11m seed=42 (script 07)" : 0.6855,
    "YOLO11m seed=123 (script 08)": 0.6876,
    "Yuan & Li 2025 (paper)"      : 0.605,
    "Yuan PhD 2022"               : 0.7157,
    "Yuan 2024 (paper)"           : 0.727,
}


# ------------------------------------------------------------------
# Ground truth loader
# ------------------------------------------------------------------
def load_gt_for_split(split):
    """Read YOLO labels for `split`. Return {stem: {img_path, W, H, boxes(xyxy px), labels}}."""
    img_dir = DATA_DIR / "images" / split
    lbl_dir = DATA_DIR / "labels" / split
    gt = {}
    for img_path in sorted(img_dir.glob("*.jpg")):
        stem = img_path.stem
        with Image.open(img_path) as im:
            W, H = im.size
        boxes, labels = [], []
        lbl = lbl_dir / f"{stem}.txt"
        if lbl.exists():
            with open(lbl) as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) < 5:
                        continue
                    c = int(parts[0])
                    cx, cy, w, h = map(float, parts[1:5])
                    x1 = (cx - w / 2) * W
                    y1 = (cy - h / 2) * H
                    x2 = (cx + w / 2) * W
                    y2 = (cy + h / 2) * H
                    boxes.append([x1, y1, x2, y2])
                    labels.append(c)
        gt[stem] = {
            "img_path": str(img_path),
            "W": W, "H": H,
            "boxes":  np.array(boxes,  dtype=np.float32) if boxes  else np.zeros((0, 4), dtype=np.float32),
            "labels": np.array(labels, dtype=np.int64)   if labels else np.zeros((0,),    dtype=np.int64),
        }
    return gt


# ------------------------------------------------------------------
# Inference (one model at a time to respect 6 GB VRAM)
# ------------------------------------------------------------------
def predict_with_model(weight_path, gt_dict, label):
    """
    Per-image prediction loop. We deliberately call model.predict() once per
    image in a Python for-loop, instead of passing a list of paths with
    stream=True. With our permissive conf=0.001 setting, the stream-mode
    loader builds an oversized pre-NMS tensor and OOMs on 6 GB; the per-image
    loop tops out around 1.3 GiB and runs at ~25 FPS on this RTX 3060.
    """
    print(f"\n[Predict] {label}")
    print(f"          weights : {weight_path.name}")
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
    model = YOLO(str(weight_path))

    preds = {}
    n = len(gt_dict)
    t0 = time.time()
    for i, (stem, g) in enumerate(gt_dict.items()):
        r = model.predict(
            source=g["img_path"],
            imgsz=IMGSZ, conf=INFER_CONF, iou=INFER_IOU,
            max_det=MAX_DET,
            device=DEVICE,
            verbose=False,
        )[0]
        if r.boxes is None or len(r.boxes) == 0:
            preds[stem] = {
                "boxes":  np.zeros((0, 4), dtype=np.float32),
                "scores": np.zeros((0,),    dtype=np.float32),
                "labels": np.zeros((0,),    dtype=np.int64),
            }
        else:
            preds[stem] = {
                "boxes":  r.boxes.xyxy.cpu().numpy().astype(np.float32),
                "scores": r.boxes.conf.cpu().numpy().astype(np.float32),
                "labels": r.boxes.cls.cpu().numpy().astype(np.int64),
            }
        if (i + 1) % 100 == 0 or (i + 1) == n:
            elapsed = time.time() - t0
            fps = (i + 1) / elapsed if elapsed > 0 else 0
            peak_gib = (torch.cuda.max_memory_allocated() / 1024 ** 3
                        if torch.cuda.is_available() else 0)
            print(f"          {i + 1:>4}/{n}  "
                  f"({fps:5.1f} FPS, peak VRAM {peak_gib:.2f} GiB)")
    print(f"          done in {time.time() - t0:.1f}s, {len(preds)} images")
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return preds


# ------------------------------------------------------------------
# WBF fusion (per image, normalized to [0,1])
# ------------------------------------------------------------------
def run_wbf(per_model_preds, gt_dict, iou_thr, skip_box_thr, weights):
    fused = {}
    for stem, g in gt_dict.items():
        W, H = g["W"], g["H"]
        boxes_list, scores_list, labels_list = [], [], []
        for mp in per_model_preds:
            p = mp[stem]
            if len(p["boxes"]) == 0:
                boxes_list.append([])
                scores_list.append([])
                labels_list.append([])
                continue
            bn = p["boxes"].copy()
            bn[:, [0, 2]] = np.clip(bn[:, [0, 2]] / W, 0.0, 1.0)
            bn[:, [1, 3]] = np.clip(bn[:, [1, 3]] / H, 0.0, 1.0)
            boxes_list.append(bn.tolist())
            scores_list.append(p["scores"].tolist())
            labels_list.append(p["labels"].tolist())
        bf, sf, lf = weighted_boxes_fusion(
            boxes_list, scores_list, labels_list,
            weights=weights, iou_thr=iou_thr, skip_box_thr=skip_box_thr,
        )
        if len(bf) > 0:
            bf = np.asarray(bf, dtype=np.float32)
            bf[:, [0, 2]] *= W
            bf[:, [1, 3]] *= H
        else:
            bf = np.zeros((0, 4), dtype=np.float32)
        fused[stem] = {
            "boxes":  bf,
            "scores": np.asarray(sf, dtype=np.float32) if len(sf) else np.zeros((0,), dtype=np.float32),
            "labels": np.asarray(lf, dtype=np.int64)   if len(lf) else np.zeros((0,), dtype=np.int64),
        }
    return fused


# ------------------------------------------------------------------
# Metrics — Ultralytics-native (matches model.val() output exactly,
# directly comparable to Yuan 2024 and Yuan & Li 2025)
# ------------------------------------------------------------------
def _match_predictions_ult(pred_classes, true_classes, iou_matrix):
    """
    Replicates ultralytics.utils.metrics.DetMetrics.match_predictions().
    Returns a (n_pred, 10) boolean TP matrix — True at column j iff the
    prediction matches a same-class GT box at IoU >= IOU_GRID[j].
    Matching is greedy by IoU, dedup'd so each GT and each pred match at most once.
    """
    n_pred = pred_classes.shape[0]
    correct = np.zeros((n_pred, len(IOU_GRID)), dtype=bool)
    if n_pred == 0 or true_classes.shape[0] == 0:
        return correct
    correct_class = (true_classes[:, None] == pred_classes[None, :]).cpu().numpy()  # (n_gt, n_pred)
    iou = iou_matrix.cpu().numpy() * correct_class  # zero out wrong-class IoU
    for i, threshold in enumerate(IOU_GRID.tolist()):
        matches = np.argwhere(iou >= threshold)  # rows of (gt_idx, pred_idx)
        if matches.shape[0] == 0:
            continue
        if matches.shape[0] > 1:
            # sort by IoU descending, then dedup so each pred and each GT used once
            matches = matches[np.argsort(-iou[matches[:, 0], matches[:, 1]])]
            matches = matches[np.unique(matches[:, 1], return_index=True)[1]]  # one match per pred
            matches = matches[np.unique(matches[:, 0], return_index=True)[1]]  # one match per GT
        correct[matches[:, 1].astype(int), i] = True
    return correct


def compute_map(pred_dict, gt_dict, with_per_class=False):
    """
    Per-class and mean Average Precision on the COCO IoU grid (0.5:0.05:0.95),
    matching Ultralytics' val() implementation. Returns a dict with keys:
      map_50, map_75, map (= mAP@0.5:0.95), per_class_ap50 (if requested).
    """
    tp_list, conf_list, pred_cls_list, target_cls_list = [], [], [], []
    for stem, g in gt_dict.items():
        p = pred_dict[stem]
        gt_boxes  = torch.as_tensor(g["boxes"],  dtype=torch.float32)
        gt_labels = torch.as_tensor(g["labels"], dtype=torch.int64)
        pr_boxes  = torch.as_tensor(p["boxes"],  dtype=torch.float32)
        pr_scores = torch.as_tensor(p["scores"], dtype=torch.float32)
        pr_labels = torch.as_tensor(p["labels"], dtype=torch.int64)

        target_cls_list.append(gt_labels.numpy())
        if pr_boxes.shape[0] == 0:
            tp_list.append(np.zeros((0, len(IOU_GRID)), dtype=bool))
            conf_list.append(np.zeros((0,), dtype=np.float32))
            pred_cls_list.append(np.zeros((0,), dtype=np.int64))
            continue
        if gt_boxes.shape[0] == 0:
            tp_list.append(np.zeros((pr_boxes.shape[0], len(IOU_GRID)), dtype=bool))
            conf_list.append(pr_scores.numpy())
            pred_cls_list.append(pr_labels.numpy())
            continue

        iou_mat = box_iou(gt_boxes, pr_boxes)                       # (n_gt, n_pred)
        tp = _match_predictions_ult(pr_labels, gt_labels, iou_mat)  # (n_pred, 10)
        tp_list.append(tp)
        conf_list.append(pr_scores.numpy())
        pred_cls_list.append(pr_labels.numpy())

    tp         = np.concatenate(tp_list,         axis=0) if tp_list         else np.zeros((0, len(IOU_GRID)), dtype=bool)
    conf       = np.concatenate(conf_list,       axis=0) if conf_list       else np.zeros((0,), dtype=np.float32)
    pred_cls   = np.concatenate(pred_cls_list,   axis=0) if pred_cls_list   else np.zeros((0,), dtype=np.int64)
    target_cls = np.concatenate(target_cls_list, axis=0) if target_cls_list else np.zeros((0,), dtype=np.int64)

    # Ultralytics ap_per_class: returns (tp, fp, p, r, f1, ap, unique_classes, p_curve, r_curve, f1_curve, x_curve)
    # ap shape: (n_unique_classes, 10)  — AP per class per IoU threshold
    res = ap_per_class(
        tp, conf, pred_cls, target_cls,
        plot=False, save_dir=Path("."), names=NAMES,
    )
    ap = res[5]
    unique_classes = res[6].astype(int) if hasattr(res[6], "astype") else np.array(res[6], dtype=int)

    if ap.size == 0:
        return {"map": 0.0, "map_50": 0.0, "map_75": 0.0,
                **({"per_class_ap50": {cid: 0.0 for cid in NAMES}} if with_per_class else {})}

    map_50 = float(ap[:, 0].mean())
    map_75 = float(ap[:, 5].mean())  # IoU=0.75 is index 5 (0.5 + 0.05*5)
    map_   = float(ap.mean())        # mAP@0.5:0.95

    out = {"map": map_, "map_50": map_50, "map_75": map_75}

    if with_per_class:
        pc = {int(cid): 0.0 for cid in NAMES}
        for cls_id, ap_val in zip(unique_classes.tolist(), ap[:, 0].tolist()):
            pc[int(cls_id)] = float(ap_val)
        out["per_class_ap50"] = pc

    return out


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
def main():
    print("=" * 78)
    print("WBF ENSEMBLE — YOLO11m seed=42  +  YOLO11m seed=123")
    print("=" * 78)
    if torch.cuda.is_available():
        print(f"GPU       : {torch.cuda.get_device_name(0)}")
        print(f"VRAM      : {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    else:
        print("WARNING: running on CPU (slow)")
    for w in WEIGHTS:
        if not w.exists():
            raise FileNotFoundError(f"missing weights: {w}")
    print(f"Models    : {', '.join(MODEL_NAMES)}")
    print(f"imgsz     : {IMGSZ}")
    print(f"infer_conf: {INFER_CONF}  (permissive — WBF needs voters)")
    print(f"WBF grid  : iou_thr in {IOU_THRS}, skip_box_thr in {SKIP_THRS}")
    print("=" * 78)

    # --- 1. ground truth ---
    print("\n[1/5] Loading ground truth ...")
    gt_val  = load_gt_for_split("val")
    gt_test = load_gt_for_split("test")
    print(f"  val : {len(gt_val)} images, "
          f"{sum(len(g['boxes']) for g in gt_val.values())} boxes")
    print(f"  test: {len(gt_test)} images, "
          f"{sum(len(g['boxes']) for g in gt_test.values())} boxes")

    # --- 2. per-model inference (one at a time to respect 6 GB VRAM) ---
    print("\n[2/5] Per-model inference (VAL + TEST) ...")
    val_preds, test_preds = [], []
    for w, name in zip(WEIGHTS, MODEL_NAMES):
        val_preds.append(predict_with_model(w,  gt_val,  f"VAL  / {name}"))
        test_preds.append(predict_with_model(w, gt_test, f"TEST / {name}"))

    # --- 3. sanity: per-model standalone metrics on TEST ---
    print("\n[3/5] Per-model standalone metrics on TEST (sanity check) ...")
    standalone = {}
    for mp, name in zip(test_preds, MODEL_NAMES):
        m = compute_map(mp, gt_test)
        standalone[name] = m
        print(f"  {name:<22} mAP@0.5={m['map_50']:.4f}  mAP@0.5:0.95={m['map']:.4f}")

    # --- 4. WBF parameter sweep on VAL ---
    print("\n[4/5] WBF sweep on VAL (selecting on mAP@0.5:0.95) ...")
    sweep_rows = []
    best_idx = -1
    for iou_thr in IOU_THRS:
        for skip in SKIP_THRS:
            fused = run_wbf(val_preds, gt_val, iou_thr, skip, WEIGHTS_WBF)
            m = compute_map(fused, gt_val)
            sweep_rows.append({
                "iou_thr": iou_thr, "skip_box_thr": skip,
                "val_map_50": m["map_50"], "val_map": m["map"],
            })
            print(f"  iou_thr={iou_thr:.2f}  skip={skip:<6}  "
                  f"VAL mAP@0.5={m['map_50']:.4f}  mAP@0.5:0.95={m['map']:.4f}")
            if best_idx < 0 or m["map"] > sweep_rows[best_idx]["val_map"]:
                best_idx = len(sweep_rows) - 1
    best = sweep_rows[best_idx]
    print(f"\n  BEST on VAL: iou_thr={best['iou_thr']}  skip={best['skip_box_thr']}  "
          f"VAL mAP@0.5={best['val_map_50']:.4f}  mAP@0.5:0.95={best['val_map']:.4f}")

    # --- 5. final TEST eval with best params ---
    print("\n[5/5] Final TEST eval with best WBF params ...")
    fused_test = run_wbf(test_preds, gt_test,
                         best["iou_thr"], best["skip_box_thr"], WEIGHTS_WBF)
    test_metrics = compute_map(fused_test, gt_test, with_per_class=True)

    print(f"\n  TEST mAP@0.5      : {test_metrics['map_50']:.4f}")
    print(f"  TEST mAP@0.5:0.95 : {test_metrics['map']:.4f}")
    print(f"  TEST mAP@0.75     : {test_metrics['map_75']:.4f}")
    print("\n  Per-class AP@0.5 on TEST:")
    for cid, name in NAMES.items():
        ap = test_metrics["per_class_ap50"].get(cid, 0.0)
        print(f"    {name:<14}: {ap:.4f}")

    # --- thesis-ready Markdown table ---
    tables_dir = ROOT / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    md = tables_dir / "09_ensemble_wbf_results.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write("# Table 5: Two-Seed WBF Ensemble\n\n")
        f.write(
            "Two YOLO11m models were trained with identical hyperparameters but "
            "different random seeds (42, 123) and combined via Weighted Box Fusion "
            "(WBF). WBF parameters were tuned on the VAL split (selection criterion: "
            "mAP@0.5:0.95) and locked before final TEST evaluation.\n\n"
        )

        f.write("## VAL Sweep (selection on mAP@0.5:0.95)\n\n")
        f.write("| iou_thr | skip_box_thr | VAL mAP@0.5 | VAL mAP@0.5:0.95 | |\n")
        f.write("|:---:|:---:|:---:|:---:|:---|\n")
        for i, r in enumerate(sweep_rows):
            mark = "**SELECTED**" if i == best_idx else ""
            f.write(f"| {r['iou_thr']:.2f} | {r['skip_box_thr']} | "
                    f"{r['val_map_50']:.4f} | {r['val_map']:.4f} | {mark} |\n")
        f.write(f"\n*Selected configuration: iou_thr={best['iou_thr']}, "
                f"skip_box_thr={best['skip_box_thr']}, equal weights [1, 1].*\n\n")

        f.write("## TEST Comparison vs. Single Models and Prior Work\n\n")
        f.write("| Model | TEST mAP@0.5 | TEST mAP@0.5:0.95 |\n")
        f.write("|:---|---:|---:|\n")
        f.write(f"| YOLOv8m baseline (script 06)        | {REF['YOLOv8m baseline (script 06)']:.4f} | — |\n")
        f.write(f"| YOLO11m seed=42 (script 07)         | {standalone['YOLO11m_seed42']['map_50']:.4f} | "
                f"{standalone['YOLO11m_seed42']['map']:.4f} |\n")
        f.write(f"| YOLO11m seed=123 (script 08)        | {standalone['YOLO11m_seed123']['map_50']:.4f} | "
                f"{standalone['YOLO11m_seed123']['map']:.4f} |\n")
        f.write(f"| **WBF ensemble (seed42 + seed123)** | **{test_metrics['map_50']:.4f}** | "
                f"**{test_metrics['map']:.4f}** |\n")
        f.write(f"| Yuan & Li 2025 (paper)              | {REF['Yuan & Li 2025 (paper)']:.4f} | — |\n")
        f.write(f"| Yuan PhD 2022                       | {REF['Yuan PhD 2022']:.4f} | — |\n")
        f.write(f"| Yuan 2024 (paper)                   | {REF['Yuan 2024 (paper)']:.4f} | — |\n\n")

        f.write("## Per-Class AP@0.5 on TEST (Ensemble)\n\n")
        f.write("| Class | AP@0.5 |\n|:---|---:|\n")
        for cid, name in NAMES.items():
            ap = test_metrics["per_class_ap50"].get(cid, 0.0)
            f.write(f"| {name} | {ap:.4f} |\n")
    print(f"\n[Saved] {md}")

    # --- comparison bar chart ---
    fig_dir = ROOT / "figures" / "ensemble"
    fig_dir.mkdir(parents=True, exist_ok=True)

    bar_labels = ["YOLOv8m", "YOLO11m\nseed=42", "YOLO11m\nseed=123",
                  "WBF\nensemble", "Yuan&Li\n2025", "Yuan\n2024"]
    bar_vals = [
        REF["YOLOv8m baseline (script 06)"],
        standalone["YOLO11m_seed42"]["map_50"],
        standalone["YOLO11m_seed123"]["map_50"],
        test_metrics["map_50"],
        REF["Yuan & Li 2025 (paper)"],
        REF["Yuan 2024 (paper)"],
    ]
    bar_colors = ["#888888", "#1f77b4", "#1f77b4", "#d62728", "#bbbbbb", "#bbbbbb"]
    plt.figure(figsize=(9, 5))
    bars = plt.bar(bar_labels, bar_vals, color=bar_colors)
    for b, v in zip(bars, bar_vals):
        plt.text(b.get_x() + b.get_width() / 2, v + 0.005,
                 f"{v:.4f}", ha="center", va="bottom", fontsize=9)
    plt.ylim(min(bar_vals) - 0.05, max(bar_vals) + 0.05)
    plt.ylabel("TEST mAP@0.5")
    plt.title("WBF Ensemble vs. Baselines and Prior Work")
    plt.grid(axis="y", linestyle=":", alpha=0.4)
    plt.tight_layout()
    fig1 = fig_dir / "09_ensemble_comparison.png"
    plt.savefig(fig1, dpi=150)
    plt.close()
    print(f"[Saved] {fig1}")

    # --- per-class bar chart (ensemble vs better single seed) ---
    classes_label = list(NAMES.values())
    ap_ens = [test_metrics["per_class_ap50"].get(i, 0.0) for i in NAMES]
    plt.figure(figsize=(9, 5))
    bars = plt.bar(classes_label, ap_ens, color="#d62728")
    for i, v in enumerate(ap_ens):
        plt.text(i, v + 0.01, f"{v:.3f}", ha="center", va="bottom", fontsize=9)
    plt.ylim(0, 1.0)
    plt.ylabel("AP@0.5")
    plt.title("WBF Ensemble — Per-Class AP@0.5 on TEST")
    plt.grid(axis="y", linestyle=":", alpha=0.4)
    plt.xticks(rotation=20)
    plt.tight_layout()
    fig2 = fig_dir / "09_ensemble_per_class.png"
    plt.savefig(fig2, dpi=150)
    plt.close()
    print(f"[Saved] {fig2}")

    # --- locked config JSON (used by script 10 to reproduce / extend) ---
    cfg_dir = ROOT / "runs" / "ensemble"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = cfg_dir / f"{RUN_NAME}_config.json"
    with open(cfg_path, "w") as f:
        json.dump({
            "weights":     [str(w) for w in WEIGHTS],
            "model_names": MODEL_NAMES,
            "imgsz":       IMGSZ,
            "infer_conf":  INFER_CONF,
            "infer_iou":   INFER_IOU,
            "max_det":     MAX_DET,
            "iou_grid":    [round(x, 2) for x in IOU_GRID.tolist()],
            "best_wbf": {
                "iou_thr":      best["iou_thr"],
                "skip_box_thr": best["skip_box_thr"],
                "weights_wbf":  WEIGHTS_WBF,
            },
            "val_metrics_at_best": {
                "map_50": best["val_map_50"],
                "map":    best["val_map"],
            },
            "test_metrics": {
                "map_50":         test_metrics["map_50"],
                "map":            test_metrics["map"],
                "map_75":         test_metrics["map_75"],
                "per_class_ap50": test_metrics["per_class_ap50"],
            },
            "standalone_test": {
                k: {"map_50": v["map_50"], "map": v["map"]}
                for k, v in standalone.items()
            },
        }, f, indent=2)
    print(f"[Saved] {cfg_path}")

    # --- final summary ---
    best_seed_map50 = max(standalone[k]["map_50"] for k in standalone)
    delta_best = test_metrics["map_50"] - best_seed_map50
    delta_yuan24 = test_metrics["map_50"] - REF["Yuan 2024 (paper)"]
    delta_yuanli = test_metrics["map_50"] - REF["Yuan & Li 2025 (paper)"]
    print("\n" + "=" * 78)
    print("WBF ENSEMBLE — COMPLETE")
    print("=" * 78)
    print(f"  Final TEST mAP@0.5        : {test_metrics['map_50']:.4f}")
    print(f"  Final TEST mAP@0.5:0.95   : {test_metrics['map']:.4f}")
    print(f"  Gain vs best single seed  : {delta_best:+.4f}  "
          f"({delta_best / best_seed_map50 * 100:+.2f}%)")
    print(f"  vs Yuan 2024     (0.727)  : {delta_yuan24:+.4f}")
    print(f"  vs Yuan & Li 2025 (0.605) : {delta_yuanli:+.4f}")
    print()
    print("  Next step (Inshallah): RT-DETR-l (script 10) — third architecture")
    print("  for thesis comparison; later combined with this ensemble in script 11.")


if __name__ == "__main__":
    main()
