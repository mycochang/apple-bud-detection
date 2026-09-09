"""
SCRIPT 25 — Multi-Scale Test-Time Augmentation on Ensemble B
=============================================================
Applies multi-scale TTA on top of the paradigm-diverse WBF ensemble.

PIPELINE
--------
For each test image:
  1. Run each ensemble member at multiple input scales:
       YOLO11s            @ 576, 640, 704
       YOLO11s-P2 (seed=1)@ 640, 768, 896
       RT-DETR-l          @ 576, 640, 704
  2. Each member contributes 3 scale-augmented prediction streams.
  3. All 9 streams are fused with WBF on val (for hyperparameter tuning)
     and on test (for the final number).
  4. WBF weights ∝ (model val mAP × scale weight) where the scale
     weight rewards the training-resolution scale most.

EXPECTED GAIN
-------------
+0.5 to +1.5 pp over the single-scale Ensemble B result (0.7160).
Realistic target: 0.72 - 0.74 on TEST.

OUTPUT
------
  tables/25_multiscale_tta.csv  — final metrics
  Console — comparison vs Ensemble B baseline
"""
import csv
from pathlib import Path
from collections import defaultdict

import numpy as np
import torch
import cv2
from ultralytics import YOLO, RTDETR
from ensemble_boxes import weighted_boxes_fusion
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset_split"
RES  = ROOT / "tables"

MEMBERS = {
    "YOLO11s": {
        "loader": YOLO,
        "weights": ROOT / "runs" / "train" / "19_yolo11s_baseline" / "weights" / "best.pt",
        "scales":  [576, 640, 704],
        "scale_w": [0.85, 1.00, 0.85],
        "val_map50": 0.7218,
    },
    "YOLO11s-P2-768": {
        "loader": YOLO,
        "weights": ROOT / "runs" / "train" / "22_yolo11s_p2_768_stack_seed1" / "weights" / "best.pt",
        "scales":  [640, 768, 896],
        "scale_w": [0.85, 1.00, 0.85],
        "val_map50": 0.7504,
    },
    "RT-DETR-l": {
        "loader": RTDETR,
        "weights": ROOT / "runs" / "train" / "10_rtdetr_l" / "weights" / "best.pt",
        "scales":  [576, 640, 704],
        "scale_w": [0.85, 1.00, 0.85],
        "val_map50": 0.69,
    },
}

CLASSES = ["Dormant", "Silver Tip", "Green Tip",
           "Pink Cluster", "Bloom", "Petal Fall"]

CONF_FOR_WBF  = 0.001
IOU_NMS       = 0.7
WBF_IOU_GRID  = [0.55, 0.60, 0.65]
WBF_SKIP_GRID = [0.001, 0.01, 0.05]


def read_yolo_label(p):
    if not p.exists():
        return []
    out = []
    for ln in open(p, encoding="utf-8"):
        ps = ln.strip().split()
        if len(ps) == 5:
            try:
                c, cx, cy, w, h = int(ps[0]), *map(float, ps[1:])
                out.append((c, cx, cy, w, h))
            except ValueError:
                pass
    return out


def to_wbf(r, w, h):
    if r.boxes is None or len(r.boxes) == 0:
        return [], [], []
    xy = r.boxes.xyxy.cpu().numpy().copy()
    xy[:, 0::2] /= w
    xy[:, 1::2] /= h
    xy = np.clip(xy, 0, 1)
    return (xy.tolist(),
            r.boxes.conf.cpu().numpy().tolist(),
            r.boxes.cls.cpu().numpy().astype(int).tolist())


def iou_xyxy(a, b):
    x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
    x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
    iw = max(0, x2 - x1); ih = max(0, y2 - y1)
    inter = iw * ih
    ua = max(0, (a[2]-a[0]))*(a[3]-a[1])
    ub = max(0, (b[2]-b[0]))*(b[3]-b[1])
    return inter / (ua + ub - inter + 1e-12)


def per_class_ap50(preds, gts, nc=6):
    out = {}
    pc_pred = defaultdict(list)
    img_gt  = defaultdict(lambda: defaultdict(list))
    for i, (b, s, l) in enumerate(preds):
        for box, sc, lbl in zip(b, s, l):
            pc_pred[int(lbl)].append((i, float(sc), [float(x) for x in box]))
    for i, gs in enumerate(gts):
        for c, cx, cy, w, h in gs:
            img_gt[i][int(c)].append([cx-w/2, cy-h/2, cx+w/2, cy+h/2])
    for c in range(nc):
        ps = sorted(pc_pred.get(c, []), key=lambda t: -t[1])
        n_gt = sum(len(img_gt[i].get(c, [])) for i in img_gt)
        if n_gt == 0:
            out[c] = 0.0; continue
        matched = defaultdict(set); tp, fp = [], []
        for img, sc, box in ps:
            best, bj = 0.0, -1
            for j, gt in enumerate(img_gt[img].get(c, [])):
                if j in matched[img]: continue
                v = iou_xyxy(box, gt)
                if v > best: best, bj = v, j
            if best >= 0.5 and bj >= 0:
                matched[img].add(bj); tp.append(1); fp.append(0)
            else:
                tp.append(0); fp.append(1)
        tp_c = np.cumsum(tp); fp_c = np.cumsum(fp)
        rec = tp_c / n_gt
        pre = tp_c / np.maximum(tp_c + fp_c, 1)
        ap = sum(pre[rec >= t].max() if (rec >= t).any() else 0
                 for t in np.arange(0, 1.01, 0.1)) / 11.0
        out[c] = float(ap)
    return out


def collect(split):
    imgs = sorted((DATA / "images" / split).glob("*.jpg"))
    lbls = [DATA / "labels" / split / (p.stem + ".txt") for p in imgs]
    return imgs, lbls


def predict_member_all_scales(member_key, imgs, shapes):
    cfg = MEMBERS[member_key]
    streams = []   # list[ list[(boxes, scores, labels) per image] ]
    for scale in cfg["scales"]:
        torch.cuda.empty_cache()
        print(f"    {member_key} @ imgsz={scale}")
        m = cfg["loader"](str(cfg["weights"]))
        preds = []
        for i, (p, (w, h)) in enumerate(zip(imgs, shapes)):
            r = m.predict(source=str(p), imgsz=scale,
                          conf=CONF_FOR_WBF, iou=IOU_NMS,
                          device=0, verbose=False, save=False, half=True)[0]
            preds.append(to_wbf(r, w, h))
            if (i + 1) % 100 == 0:
                print(f"      {member_key}@{scale}: {i+1}/{len(imgs)}")
        streams.append(preds)
        del m
        torch.cuda.empty_cache()
    return streams


def collect_all_streams(split_name, imgs):
    shapes = []
    for p in imgs:
        im = cv2.imread(str(p))
        shapes.append((1, 1) if im is None else (im.shape[1], im.shape[0]))

    all_streams = []      # 9 streams total
    all_weights = []      # weight per stream
    stream_names = []
    for k, cfg in MEMBERS.items():
        if not cfg["weights"].exists():
            print(f"    [skip] {k} weights missing")
            continue
        print(f"\n  >>> {split_name} — {k} (3 scales) <<<")
        streams = predict_member_all_scales(k, imgs, shapes)
        for s_imgsz, s_w, preds in zip(cfg["scales"], cfg["scale_w"], streams):
            all_streams.append(preds)
            all_weights.append(cfg["val_map50"] * s_w)
            stream_names.append(f"{k}@{s_imgsz}")
    return all_streams, all_weights, stream_names


def fuse(all_streams, weights, iou_thr, skip):
    n = len(all_streams[0])
    fused = []
    for i in range(n):
        bl = [s[i][0] for s in all_streams]
        sl = [s[i][1] for s in all_streams]
        ll = [s[i][2] for s in all_streams]
        if all(len(b) == 0 for b in bl):
            fused.append(([], [], []))
            continue
        fb, fs, fl = weighted_boxes_fusion(
            bl, sl, ll, weights=weights,
            iou_thr=iou_thr, skip_box_thr=skip
        )
        fused.append((fb.tolist(), fs.tolist(), [int(x) for x in fl]))
    return fused


def sweep_and_eval(val_streams, val_w, val_gts,
                    test_streams, test_gts):
    best = {"map50": -1, "iou": 0.6, "skip": 0.01}
    for iou_t in WBF_IOU_GRID:
        for sk in WBF_SKIP_GRID:
            fv = fuse(val_streams, val_w, iou_t, sk)
            aps = per_class_ap50(fv, val_gts)
            m = sum(aps.values()) / 6
            mk = ""
            if m > best["map50"]:
                best = {"map50": m, "iou": iou_t, "skip": sk}
                mk = "  <-- BEST"
            print(f"    iou={iou_t:.2f} skip={sk:.4f}  VAL mAP50={m:.4f}{mk}")

    print(f"\n  TEST eval with iou={best['iou']} skip={best['skip']}")
    ft = fuse(test_streams, val_w, best["iou"], best["skip"])
    aps = per_class_ap50(ft, test_gts)
    return {
        "map50": sum(aps.values()) / 6, "aps": aps,
        "iou": best["iou"], "skip": best["skip"],
        "val_best": best["map50"],
    }


def main():
    print("=" * 78)
    print("MULTI-SCALE TTA  on  Ensemble B (paradigm-diverse)")
    print("=" * 78)

    val_imgs, val_lbls = collect("val")
    test_imgs, test_lbls = collect("test")
    val_gts  = [read_yolo_label(p) for p in val_lbls]
    test_gts = [read_yolo_label(p) for p in test_lbls]

    print("\n=== VAL inference (9 streams) ===")
    val_streams, val_w, _ = collect_all_streams("val", val_imgs)
    print(f"  Total VAL streams: {len(val_streams)}")

    print("\n=== TEST inference (9 streams) ===")
    test_streams, _, names = collect_all_streams("test", test_imgs)
    print(f"  Total TEST streams: {len(test_streams)}")
    print(f"  Streams: {names}")

    print("\n=== WBF sweep on VAL ===")
    r = sweep_and_eval(val_streams, val_w, val_gts,
                       test_streams, test_gts)

    print("\n" + "=" * 78)
    print(f"  TEST mAP@0.5 (multi-scale TTA) = {r['map50']:.4f}")
    print("=" * 78)
    for c in range(6):
        print(f"    {CLASSES[c]:<14}: {r['aps'][c]:.4f}")
    print(f"\n  Δ vs Ensemble B (0.7160): {(r['map50']-0.7160)*100:+.2f} pp")
    print(f"  Δ vs single seed=1 (0.7124): {(r['map50']-0.7124)*100:+.2f} pp")

    rows = [["Metric", "Value"], ["mAP50", f"{r['map50']:.4f}"]]
    for c in range(6):
        rows.append([f"AP50_{CLASSES[c]}", f"{r['aps'][c]:.4f}"])
    rows.append(["wbf_iou_thr", f"{r['iou']}"])
    rows.append(["wbf_skip_box_thr", f"{r['skip']}"])
    rows.append(["val_best_map50", f"{r['val_best']:.4f}"])
    rows.append(["streams", "+".join(names)])
    out = RES / "25_multiscale_tta.csv"
    with open(out, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\n  Saved: {out}")


if __name__ == "__main__":
    main()
