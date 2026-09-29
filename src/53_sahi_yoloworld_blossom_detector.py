"""
SCRIPT 53 — 4K Sliced YOLO-World Blossom & Flower Detector (SAHI)
=================================================================

Applies native high-resolution sliced inference (SAHI) with fine-tuned/baked
YOLO-World checkpoints to detect tiny flower blossoms and phenological stages
across high-resolution (4K/UAV) aerial imagery and video footage.

Winning Recipe:
  - SAHI 512x512 tiles with 20% overlap
  - NMS postprocess IoU = 0.30
  - Default confidence = 0.13
  - Spatial bounding box filter: 20 <= (width, height) <= 280 px
"""

from __future__ import annotations

import argparse
import os
import subprocess
import time
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction


ROOT = Path(__file__).resolve().parent.parent
SCRATCH_DIR = Path("/mnt/data/scratch/apple-bud-detection") if Path("/mnt/data/scratch/apple-bud-detection").exists() else Path("/var/tmp/yolo-sandbox")
DEFAULT_MODEL = SCRATCH_DIR / "blossom_leaf_model.pt" if (SCRATCH_DIR / "blossom_leaf_model.pt").exists() else Path("/var/tmp/yolo-sandbox/blossom_leaf_model.pt")
DEFAULT_VIDEO = Path("/home/mchang/repos/hyperframes/assets/hero_footage/apfelbluten-row.mp4")
DEFAULT_OUT_DIR = Path("/mnt/data/scratch/apple-bud-detection/yolo-out") if Path("/mnt/data/scratch/apple-bud-detection/yolo-out").exists() else Path("/var/tmp/yolo-out")
DEFAULT_ANCHOR = DEFAULT_OUT_DIR / "anchor_35s_4k.png"


def load_detector(
    model_path: str | Path,
    conf: float = 0.13,
    device: str = "cuda:0",
) -> AutoDetectionModel:
    """Load Ultralytics/YOLO-World checkpoint wrapped in SAHI AutoDetectionModel."""
    model_path = Path(model_path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model checkpoint not found: {model_path}")

    return AutoDetectionModel.from_pretrained(
        model_type="ultralytics",
        model_path=str(model_path),
        confidence_threshold=conf,
        device=device,
    )


def predict_sliced_frame(
    frame_bgr: np.ndarray,
    model: AutoDetectionModel,
    slice_size: int = 512,
    overlap_ratio: float = 0.20,
    nms_iou: float = 0.30,
    min_size: int = 20,
    max_size: int = 280,
) -> Tuple[List[dict], np.ndarray]:
    """
    Run SAHI sliced detection on a single BGR image and return filtered detections
    plus annotated frame.
    """
    res = get_sliced_prediction(
        frame_bgr,
        model,
        slice_height=slice_size,
        slice_width=slice_size,
        overlap_height_ratio=overlap_ratio,
        overlap_width_ratio=overlap_ratio,
        postprocess_type="NMS",
        postprocess_match_metric="IOU",
        postprocess_match_threshold=nms_iou,
        verbose=0,
    )

    filtered = []
    annotated = frame_bgr.copy()
    box_color = (0, 185, 255)  # Vibrant Gold in BGR
    font = cv2.FONT_HERSHEY_DUPLEX

    for pred in res.object_prediction_list:
        bbox = pred.bbox.to_xyxy()
        x1, y1, x2, y2 = [int(v) for v in bbox]
        w, h = x2 - x1, y2 - y1

        if min_size <= w <= max_size and min_size <= h <= max_size:
            score = float(pred.score.value)
            category_name = pred.category.name if hasattr(pred, "category") and pred.category else "blossom"
            det = {
                "bbox": [x1, y1, x2, y2],
                "score": score,
                "category": category_name,
                "width": w,
                "height": h,
            }
            filtered.append(det)

            # Color code: Emerald for leaves, Gold for blossoms
            box_color = (50, 205, 50) if "leaf" in category_name else (0, 185, 255)

            # Draw 3px bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 3)

            # Draw header tag
            label = f"{category_name} {score:.2f}"
            (tw, th), _ = cv2.getTextSize(label, font, 0.65, 1)
            cv2.rectangle(annotated, (x1 - 1, max(0, y1 - th - 8)), (x1 + tw + 6, max(0, y1)), box_color, -1)
            cv2.putText(annotated, label, (x1 + 2, max(th + 2, y1 - 4)), font, 0.65, (0, 0, 0), 1, cv2.LINE_AA)

    return filtered, annotated


def process_image(
    input_path: Path,
    output_path: Path,
    model: AutoDetectionModel,
    slice_size: int = 512,
    overlap_ratio: float = 0.20,
    nms_iou: float = 0.30,
    min_size: int = 20,
    max_size: int = 280,
) -> int:
    """Process a single image file and write annotated output."""
    img = cv2.imread(str(input_path))
    if img is None:
        raise ValueError(f"Could not read image: {input_path}")

    t0 = time.time()
    detections, annotated = predict_sliced_frame(
        img,
        model,
        slice_size=slice_size,
        overlap_ratio=overlap_ratio,
        nms_iou=nms_iou,
        min_size=min_size,
        max_size=max_size,
    )
    dt = time.time() - t0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), annotated)
    print(f"[Image] {len(detections)} blossoms detected in {dt:.2f}s -> {output_path}")
    return len(detections)


def process_video(
    input_video: Path,
    output_video: Path,
    model: AutoDetectionModel,
    start_sec: float = 34.0,
    duration_sec: float = 2.0,
    slice_size: int = 512,
    overlap_ratio: float = 0.20,
    nms_iou: float = 0.30,
    min_size: int = 20,
    max_size: int = 280,
) -> None:
    """Stream sliced predictions over video segment via FFmpeg direct pipe."""
    cap = cv2.VideoCapture(str(input_video))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {input_video}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 29.97
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(fps * duration_sec)

    cap.set(cv2.CAP_PROP_POS_MSEC, start_sec * 1000)
    output_video.parent.mkdir(parents=True, exist_ok=True)

    cmd_ffmpeg = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "bgr24",
        "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-crf", "16",
        "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_video),
    ]
    proc = subprocess.Popen(cmd_ffmpeg, stdin=subprocess.PIPE)

    t_start = time.time()
    print(f"[Video] Processing {total_frames} frames ({duration_sec}s) at native {width}x{height}...")

    for i in range(total_frames):
        t_f = time.time()
        ret, frame = cap.read()
        if not ret:
            break

        dets, annotated = predict_sliced_frame(
            frame,
            model,
            slice_size=slice_size,
            overlap_ratio=overlap_ratio,
            nms_iou=nms_iou,
            min_size=min_size,
            max_size=max_size,
        )

        proc.stdin.write(annotated.tobytes())
        dt = time.time() - t_f
        elapsed = time.time() - t_start
        eta = (total_frames - (i + 1)) * (elapsed / (i + 1))
        print(f"  Frame {i+1}/{total_frames} ({len(dets)} blossoms) in {dt:.2f}s | Elapsed: {elapsed:.0f}s | ETA: {eta:.0f}s")

    cap.release()
    proc.stdin.close()
    proc.wait()

    if output_video.exists():
        sz_mb = output_video.stat().st_size / (1024 * 1024)
        print(f"[Video Complete] Rendered {output_video} ({sz_mb:.1f} MB) in {time.time() - t_start:.1f}s")


def main():
    parser = argparse.ArgumentParser(description="4K Sliced YOLO-World Blossom Detector")
    parser.add_argument("--model", type=str, default=str(DEFAULT_MODEL), help="Path to YOLO-World model checkpoint")
    parser.add_argument("--image", type=str, default="", help="Path to input image")
    parser.add_argument("--video", type=str, default="", help="Path to input video")
    parser.add_argument("--output", type=str, default="", help="Path to output file")
    parser.add_argument("--conf", type=float, default=0.13, help="Confidence threshold")
    parser.add_argument("--slice-size", type=int, default=512, help="SAHI square tile size")
    parser.add_argument("--overlap", type=float, default=0.20, help="Tile overlap ratio")
    parser.add_argument("--iou", type=float, default=0.30, help="NMS merge IoU threshold")
    parser.add_argument("--min-size", type=int, default=20, help="Minimum bbox width/height")
    parser.add_argument("--max-size", type=int, default=280, help="Maximum bbox width/height")
    parser.add_argument("--start-sec", type=float, default=34.0, help="Video start seek time in seconds")
    parser.add_argument("--duration-sec", type=float, default=2.0, help="Video processing duration in seconds")
    parser.add_argument("--device", type=str, default="cuda:0", help="Inference device")
    args = parser.parse_args()

    # Fallback to test anchor image if no inputs specified
    if not args.image and not args.video:
        if DEFAULT_ANCHOR.exists():
            args.image = str(DEFAULT_ANCHOR)
            args.output = str(DEFAULT_OUT_DIR / "blossom_detector_test.png")
            print(f"No input provided; defaulting to anchor image: {DEFAULT_ANCHOR}")
        else:
            parser.error("Please supply --image or --video")

    model = load_detector(args.model, conf=args.conf, device=args.device)

    if args.image:
        out_path = Path(args.output or (DEFAULT_OUT_DIR / "blossom_detected.png"))
        process_image(
            Path(args.image),
            out_path,
            model,
            slice_size=args.slice_size,
            overlap_ratio=args.overlap,
            nms_iou=args.iou,
            min_size=args.min_size,
            max_size=args.max_size,
        )
    elif args.video:
        out_path = Path(args.output or (DEFAULT_OUT_DIR / "blossom_detected.mp4"))
        process_video(
            Path(args.video),
            out_path,
            model,
            start_sec=args.start_sec,
            duration_sec=args.duration_sec,
            slice_size=args.slice_size,
            overlap_ratio=args.overlap,
            nms_iou=args.iou,
            min_size=args.min_size,
            max_size=args.max_size,
        )


if __name__ == "__main__":
    main()
