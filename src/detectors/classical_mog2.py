"""Classical MOG2 background subtraction + morphology + contour blob detector (F1, C5)."""

from __future__ import annotations

import cv2
import numpy as np

from src.detectors import Detection, filter_ignore_regions


class MOG2Detector:
    """Non-deep-learning vehicle blob detector using MOG2 and morphological cleanup."""

    def __init__(
        self,
        history: int = 500,
        var_threshold: float = 16.0,
        min_area: int = 400,
        kernel_size: int = 5,
    ) -> None:
        self.bg_sub = cv2.createBackgroundSubtractorMOG2(
            history=history,
            varThreshold=var_threshold,
            detectShadows=True,
        )
        self.min_area = min_area
        self.kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (kernel_size, kernel_size)
        )

    def detect(
        self,
        frame: np.ndarray,
        ignore_regions: list[tuple[int, int, int, int]] | None = None,
    ) -> list[Detection]:
        """Detect foreground vehicle blobs in a BGR frame."""
        fg_mask = self.bg_sub.apply(frame)
        # Keep definite foreground (255), discard shadows (127)
        _, binary = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, self.kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, self.kernel)

        contours, _ = cv2.findContours(
            cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        detections: list[Detection] = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < self.min_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            detections.append(
                Detection(
                    bbox=(float(x), float(y), float(x + w), float(y + h)),
                    score=1.0,
                    class_id=0,
                    class_name="vehicle",
                )
            )
        return filter_ignore_regions(detections, ignore_regions)
