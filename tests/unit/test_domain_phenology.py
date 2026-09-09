"""
Unit tests for pure domain phenology stages, class mappings, and display tokens.
"""

import pytest
from src.domain.phenology import (
    PhenologyStage,
    get_stage_by_id,
    get_stage_name,
    get_stage_color_bgr,
    get_stage_color_hex,
    NUM_CLASSES,
    ALL_STAGE_NAMES,
)


def test_num_classes():
    assert NUM_CLASSES == 6
    assert len(ALL_STAGE_NAMES) == 6


def test_stage_lookup_by_id():
    assert get_stage_by_id(0) == PhenologyStage.DORMANT
    assert get_stage_by_id(2) == PhenologyStage.GREEN_TIP
    assert get_stage_by_id(4) == PhenologyStage.BLOOM
    assert get_stage_by_id(5) == PhenologyStage.PETAL_FALL


def test_stage_name_resolution():
    assert get_stage_name(0) == "Dormant"
    assert get_stage_name(1) == "Silver Tip"
    assert get_stage_name(2) == "Green Tip"
    assert get_stage_name(3) == "Pink Cluster"
    assert get_stage_name(4) == "Bloom"
    assert get_stage_name(5) == "Petal Fall"


def test_stage_colors():
    # Bloom should be vibrant gold/orange
    bgr = get_stage_color_bgr(PhenologyStage.BLOOM)
    assert isinstance(bgr, tuple) and len(bgr) == 3

    # Green tip should have dominant green in BGR (index 1)
    green_tip_bgr = get_stage_color_bgr(PhenologyStage.GREEN_TIP)
    assert green_tip_bgr[1] > green_tip_bgr[0] and green_tip_bgr[1] > green_tip_bgr[2]

    # Hex string format check (#RRGGBB)
    hex_color = get_stage_color_hex(PhenologyStage.BLOOM)
    assert hex_color.startswith("#") and len(hex_color) == 7
