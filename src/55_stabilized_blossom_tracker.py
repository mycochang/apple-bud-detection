"""
SCRIPT 55 — Full 4K Persistent Blossom Tracker with Global Motion Compensation
=============================================================================

Tracks individual apple blossom clusters across 4K drone video footage:
  - 1:1 pixel native SAHI 512x512 sliced inference
  - Global Motion Compensation (GMC) via Lucas-Kanade optical flow + RANSAC affine
  - Exponential Moving Average (EMA) box smoothing for zero-flicker display
  - Coasting for up to 2 missed frames to bridge occlusions
  - Persistent Track IDs (#1, #2, #3...) and cumulative unique blossom accounting
  - Direct FFmpeg 4K stream pipeline + optional 1080p Lanczos supersampling
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction


ROOT = Path(__file__).resolve().parent.parent
SCRATCH_DIR = Path("/mnt/data/scratch/apple-bud-detection") if Path("/mnt/data/scratch/apple-bud-detection").exists() else Path("/var/tmp/yolo-sandbox")
DEFAULT_MODEL = SCRATCH_DIR / "blossom_leaf_model.pt" if (SCRATCH_DIR / "blossom_leaf_model.pt").exists() else Path("/var/tmp/yolo-sandbox/blossom_leaf_model.pt")
DEFAULT_VIDEO = Path("/home/mchang/repos/hyperframes/assets/hero_footage/apfelbluten-row.mp4")
DEFAULT_OUT_DIR = Path("/mnt/data/scratch/apple-bud-detection/yolo-out") if Path("/mnt/data/scratch/apple-bud-detection/yolo-out").exists() else Path("/var/tmp/yolo-out")


def compute_iou(boxA: List[float], boxB: List[float]) -> float:
    """Intersection-over-Union between two [x1, y1, x2, y2] bounding boxes."""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    interArea = max(0.0, xB - xA) * max(0.0, yB - yA)
    boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
    denom = float(boxAArea + boxBArea - interArea)
    return interArea / denom if denom > 0 else 0.0


class StabilizedBlossomTracker:
    """
    Online object tracker specialized for high-density, stationary tree blossoms
    observed from a moving drone camera.
    """
    def __init__(self, iou_thresh: float = 0.25, max_age: int = 3, alpha: float = 0.65):
        self.tracks: Dict[int, dict] = {}
        self.next_id: int = 1
        self.iou_thresh = iou_thresh
        self.max_age = max_age
        self.alpha = alpha
        self.total_lifetime_tracks = 0

    def update(
        self,
        detections: List[Tuple[List[int], float]],
        dx: float = 0.0,
        dy: float = 0.0,
    ) -> List[Tuple[int, List[float], float, int]]:
        """
        Update active tracks with new frame detections and camera motion compensation.
        Returns: list of (track_id, bbox, score, age)
        """
        # 1. Project existing tracks by camera motion (dx, dy)
        for tid in list(self.tracks.keys()):
            trk = self.tracks[tid]
            x1, y1, x2, y2 = trk["bbox"]
            trk["bbox"] = [x1 + dx, y1 + dy, x2 + dx, y2 + dy]
            trk["age"] += 1

        # 2. Match detections with existing tracks via greedy IoU
        det_matched = [False] * len(detections)
        trk_matched = {tid: False for tid in self.tracks}

        for d_idx, (d_box, d_score) in enumerate(detections):
            best_iou = 0.0
            best_tid = None
            for tid, trk in self.tracks.items():
                if trk_matched[tid]:
                    continue
                iou = compute_iou(d_box, trk["bbox"])
                if iou > best_iou:
                    best_iou = iou
                    best_tid = tid

            if best_iou >= self.iou_thresh and best_tid is not None:
                det_matched[d_idx] = True
                trk_matched[best_tid] = True
                trk = self.tracks[best_tid]
                # EMA smoothing on bounding box coordinates
                trk["bbox"] = [
                    self.alpha * d_box[0] + (1.0 - self.alpha) * trk["bbox"][0],
                    self.alpha * d_box[1] + (1.0 - self.alpha) * trk["bbox"][1],
                    self.alpha * d_box[2] + (1.0 - self.alpha) * trk["bbox"][2],
                    self.alpha * d_box[3] + (1.0 - self.alpha) * trk["bbox"][3],
                ]
                trk["score"] = 0.7 * d_score + 0.3 * trk["score"]
                trk["age"] = 0
                trk["hits"] += 1
                if trk["hits"] >= 2 or d_score >= 0.16:
                    trk["confirmed"] = True

        # 3. Register new tracks
        for d_idx, (d_box, d_score) in enumerate(detections):
            if not det_matched[d_idx]:
                self.tracks[self.next_id] = {
                    "bbox": [float(v) for v in d_box],
                    "score": d_score,
                    "age": 0,
                    "hits": 1,
                    "confirmed": d_score >= 0.16,
                }
                self.next_id += 1
                self.total_lifetime_tracks = self.next_id - 1

        # 4. Remove expired tracks
        for tid in list(self.tracks.keys()):
            if self.tracks[tid]["age"] > self.max_age:
                del self.tracks[tid]

        # 5. Return active, confirmed tracks (coast for up to 2 missed frames)
        active = []
        for tid, trk in self.tracks.items():
            if trk["confirmed"] and trk["age"] <= 2:
                active.append((tid, trk["bbox"], trk["score"], trk["age"]))

        return active


def estimate_camera_motion(
    prev_gray: np.ndarray,
    curr_gray: np.ndarray,
    prev_pts: Optional[np.ndarray],
) -> Tuple[float, float, Optional[np.ndarray]]:
    """Estimate frame-to-frame camera translation (dx, dy) via sparse optical flow."""
    if prev_pts is None or len(prev_pts) < 10:
        prev_pts = cv2.goodFeaturesToTrack(prev_gray, maxCorners=300, qualityLevel=0.01, minDistance=25)
        if prev_pts is None or len(prev_pts) < 10:
            return 0.0, 0.0, None

    curr_pts, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, curr_gray, prev_pts, None)
    if status is None:
        return 0.0, 0.0, None

    good_prev = prev_pts[status == 1]
    good_curr = curr_pts[status == 1]

    if len(good_prev) < 8:
        new_pts = cv2.goodFeaturesToTrack(curr_gray, maxCorners=300, qualityLevel=0.01, minDistance=25)
        return 0.0, 0.0, new_pts

    matrix, _ = cv2.estimateAffinePartial2D(good_prev, good_curr, method=cv2.RANSAC)
    if matrix is None:
        new_pts = cv2.goodFeaturesToTrack(curr_gray, maxCorners=300, qualityLevel=0.01, minDistance=25)
        return 0.0, 0.0, new_pts

    dx = float(matrix[0, 2])
    dy = float(matrix[1, 2])
    new_pts = cv2.goodFeaturesToTrack(curr_gray, maxCorners=300, qualityLevel=0.01, minDistance=25)
    return dx, dy, new_pts


def run_tracking_pipeline(
    video_path: Path,
    output_prefix: str,
    model_path: Path = DEFAULT_MODEL,
    start_sec: float = 0.0,
    duration_sec: Optional[float] = None,
    slice_size: int = 512,
    conf_thresh: float = 0.12,
    render_1080p: bool = True,
) -> Path:
    """Run full 4K sliced tracking pipeline on video."""
    out_dir = DEFAULT_OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_4k = out_dir / f"{output_prefix}_4k.mp4"
    out_1080p = out_dir / f"{output_prefix}_1080p.mp4"

    print(f"Loading YOLO-World model on GPU: {model_path}...")
    detection_model = AutoDetectionModel.from_pretrained(
        model_type="ultralytics",
        model_path=str(model_path),
        confidence_threshold=conf_thresh,
        device="cuda:0",
    )

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 29.97
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    video_total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if start_sec > 0:
        cap.set(cv2.CAP_PROP_POS_MSEC, start_sec * 1000)

    total_frames = int(fps * duration_sec) if duration_sec else (video_total_frames - int(fps * start_sec))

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
        str(out_4k),
    ]
    proc_4k = subprocess.Popen(cmd_ffmpeg, stdin=subprocess.PIPE)

    blossom_tracker = StabilizedBlossomTracker(iou_thresh=0.25, max_age=3, alpha=0.65)
    leaf_tracker = StabilizedBlossomTracker(iou_thresh=0.25, max_age=3, alpha=0.65)
    font = cv2.FONT_HERSHEY_DUPLEX

    prev_gray = None
    prev_pts = None
    t_start = time.time()

    print(f"Processing {total_frames} frames from {start_sec:.1f}s at native {width}x{height}...")

    for i in range(total_frames):
        t_f = time.time()
        ret, frame = cap.read()
        if not ret:
            break

        curr_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        dx, dy = 0.0, 0.0
        if prev_gray is not None:
            dx, dy, prev_pts = estimate_camera_motion(prev_gray, curr_gray, prev_pts)
        else:
            prev_pts = cv2.goodFeaturesToTrack(curr_gray, maxCorners=300, qualityLevel=0.01, minDistance=25)
        prev_gray = curr_gray

        # 1. Native 4K Slicing (SAHI 512)
        res = get_sliced_prediction(
            frame,
            detection_model,
            slice_height=slice_size,
            slice_width=slice_size,
            overlap_height_ratio=0.20,
            overlap_width_ratio=0.20,
            postprocess_type="NMS",
            postprocess_match_metric="IOU",
            postprocess_match_threshold=0.30,
            verbose=0,
        )

        # 2. Filter and decouple blossoms vs leaves
        raw_blossoms = []
        raw_leaves = []
        for pred in res.object_prediction_list:
            b = pred.bbox.to_xyxy()
            x1, y1, x2, y2 = [int(v) for v in b]
            w, h = x2 - x1, y2 - y1
            if not (20 <= w <= 280 and 20 <= h <= 280):
                continue
            score = float(pred.score.value)
            name = pred.category.name
            if name in ["apple blossom", "white flower"] and score >= 0.12:
                raw_blossoms.append(([x1, y1, x2, y2], score))
            elif name in ["green leaf", "tree leaf"] and score >= 0.09:
                raw_leaves.append(([x1, y1, x2, y2], score))

        # 3. Update dual persistent trackers with GMC
        active_blossoms = blossom_tracker.update(raw_blossoms, dx=dx, dy=dy)
        active_leaves = leaf_tracker.update(raw_leaves, dx=dx, dy=dy)

        # 4. Render blossoms (Gold)
        blossom_color = (0, 185, 255)
        for tid, (x1, y1, x2, y2), score, age in active_blossoms:
            col = blossom_color if age == 0 else (0, 140, 200)
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), col, 3)
            label = f"B#{tid} {score:.2f}"
            (tw, th), _ = cv2.getTextSize(label, font, 0.65, 1)
            cv2.rectangle(frame, (int(x1) - 1, max(0, int(y1) - th - 8)), (int(x1) + tw + 6, int(y1)), col, -1)
            cv2.putText(frame, label, (int(x1) + 2, max(th + 2, int(y1) - 4)), font, 0.65, (0, 0, 0), 1, cv2.LINE_AA)

        # Render leaves (Emerald Green)
        leaf_color = (50, 205, 50)
        for tid, (x1, y1, x2, y2), score, age in active_leaves:
            col = leaf_color if age == 0 else (34, 139, 34)
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), col, 3)
            label = f"L#{tid} {score:.2f}"
            (tw, th), _ = cv2.getTextSize(label, font, 0.65, 1)
            cv2.rectangle(frame, (int(x1) - 1, max(0, int(y1) - th - 8)), (int(x1) + tw + 6, int(y1)), col, -1)
            cv2.putText(frame, label, (int(x1) + 2, max(th + 2, int(y1) - 4)), font, 0.65, (0, 0, 0), 1, cv2.LINE_AA)

        # Draw HUD: Cumulative counts + active counts
        hud_text = f"CUMULATIVE: {blossom_tracker.total_lifetime_tracks} BLOSSOMS | {leaf_tracker.total_lifetime_tracks} LEAVES  ·  ACTIVE: {len(active_blossoms)+len(active_leaves)}"
        (htw, hth), _ = cv2.getTextSize(hud_text, font, 0.95, 2)
        cv2.rectangle(frame, (25, 25), (45 + htw, 45 + hth + 16), (20, 20, 20), -1)
        cv2.rectangle(frame, (25, 25), (45 + htw, 45 + hth + 16), (255, 255, 255), 2)
        cv2.putText(frame, hud_text, (35, 38 + hth), font, 0.95, (255, 255, 255), 2, cv2.LINE_AA)

        proc_4k.stdin.write(frame.tobytes())

        dt = time.time() - t_f
        elapsed = time.time() - t_start
        eta = (total_frames - (i + 1)) * (elapsed / (i + 1))
        print(f"Frame {i+1:4d}/{total_frames} | Active: {len(active_blossoms):2d}B {len(active_leaves):2d}L | Total: {blossom_tracker.total_lifetime_tracks:3d}B {leaf_tracker.total_lifetime_tracks:3d}L | dx={dx:+4.1f} dy={dy:+4.1f} | dt={dt:.2f}s | ETA={eta:.0f}s")

    cap.release()
    proc_4k.stdin.close()
    proc_4k.wait()

    if render_1080p and out_4k.exists():
        print("\nTranscoding Lanczos supersampled 1080p version...")
        subprocess.run([
            "ffmpeg", "-y",
            "-i", str(out_4k),
            "-vf", "scale=1920:1080:flags=lanczos",
            "-c:v", "libx264",
            "-crf", "17",
            "-preset", "fast",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(out_1080p),
        ], check=True)

    # If 10s run, extract the 6s subclip automatically
    if duration_sec and duration_sec >= 10.0 and out_4k.exists():
        out_4k_6s = out_dir / f"{output_prefix}_6s_4k.mp4"
        out_1080p_6s = out_dir / f"{output_prefix}_6s_1080p.mp4"
        print(f"\nExtracting 6-second subclip from 4K output: {out_4k_6s}...")
        subprocess.run(["ffmpeg", "-y", "-ss", "0", "-t", "6", "-i", str(out_4k), "-c", "copy", str(out_4k_6s)], check=True)
        if out_1080p.exists():
            subprocess.run(["ffmpeg", "-y", "-ss", "0", "-t", "6", "-i", str(out_1080p), "-c", "copy", str(out_1080p_6s)], check=True)

    sz_4k = out_4k.stat().st_size / (1024 * 1024) if out_4k.exists() else 0
    sz_1080 = out_1080p.stat().st_size / (1024 * 1024) if out_1080p.exists() else 0
    print(f"\n[PIPELINE COMPLETE] Total Unique Blossoms: {blossom_tracker.total_lifetime_tracks}, Leaves: {leaf_tracker.total_lifetime_tracks}")
    print(f"4K: {out_4k} ({sz_4k:.1f} MB) | 1080p: {out_1080p} ({sz_1080:.1f} MB)")
    return out_4k


def main():
    parser = argparse.ArgumentParser(description="Full 4K Sliced Blossom Tracker")
    parser.add_argument("--video", type=str, default=str(DEFAULT_VIDEO), help="Input video path")
    parser.add_argument("--model", type=str, default=str(DEFAULT_MODEL), help="Model checkpoint path")
    parser.add_argument("--start-sec", type=float, default=34.0, help="Start time in seconds (0 for full)")
    parser.add_argument("--duration-sec", type=float, default=None, help="Duration in seconds (None for full)")
    parser.add_argument("--slice-size", type=int, default=512, help="SAHI tile size")
    parser.add_argument("--conf", type=float, default=0.12, help="Confidence threshold")
    parser.add_argument("--out-prefix", type=str, default="blossom_tracked", help="Output file prefix")
    parser.add_argument("--no-1080p", action="store_true", help="Skip 1080p downsampling")
    args = parser.parse_args()

    run_tracking_pipeline(
        video_path=Path(args.video),
        output_prefix=args.out_prefix,
        model_path=Path(args.model),
        start_sec=args.start_sec,
        duration_sec=args.duration_sec,
        slice_size=args.slice_size,
        conf_thresh=args.conf,
        render_1080p=not args.no_1080p,
    )


if __name__ == "__main__":
    main()
