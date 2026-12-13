"""Image-to-ground geometric calibration for speed estimation (F5)."""

from __future__ import annotations

import cv2
import numpy as np


class CameraCalibrator:
    """Maps 2D image coordinates to ground-plane metric coordinates (meters)."""

    def __init__(
        self,
        pixels_per_meter: float | None = 10.0,
        homography: np.ndarray | list[list[float]] | None = None,
    ) -> None:
        if homography is not None:
            self.homography: np.ndarray | None = np.asarray(homography, dtype=np.float64)
            self.pixels_per_meter = None
        else:
            if pixels_per_meter is None or pixels_per_meter <= 0:
                raise ValueError("pixels_per_meter must be positive when homography is None")
            self.homography = None
            self.pixels_per_meter = float(pixels_per_meter)

    def image_to_ground(self, pt: tuple[float, float]) -> tuple[float, float]:
        """Convert image pixel (x, y) to ground-plane meters (X, Y)."""
        if self.homography is not None:
            src = np.array([[[pt[0], pt[1]]]], dtype=np.float64)
            dst = cv2.perspectiveTransform(src, self.homography)
            return (float(dst[0, 0, 0]), float(dst[0, 0, 1]))
        assert self.pixels_per_meter is not None
        return (pt[0] / self.pixels_per_meter, pt[1] / self.pixels_per_meter)

    @staticmethod
    def calibrate_from_car_length(pixel_length: float, known_length_m: float) -> float:
        """Compute pixels_per_meter from a known vehicle length (e.g., VS13 manufacturer specs)."""
        if pixel_length <= 0 or known_length_m <= 0:
            raise ValueError("pixel_length and known_length_m must be positive")
        return float(pixel_length / known_length_m)
