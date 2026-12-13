"""Detector interfaces and shared post-processing helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Detection:
    """Single 2D bounding-box detection."""

    bbox: tuple[float, float, float, float]
    score: float
    class_id: int
    class_name: str


def filter_ignore_regions(
    detections: list[Detection],
    ignore_regions: list[tuple[int, int, int, int]] | None,
) -> list[Detection]:
    """Drop detections whose center falls inside any (x1, y1, x2, y2) ignore region."""
    if not ignore_regions:
        return detections

    kept: list[Detection] = []
    for det in detections:
        x1, y1, x2, y2 = det.bbox
        cx = 0.5 * (x1 + x2)
        cy = 0.5 * (y1 + y2)
        inside = any(
            ix1 <= cx <= ix2 and iy1 <= cy <= iy2
            for ix1, iy1, ix2, iy2 in ignore_regions
        )
        if not inside:
            kept.append(det)
    return kept
