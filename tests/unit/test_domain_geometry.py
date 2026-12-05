"""
Unit tests for pure domain bounding box geometry and transformations.
Must run in < 0.1s without GPU or torch dependencies.
"""

import pytest
from src.domain.geometry import (
    compute_iou,
    xywh_to_xyxy,
    xyxy_to_xywh,
    normalize_xyxy,
    unnormalize_xyxy,
    is_valid_size,
    filter_boxes_by_size,
)


def test_compute_iou_identical():
    boxA = [10.0, 10.0, 50.0, 50.0]
    boxB = [10.0, 10.0, 50.0, 50.0]
    assert compute_iou(boxA, boxB) == pytest.approx(1.0)


def test_compute_iou_no_overlap():
    boxA = [0.0, 0.0, 10.0, 10.0]
    boxB = [20.0, 20.0, 30.0, 30.0]
    assert compute_iou(boxA, boxB) == 0.0


def test_compute_iou_half_overlap():
    boxA = [0.0, 0.0, 20.0, 10.0]
    boxB = [10.0, 0.0, 30.0, 10.0]
    # Inter area = 10 * 10 = 100
    # Union area = 200 + 200 - 100 = 300
    assert compute_iou(boxA, boxB) == pytest.approx(100.0 / 300.0)


def test_xywh_to_xyxy():
    # cx=100, cy=100, w=40, h=60
    # x1=80, y1=70, x2=120, y2=130
    xyxy = xywh_to_xyxy([100.0, 100.0, 40.0, 60.0])
    assert xyxy == [80.0, 70.0, 120.0, 130.0]


def test_xyxy_to_xywh():
    xywh = xyxy_to_xywh([80.0, 70.0, 120.0, 130.0])
    assert xywh == [100.0, 100.0, 40.0, 60.0]


def test_normalize_and_unnormalize():
    img_w, img_h = 3840, 2160
    raw_box = [384.0, 216.0, 1920.0, 1080.0]
    norm = normalize_xyxy(raw_box, img_w, img_h)
    assert norm == pytest.approx([0.1, 0.1, 0.5, 0.5])

    reconstructed = unnormalize_xyxy(norm, img_w, img_h)
    assert reconstructed == pytest.approx(raw_box)


def test_is_valid_size():
    assert is_valid_size([0, 0, 100, 100], min_size=20, max_size=280) is True
    assert is_valid_size([0, 0, 10, 100], min_size=20, max_size=280) is False  # too narrow
    assert is_valid_size([0, 0, 300, 100], min_size=20, max_size=280) is False # too wide


def test_filter_boxes_by_size():
    boxes = [
        {"bbox": [0, 0, 50, 50], "score": 0.8},
        {"bbox": [0, 0, 10, 50], "score": 0.5},   # filtered
        {"bbox": [0, 0, 400, 50], "score": 0.9},  # filtered
        {"bbox": [100, 100, 180, 180], "score": 0.7},
    ]
    filtered = filter_boxes_by_size(boxes, min_size=20, max_size=280)
    assert len(filtered) == 2
    assert filtered[0]["score"] == 0.8
    assert filtered[1]["score"] == 0.7
