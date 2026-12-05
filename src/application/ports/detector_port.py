"""
Outbound Detector Port (Contract).
Decouples domain workflows and presentation from deep learning frameworks.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Protocol, Sequence, runtime_checkable
import numpy as np


@dataclass(frozen=True)
class Detection:
    """Immutable detection value object."""
    bbox: List[float]       # [x1, y1, x2, y2] in pixels
    score: float
    category: str
    category_id: int = 0

    @property
    def width(self) -> float:
        return float(self.bbox[2] - self.bbox[0])

    @property
    def height(self) -> float:
        return float(self.bbox[3] - self.bbox[1])

    @property
    def is_blossom(self) -> bool:
        cat = self.category.lower()
        return "blossom" in cat or "flower" in cat

    @property
    def is_leaf(self) -> bool:
        return "leaf" in self.category.lower()


@runtime_checkable
class DetectorPort(Protocol):
    """Outbound port interface for any object detector."""

    def predict(
        self,
        frame_bgr: np.ndarray,
        conf: float = 0.10,
        imgsz: int = 1280,
    ) -> List[Detection]:
        """Run whole-frame detection on an image."""
        ...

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
        """Run sliced tile detection (SAHI) on an image."""
        ...
