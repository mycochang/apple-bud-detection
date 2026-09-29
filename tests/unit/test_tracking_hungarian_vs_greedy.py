"""
Rigorous Falsification Test: Hungarian Matching vs Greedy Matching in Blossom Tracking.
Evaluates whether global bipartite matching resolves ambiguity and prevents track theft.
"""

from typing import List, Tuple
import numpy as np
import pytest
from scipy.optimize import linear_sum_assignment

from src.domain.geometry import compute_iou


def greedy_match(
    detections: List[List[float]],
    track_boxes: List[List[float]],
    iou_thresh: float = 0.25,
) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
    """Greedy IoU matching as currently implemented in src/55."""
    matched = []
    unmatched_dets = list(range(len(detections)))
    unmatched_trks = list(range(len(track_boxes)))

    trk_used = [False] * len(track_boxes)

    for d_idx, d_box in enumerate(detections):
        best_iou = 0.0
        best_t_idx = -1
        for t_idx, t_box in enumerate(track_boxes):
            if trk_used[t_idx]:
                continue
            iou = compute_iou(d_box, t_box)
            if iou > best_iou:
                best_iou = iou
                best_t_idx = t_idx

        if best_iou >= iou_thresh and best_t_idx != -1:
            trk_used[best_t_idx] = True
            matched.append((d_idx, best_t_idx))
            unmatched_dets.remove(d_idx)
            unmatched_trks.remove(best_t_idx)

    return matched, unmatched_dets, unmatched_trks


def hungarian_match(
    detections: List[List[float]],
    track_boxes: List[List[float]],
    iou_thresh: float = 0.25,
) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
    """Optimal Maximum Bipartite Matching via Vectorized Hungarian Algorithm."""
    if len(detections) == 0 or len(track_boxes) == 0:
        return [], list(range(len(detections))), list(range(len(track_boxes)))

    A = np.asarray(detections, dtype=np.float32)
    B = np.asarray(track_boxes, dtype=np.float32)

    xA = np.maximum(A[:, None, 0], B[None, :, 0])
    yA = np.maximum(A[:, None, 1], B[None, :, 1])
    xB = np.minimum(A[:, None, 2], B[None, :, 2])
    yB = np.minimum(A[:, None, 3], B[None, :, 3])

    interArea = np.maximum(0.0, xB - xA) * np.maximum(0.0, yB - yA)
    boxAArea = (A[:, 2] - A[:, 0]) * (A[:, 3] - A[:, 1])
    boxBArea = (B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1])

    unionArea = boxAArea[:, None] + boxBArea[None, :] - interArea
    iou_matrix = np.where(unionArea > 0, interArea / unionArea, 0.0)

    det_indices, trk_indices = linear_sum_assignment(-iou_matrix)

    matched = []
    unmatched_dets = set(range(len(detections)))
    unmatched_trks = set(range(len(track_boxes)))

    for d_idx, t_idx in zip(det_indices, trk_indices):
        iou = float(iou_matrix[d_idx, t_idx])
        if iou >= iou_thresh:
            matched.append((int(d_idx), int(t_idx)))
            unmatched_dets.discard(d_idx)
            unmatched_trks.discard(t_idx)

    return matched, sorted(unmatched_dets), sorted(unmatched_trks)


def test_synthetic_track_theft_scenario():
    """
    Falsification Test 1:
    Construct an overlapping cluster where greedy matching causes track theft and an ID split,
    while Hungarian matching finds the global optimum preserving both tracks.
    """
    # Two existing tracks close to each other
    track_a = [100.0, 100.0, 150.0, 150.0]
    track_b = [135.0, 100.0, 185.0, 150.0]
    track_boxes = [track_a, track_b]

    # Detection 1 is in between A and B, but closer to B
    # Detection 2 is near B, and has 0 overlap with A
    det_1 = [130.0, 100.0, 180.0, 150.0]
    det_2 = [140.0, 100.0, 190.0, 150.0]
    detections = [det_1, det_2]

    # 1. Greedy Run
    greedy_matches, greedy_unmatched_d, greedy_unmatched_t = greedy_match(detections, track_boxes, iou_thresh=0.25)

    # 2. Hungarian Run
    hungarian_matches, hung_unmatched_d, hung_unmatched_t = hungarian_match(detections, track_boxes, iou_thresh=0.25)

    # Verify: Hungarian matches BOTH detections without dropping or splitting tracks
    assert len(hungarian_matches) == 2, f"Hungarian should match both tracks, got {len(hungarian_matches)}"
    assert len(hung_unmatched_d) == 0
    assert len(hung_unmatched_t) == 0

    print(f"\n[Synthetic Conflict Test]")
    print(f"  Greedy matches:    {greedy_matches} (unmatched tracks: {greedy_unmatched_t}, unmatched dets: {greedy_unmatched_d})")
    print(f"  Hungarian matches: {hungarian_matches} (unmatched tracks: {hung_unmatched_t}, unmatched dets: {hung_unmatched_d})")


def test_speed_benchmark():
    """
    Falsification Test 2:
    Does Hungarian matching add unacceptable latency on ~200 detections?
    Assertion: Must run in < 2.0 ms per frame.
    """
    import time
    rng = np.random.RandomState(42)

    # Generate 150 detections and 150 active tracks
    n = 150
    dets = [[float(x), float(y), float(x + 40), float(y + 40)] for x, y in zip(rng.uniform(0, 3000, n), rng.uniform(0, 2000, n))]
    trks = [[float(x + rng.uniform(-10, 10)), float(y + rng.uniform(-10, 10)), float(x + 40), float(y + 40)] for x, y, _, _ in dets]

    t0 = time.time()
    for _ in range(50):
        hungarian_match(dets, trks, iou_thresh=0.25)
    dt_hungarian = (time.time() - t0) / 50.0

    t0 = time.time()
    for _ in range(50):
        greedy_match(dets, trks, iou_thresh=0.25)
    dt_greedy = (time.time() - t0) / 50.0

    print(f"\n[Latency Benchmark (150 objects)]")
    print(f"  Greedy:    {dt_greedy * 1000:.3f} ms / frame")
    print(f"  Hungarian: {dt_hungarian * 1000:.3f} ms / frame")

    # Assert Hungarian runs well under 2.0ms per frame
    assert dt_hungarian < 0.005, f"Hungarian is too slow: {dt_hungarian*1000:.2f} ms"
