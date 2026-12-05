"""
Pure Domain Phenology Stages, Enums, and Color Specifications.
Defines canonical 6-stage Apple Flower Bud Phenology vocabulary (BBCH scale).
"""

from __future__ import annotations

from enum import IntEnum
from typing import Dict, List, Tuple


class PhenologyStage(IntEnum):
    DORMANT = 0
    SILVER_TIP = 1
    GREEN_TIP = 2
    PINK_CLUSTER = 3
    BLOOM = 4
    PETAL_FALL = 5


NUM_CLASSES = len(PhenologyStage)

STAGE_NAMES: Dict[PhenologyStage, str] = {
    PhenologyStage.DORMANT: "Dormant",
    PhenologyStage.SILVER_TIP: "Silver Tip",
    PhenologyStage.GREEN_TIP: "Green Tip",
    PhenologyStage.PINK_CLUSTER: "Pink Cluster",
    PhenologyStage.BLOOM: "Bloom",
    PhenologyStage.PETAL_FALL: "Petal Fall",
}

ALL_STAGE_NAMES: List[str] = [STAGE_NAMES[stage] for stage in PhenologyStage]

# BGR color mapping for visualization
STAGE_COLORS_BGR: Dict[PhenologyStage, Tuple[int, int, int]] = {
    PhenologyStage.DORMANT: (60, 60, 60),          # Dark Gray
    PhenologyStage.SILVER_TIP: (180, 180, 180),    # Silver / Light Gray
    PhenologyStage.GREEN_TIP: (50, 205, 50),       # Emerald Green
    PhenologyStage.PINK_CLUSTER: (203, 150, 240),  # Pink / Magenta
    PhenologyStage.BLOOM: (0, 185, 255),           # Electric Gold / White
    PhenologyStage.PETAL_FALL: (220, 150, 190),    # Violet / Soft Purple
}

# Hex color mapping for web UI and reports
STAGE_COLORS_HEX: Dict[PhenologyStage, str] = {
    PhenologyStage.DORMANT: "#3c3c3c",
    PhenologyStage.SILVER_TIP: "#b4b4b4",
    PhenologyStage.GREEN_TIP: "#32cd32",
    PhenologyStage.PINK_CLUSTER: "#f096cb",
    PhenologyStage.BLOOM: "#ffb900",
    PhenologyStage.PETAL_FALL: "#be96dc",
}


def get_stage_by_id(class_id: int) -> PhenologyStage:
    """Retrieve PhenologyStage enum from integer class id (0..5)."""
    return PhenologyStage(class_id)


def get_stage_name(class_id: int) -> str:
    """Retrieve string name from integer class id (0..5)."""
    return STAGE_NAMES[PhenologyStage(class_id)]


def get_stage_color_bgr(stage: PhenologyStage) -> Tuple[int, int, int]:
    """Retrieve (B, G, R) color tuple for a given stage."""
    return STAGE_COLORS_BGR[stage]


def get_stage_color_hex(stage: PhenologyStage) -> str:
    """Retrieve #RRGGBB color hex string for a given stage."""
    return STAGE_COLORS_HEX[stage]
