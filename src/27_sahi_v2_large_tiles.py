"""
SCRIPT 27 — SAHI v2 with Large Tiles
=====================================
Second attempt at SAHI after the v1 failure (640 tiles split Bloom and
Pink Cluster across tile boundaries, dropping mAP@0.5 by -10.77 pp).

DIAGNOSIS OF V1 FAILURE
-----------------------
At 640x640 slices on 1920x1080 images, large flower clusters
(Bloom ~300-500 px, Pink Cluster ~250-400 px) get cut by tile
boundaries. The NMS step then merges fragments incorrectly,
producing duplicate detections and crippling Pink Cluster
(-17.22 pp) and Bloom (-16.09 pp).

V2 STRATEGY
-----------
Use 1280x1280 tiles with 25% overlap. At 1280x1280:
  - 1920/1280 = 1.5 horizontal tiles
  - 1080/1280 = 0.84 vertical tiles
  - With 25% overlap → 2x2 = 4 tiles per image (effective)
  - Bloom-class objects fit entirely within a single tile
  - Dormant buds still benefit from 1280-px detection scale
    vs 768-px native model resolution (~1.67x zoom)

EXPECTED OUTCOME
----------------
If v2 helps:  0.73-0.75 (Dormant boost without large-class collapse)
If v2 hurts:  lock in 0.7229 from multi-scale TTA as the final number

OUTPUT
------
  tables/27_sahi_v2_large_tiles.csv
"""
import csv
from pathlib import Path
from collections import defaultdict

import numpy as np
import cv2

try:
    from sahi import AutoDetectionModel
    from sahi.predict import get_sliced_prediction
except ImportError:
    raise SystemExit("SAHI not installed. Run: pip install sahi==0.11.18")
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset_split"
RES  = ROOT / "tables"

HERO_WEIGHTS = ROOT / "runs" / "train" / "22_yolo11s_p2_768_stack_seed1" / "weights" / "best.pt"

# --- the key changes vs script 26 ---
SLICE_HEIGHT = 1280   # was 640
SLICE_WIDTH  = 1280   # was 640
OVERLAP      = 0.25   # was 0.20
POST_MATCH_THRESH = 0.4    # was 0.5 — slightly stricter to deduplicate aggressively
# ------------------------------------

CLASSES = ["Dormant", "Silver Tip", "Green Tip",
           "Pink Cluster", "Bloom", "Petal Fall"]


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


def main():
    print("=" * 78)
    print("SAHI v2 — 1280-pixel tiles with 25% overlap")
    print("=" * 78)
    print(f"  Slice: {SLICE_HEIGHT}x{SLICE_WIDTH}, overlap: {OVERLAP*100:.0f}%")
    print(f"  Model: YOLO11s-P2-768-stack (seed=1, best single)")

    model = AutoDetectionModel.from_pretrained(
        model_type="ultralytics",
        model_path=str(HERO_WEIGHTS),
        confidence_threshold=0.001,
        device="cuda:0",
    )

    test_imgs = sorted((DATA / "images" / "test").glob("*.jpg"))
    test_lbls = [DATA / "labels" / "test" / (p.stem + ".txt") for p in test_imgs]
    test_gts = [read_yolo_label(p) for p in test_lbls]

    preds = []
    for i, p in enumerate(test_imgs):
        im = cv2.imread(str(p))
        if im is None:
            preds.append(([], [], []))
            continue
        h, w = im.shape[:2]
        result = get_sliced_prediction(
            image=str(p),
            detection_model=model,
            slice_height=SLICE_HEIGHT,
            slice_width=SLICE_WIDTH,
            overlap_height_ratio=OVERLAP,
            overlap_width_ratio=OVERLAP,
            perform_standard_pred=True,
            postprocess_type="NMS",
            postprocess_match_metric="IOU",
            postprocess_match_threshold=POST_MATCH_THRESH,
            verbose=0,
        )
        boxes, scores, labels = [], [], []
        for obj in result.object_prediction_list:
            x1 = obj.bbox.minx / w; y1 = obj.bbox.miny / h
            x2 = obj.bbox.maxx / w; y2 = obj.bbox.maxy / h
            boxes.append([x1, y1, x2, y2])
            scores.append(float(obj.score.value))
            labels.append(int(obj.category.id))
        preds.append((boxes, scores, labels))
        if (i + 1) % 50 == 0:
            print(f"    SAHI v2: {i+1}/{len(test_imgs)}")

    aps = per_class_ap50(preds, test_gts)
    mean = sum(aps.values()) / 6

    print("\n" + "=" * 78)
    print(f"  SAHI v2 (1280 tiles)  TEST mAP@0.5 = {mean:.4f}")
    print("=" * 78)
    for c in range(6):
        print(f"    {CLASSES[c]:<14}: {aps[c]:.4f}")
    print(f"\n  vs SAHI v1 (640 tiles, 0.6047)         : {(mean-0.6047)*100:+.2f} pp")
    print(f"  vs Multi-scale TTA (0.7229)            : {(mean-0.7229)*100:+.2f} pp")
    print(f"  vs Single hero seed=1 (0.7124)         : {(mean-0.7124)*100:+.2f} pp")

    rows = [["Metric", "Value"], ["mAP50", f"{mean:.4f}"]]
    for c in range(6):
        rows.append([f"AP50_{CLASSES[c]}", f"{aps[c]:.4f}"])
    rows.append(["slice_height", str(SLICE_HEIGHT)])
    rows.append(["slice_width", str(SLICE_WIDTH)])
    rows.append(["overlap", str(OVERLAP)])
    rows.append(["postprocess_match_threshold", str(POST_MATCH_THRESH)])
    rows.append(["base_model", "YOLO11s-P2-768-stack seed=1"])
    out = RES / "27_sahi_v2_large_tiles.csv"
    with open(out, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"\n  Saved: {out}")


if __name__ == "__main__":
    main()
