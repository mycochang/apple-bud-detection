"""
SCRIPT 54 — Sliced vs Whole-Frame Blossom Detection Benchmark
============================================================

Runs a controlled comparative experiment on native 4K orchard imagery
(anchor_35s_4k.png) to evaluate:
  1. Naive whole-frame detection (imgsz=1280)
  2. Coarse SAHI slicing (1024x1024)
  3. Medium SAHI slicing (640x640)
  4. Fine SAHI slicing (512x512)
  5. Ultra-fine SAHI slicing (384x384)
  6. Fine SAHI (512x512) with spatial size filtering (20-280px)

Generates:
  - Markdown / CSV comparison table
  - Cropped 1:1 detail patches showing small-object recall differences
  - Consolidated comparison report
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, List, Any, Tuple

import cv2
import numpy as np
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent.parent
SCRATCH_DIR = Path("/mnt/data/scratch/apple-bud-detection") if Path("/mnt/data/scratch/apple-bud-detection").exists() else Path("/var/tmp/yolo-sandbox")
DEFAULT_MODEL = SCRATCH_DIR / "clean_blossom_model.pt" if (SCRATCH_DIR / "clean_blossom_model.pt").exists() else Path("/var/tmp/yolo-sandbox/clean_blossom_model.pt")
DEFAULT_ANCHOR = (SCRATCH_DIR / "yolo-out" / "anchor_35s_4k.png") if (SCRATCH_DIR / "yolo-out" / "anchor_35s_4k.png").exists() else Path("/var/tmp/yolo-out/anchor_35s_4k.png")
OUT_DIR = ROOT / "results" / "experiments" / "slicing_benchmark"


def run_whole_frame(model_path: Path, image_bgr: np.ndarray, imgsz: int = 1280, conf: float = 0.13) -> Dict[str, Any]:
    """Run baseline whole-frame YOLO-World prediction."""
    yolo_model = YOLO(str(model_path))
    t0 = time.time()
    res = yolo_model.predict(
        source=image_bgr,
        imgsz=imgsz,
        conf=conf,
        device="cuda:0",
        verbose=False,
    )[0]
    elapsed = time.time() - t0

    boxes = []
    if res.boxes is not None and len(res.boxes) > 0:
        xyxy = res.boxes.xyxy.cpu().numpy()
        confs = res.boxes.conf.cpu().numpy()
        for b, c in zip(xyxy, confs):
            w, h = b[2] - b[0], b[3] - b[1]
            boxes.append({"bbox": b.tolist(), "score": float(c), "w": float(w), "h": float(h)})

    return {
        "name": f"Whole-Frame Baseline (imgsz={imgsz})",
        "detections": len(boxes),
        "elapsed_sec": round(elapsed, 3),
        "boxes": boxes,
    }


def run_sahi_trial(
    model: AutoDetectionModel,
    image_bgr: np.ndarray,
    name: str,
    slice_size: int,
    overlap: float = 0.20,
    nms_iou: float = 0.30,
    min_size: int = 0,
    max_size: int = 9999,
) -> Dict[str, Any]:
    """Run SAHI slicing trial with given parameters."""
    t0 = time.time()
    res = get_sliced_prediction(
        image_bgr,
        model,
        slice_height=slice_size,
        slice_width=slice_size,
        overlap_height_ratio=overlap,
        overlap_width_ratio=overlap,
        postprocess_type="NMS",
        postprocess_match_metric="IOU",
        postprocess_match_threshold=nms_iou,
        verbose=0,
    )
    elapsed = time.time() - t0

    filtered = []
    for pred in res.object_prediction_list:
        b = pred.bbox.to_xyxy()
        w, h = b[2] - b[0], b[3] - b[1]
        if min_size <= w <= max_size and min_size <= h <= max_size:
            filtered.append({
                "bbox": [float(v) for v in b],
                "score": float(pred.score.value),
                "w": float(w),
                "h": float(h),
            })

    return {
        "name": name,
        "slice_size": slice_size,
        "detections": len(filtered),
        "elapsed_sec": round(elapsed, 3),
        "boxes": filtered,
    }


def draw_patch(image_bgr: np.ndarray, boxes: List[dict], crop_box: Tuple[int, int, int, int]) -> np.ndarray:
    """Extract a crop region and draw overlapping detections."""
    x1, y1, x2, y2 = crop_box
    patch = image_bgr[y1:y2, x1:x2].copy()

    for d in boxes:
        bx1, by1, bx2, by2 = [int(v) for v in d["bbox"]]
        # Check if box intersects patch
        ix1 = max(x1, bx1) - x1
        iy1 = max(y1, by1) - y1
        ix2 = min(x2, bx2) - x1
        iy2 = min(y2, by2) - y1
        if ix1 < ix2 and iy1 < iy2:
            cv2.rectangle(patch, (bx1 - x1, by1 - y1), (bx2 - x1, by2 - y1), (0, 185, 255), 2)
            score = d["score"]
            cv2.putText(patch, f"{score:.2f}", (bx1 - x1 + 2, by1 - y1 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)

    return patch


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img_path = DEFAULT_ANCHOR
    model_path = DEFAULT_MODEL

    if not img_path.exists():
        raise FileNotFoundError(f"Anchor image not found: {img_path}")
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")

    img = cv2.imread(str(img_path))
    h, w = img.shape[:2]
    print(f"Loaded 4K anchor image: {img_path.name} ({w}x{h} px)")

    # 1. Whole-frame baseline
    print("\n[1/6] Running Whole-Frame Baseline (1280px)...")
    wf_res = run_whole_frame(model_path, img, imgsz=1280, conf=0.13)

    # Load SAHI AutoDetectionModel
    print("Loading SAHI model on GPU...")
    sahi_model = AutoDetectionModel.from_pretrained(
        model_type="ultralytics",
        model_path=str(model_path),
        confidence_threshold=0.13,
        device="cuda:0",
    )

    trials = [
        wf_res,
        run_sahi_trial(sahi_model, img, "Coarse SAHI (1024x1024)", slice_size=1024),
        run_sahi_trial(sahi_model, img, "Medium SAHI (640x640)", slice_size=640),
        run_sahi_trial(sahi_model, img, "Fine SAHI (512x512)", slice_size=512),
        run_sahi_trial(sahi_model, img, "Ultra-Fine SAHI (384x384)", slice_size=384),
        run_sahi_trial(sahi_model, img, "Fine SAHI 512 + Size Filter (20-280px)", slice_size=512, min_size=20, max_size=280),
    ]

    # Benchmark Summary Table
    print("\n" + "=" * 70)
    print(f"{'Method / Configuration':<42} | {'Detections':<10} | {'Time (s)':<8}")
    print("-" * 70)
    for t in trials:
        print(f"{t['name']:<42} | {t['detections']:<10} | {t['elapsed_sec']:<8.2f}")
    print("=" * 70)

    # Save 1:1 detail crop around a dense branch cluster (center right)
    # 600x400 crop window
    crop_box = (1900, 700, 2500, 1100)
    crops_dir = OUT_DIR / "crops"
    crops_dir.mkdir(exist_ok=True)

    summary = []
    for i, t in enumerate(trials):
        crop_name = f"trial_{i}_crop.jpg"
        crop_img = draw_patch(img, t["boxes"], crop_box)
        cv2.imwrite(str(crops_dir / crop_name), crop_img)
        summary.append({
            "name": t["name"],
            "detections": t["detections"],
            "elapsed_sec": t["elapsed_sec"],
            "crop": crop_name,
        })

    json_path = OUT_DIR / "benchmark_results.json"
    json_path.write_text(json.dumps(summary, indent=2))
    print(f"\n[Saved] Benchmark results: {json_path}")
    print(f"[Saved] Comparison patch crops: {crops_dir}/")


if __name__ == "__main__":
    main()
