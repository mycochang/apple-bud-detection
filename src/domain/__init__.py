"""Pure Domain Models and Functions (Zero external frameworks/IO)."""

from .geometry import (
    compute_iou,
    xywh_to_xyxy,
    xyxy_to_xywh,
    normalize_xyxy,
    unnormalize_xyxy,
    is_valid_size,
    filter_boxes_by_size,
)
from .phenology import (
    PhenologyStage,
    get_stage_by_id,
    get_stage_name,
    get_stage_color_bgr,
    get_stage_color_hex,
    NUM_CLASSES,
    ALL_STAGE_NAMES,
)

__all__ = [
    "compute_iou",
    "xywh_to_xyxy",
    "xyxy_to_xywh",
    "normalize_xyxy",
    "unnormalize_xyxy",
    "is_valid_size",
    "filter_boxes_by_size",
    "PhenologyStage",
    "get_stage_by_id",
    "get_stage_name",
    "get_stage_color_bgr",
    "get_stage_color_hex",
    "NUM_CLASSES",
    "ALL_STAGE_NAMES",
]
