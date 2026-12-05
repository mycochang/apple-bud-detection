"""
Unit & Contract tests for DetectorPort and UltralyticsDetectorAdapter.
Uses tests/fixtures/fixture_frame.jpg as the canonical test fixture.
"""

from pathlib import Path
import cv2
import numpy as np
import pytest

from src.application.ports.detector_port import Detection, DetectorPort
from src.adapters.ultralytics_adapter import UltralyticsDetectorAdapter


FIXTURE_IMAGE = Path(__file__).resolve().parent.parent / "fixtures" / "fixture_frame.jpg"
SCRATCH_DIR = Path("/mnt/data/scratch/apple-bud-detection") if Path("/mnt/data/scratch/apple-bud-detection").exists() else Path("/var/tmp/yolo-sandbox")
MODEL_PATH = SCRATCH_DIR / "blossom_leaf_model.pt" if (SCRATCH_DIR / "blossom_leaf_model.pt").exists() else Path("/var/tmp/yolo-sandbox/blossom_leaf_model.pt")


def test_detection_value_object():
    det = Detection(bbox=[10.0, 20.0, 60.0, 100.0], score=0.85, category="blossom", category_id=0)
    assert det.width == 50.0
    assert det.height == 80.0
    assert det.is_blossom is True
    assert det.is_leaf is False

    leaf_det = Detection(bbox=[0.0, 0.0, 30.0, 40.0], score=0.75, category="green leaf", category_id=1)
    assert leaf_det.is_leaf is True
    assert leaf_det.is_blossom is False


def test_fixture_frame_exists():
    assert FIXTURE_IMAGE.exists(), f"Missing fixture image: {FIXTURE_IMAGE}"
    img = cv2.imread(str(FIXTURE_IMAGE))
    assert img is not None
    assert img.shape == (512, 512, 3)


def test_adapter_satisfies_detector_port():
    adapter = UltralyticsDetectorAdapter(model_path=MODEL_PATH, device="cuda:0")
    assert isinstance(adapter, DetectorPort)


def test_adapter_predict_on_fixture_frame():
    img = cv2.imread(str(FIXTURE_IMAGE))
    adapter = UltralyticsDetectorAdapter(model_path=MODEL_PATH, device="cuda:0")

    detections = adapter.predict(img, conf=0.10)
    assert isinstance(detections, list)
    assert len(detections) > 0

    for det in detections:
        assert isinstance(det, Detection)
        assert 0.0 <= det.score <= 1.0
        assert det.width > 0
        assert det.height > 0


def test_adapter_sliced_predict_on_fixture_frame():
    img = cv2.imread(str(FIXTURE_IMAGE))
    adapter = UltralyticsDetectorAdapter(model_path=MODEL_PATH, device="cuda:0")

    detections = adapter.predict_sliced(
        img,
        slice_size=512,
        overlap=0.20,
        nms_iou=0.30,
        conf=0.10,
        min_size=20,
        max_size=280,
    )
    assert isinstance(detections, list)
    assert len(detections) > 0

    # Ensure both blossoms and/or leaves are parsed
    categories = {d.category for d in detections}
    assert any("blossom" in c.lower() or "flower" in c.lower() or "leaf" in c.lower() for c in categories)
