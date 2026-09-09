"""
Ultralytics & SAHI Detector Adapter.
Implements DetectorPort to drive YOLO, YOLO-World, and RT-DETR models.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional
import numpy as np

from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
from ultralytics import YOLO

from src.application.ports.detector_port import Detection, DetectorPort
from src.domain.geometry import is_valid_size


class UltralyticsDetectorAdapter(DetectorPort):
    """
    Concrete adapter connecting YOLO / YOLO-World / SAHI to the application layer.
    """

    def __init__(
        self,
        model_path: str | Path,
        device: str = "cuda:0",
        default_conf: float = 0.10,
    ):
        self.model_path = Path(model_path)
        self.device = device
        self.default_conf = default_conf

        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")

        # Direct YOLO model for whole-frame inference
        self._yolo = YOLO(str(self.model_path))

        # SAHI wrapped detection model for sliced inference
        self._sahi = AutoDetectionModel.from_pretrained(
            model_type="ultralytics",
            model_path=str(self.model_path),
            confidence_threshold=default_conf,
            device=device,
        )

    def predict(
        self,
        frame_bgr: np.ndarray,
        conf: float = 0.10,
        imgsz: int = 1280,
    ) -> List[Detection]:
        """Run whole-frame detection and map to Domain Detection value objects."""
        res = self._yolo.predict(
            source=frame_bgr,
            imgsz=imgsz,
            conf=conf,
            device=self.device,
            verbose=False,
        )[0]

        detections: List[Detection] = []
        if res.boxes is not None and len(res.boxes) > 0:
            boxes = res.boxes.xyxy.cpu().numpy()
            confs = res.boxes.conf.cpu().numpy()
            clss = res.boxes.cls.cpu().numpy().astype(int)

            for b, c, cls_id in zip(boxes, confs, clss):
                cat_name = self._yolo.names.get(cls_id, str(cls_id))
                detections.append(
                    Detection(
                        bbox=[float(v) for v in b],
                        score=float(c),
                        category=cat_name,
                        category_id=int(cls_id),
                    )
                )

        return detections

    def predict_sliced(
        self,
        frame_bgr: np.ndarray,
        slice_size: int = 512,
        overlap: float = 0.20,
        nms_iou: float = 0.30,
        conf: float = 0.10,
        min_size: int = 20,
        max_size: int = 280,
    ) -> List[Detection]:
        """Run SAHI sliced tile inference and map to Domain Detection value objects."""
        # Sync confidence threshold if different from init
        if self._sahi.confidence_threshold != conf:
            self._sahi.confidence_threshold = conf

        res = get_sliced_prediction(
            frame_bgr,
            self._sahi,
            slice_height=slice_size,
            slice_width=slice_size,
            overlap_height_ratio=overlap,
            overlap_width_ratio=overlap,
            postprocess_type="NMS",
            postprocess_match_metric="IOU",
            postprocess_match_threshold=nms_iou,
            verbose=0,
        )

        detections: List[Detection] = []
        for pred in res.object_prediction_list:
            b = pred.bbox.to_xyxy()
            score = float(pred.score.value)
            cat_name = pred.category.name if hasattr(pred, "category") and pred.category else "blossom"
            cat_id = pred.category.id if hasattr(pred, "category") and pred.category else 0

            if is_valid_size(b, min_size=min_size, max_size=max_size):
                detections.append(
                    Detection(
                        bbox=[float(v) for v in b],
                        score=score,
                        category=cat_name,
                        category_id=int(cat_id),
                    )
                )

        return detections
