"""
Pure Domain Geometry & Bounding Box Transformations.
Free of OpenCV, PyTorch, or filesystem side effects.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple, Union


def compute_iou(boxA: Sequence[float], boxB: Sequence[float]) -> float:
    """Calculate Intersection-over-Union (IoU) between two [x1, y1, x2, y2] boxes."""
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    inter_w = max(0.0, xB - xA)
    inter_h = max(0.0, yB - yA)
    inter_area = inter_w * inter_h

    boxA_area = max(0.0, (boxA[2] - boxA[0]) * (boxA[3] - boxA[1]))
    boxB_area = max(0.0, (boxB[2] - boxB[0]) * (boxB[3] - boxB[1]))

    union_area = boxA_area + boxB_area - inter_area
    return float(inter_area / union_area) if union_area > 0 else 0.0


def xywh_to_xyxy(box: Sequence[float]) -> List[float]:
    """Convert [center_x, center_y, width, height] to [x1, y1, x2, y2]."""
    cx, cy, w, h = box
    x1 = cx - (w / 2.0)
    y1 = cy - (h / 2.0)
    x2 = cx + (w / 2.0)
    y2 = cy + (h / 2.0)
    return [x1, y1, x2, y2]


def xyxy_to_xywh(box: Sequence[float]) -> List[float]:
    """Convert [x1, y1, x2, y2] to [center_x, center_y, width, height]."""
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    cx = x1 + (w / 2.0)
    cy = y1 + (h / 2.0)
    return [cx, cy, w, h]


def normalize_xyxy(box: Sequence[float], img_width: int, img_height: int) -> List[float]:
    """Normalize pixel coordinates [x1, y1, x2, y2] to range [0.0, 1.0]."""
    x1, y1, x2, y2 = box
    return [
        max(0.0, min(1.0, x1 / float(img_width))),
        max(0.0, min(1.0, y1 / float(img_height))),
        max(0.0, min(1.0, x2 / float(img_width))),
        max(0.0, min(1.0, y2 / float(img_height))),
    ]


def unnormalize_xyxy(box: Sequence[float], img_width: int, img_height: int) -> List[float]:
    """Convert normalized [0.0, 1.0] coordinates back to absolute pixel values."""
    nx1, ny1, nx2, ny2 = box
    return [
        nx1 * float(img_width),
        ny1 * float(img_height),
        nx2 * float(img_width),
        ny2 * float(img_height),
    ]


def is_valid_size(box: Sequence[float], min_size: int = 20, max_size: int = 280) -> bool:
    """Check whether a bounding box [x1, y1, x2, y2] falls within physical flower/leaf limits."""
    w = box[2] - box[0]
    h = box[3] - box[1]
    return bool(min_size <= w <= max_size and min_size <= h <= max_size)


def filter_boxes_by_size(
    detections: List[Dict[str, Union[List[float], float, str]]],
    min_size: int = 20,
    max_size: int = 280,
) -> List[Dict[str, Union[List[float], float, str]]]:
    """Filter list of detection dictionaries by bounding box dimension limits."""
    passed = []
    for d in detections:
        bbox = d.get("bbox")
        if bbox and is_valid_size(bbox, min_size=min_size, max_size=max_size):
            passed.append(d)
    return passed
