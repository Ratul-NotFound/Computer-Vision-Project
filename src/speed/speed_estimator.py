"""Smoothed ground-plane vehicle speed estimator in km/h (F5, A4)."""

from __future__ import annotations

import math
from collections import defaultdict, deque

from src.speed.calibrator import CameraCalibrator
from src.tracking.tracker import Track


class SpeedEstimator:
    """Estimates per-track speed (km/h) from smoothed ground-plane displacement."""

    def __init__(
        self,
        calibrator: CameraCalibrator,
        smoothing_window: int = 5,
        min_track_frames: int = 3,
    ) -> None:
        self.calibrator = calibrator
        self.smoothing_window = max(1, smoothing_window)
        self.min_track_frames = max(2, min_track_frames)
        self._last_state: dict[int, tuple[tuple[float, float], float]] = {}
        self._frame_counts: dict[int, int] = defaultdict(int)
        self._recent_speeds: dict[int, deque[float]] = defaultdict(
            lambda: deque(maxlen=self.smoothing_window)
        )
        self._all_speeds: dict[int, list[float]] = defaultdict(list)

    def update(self, tracks: list[Track], timestamp_s: float) -> dict[int, float]:
        """Update track positions and return smoothed speeds (km/h) for eligible tracks."""
        current_speeds: dict[int, float] = {}
        for trk in tracks:
            x1, _, x2, y2 = trk.bbox
            ground_pt = self.calibrator.image_to_ground((0.5 * (x1 + x2), float(y2)))
            self._frame_counts[trk.track_id] += 1

            prev = self._last_state.get(trk.track_id)
            self._last_state[trk.track_id] = (ground_pt, timestamp_s)
            if prev is None:
                continue

            prev_pt, prev_t = prev
            dt = timestamp_s - prev_t
            if dt <= 1e-6:
                continue

            dist_m = math.hypot(ground_pt[0] - prev_pt[0], ground_pt[1] - prev_pt[1])
            kmh = (dist_m / dt) * 3.6
            self._recent_speeds[trk.track_id].append(kmh)
            self._all_speeds[trk.track_id].append(kmh)

            if self._frame_counts[trk.track_id] >= self.min_track_frames:
                win = self._recent_speeds[trk.track_id]
                current_speeds[trk.track_id] = sum(win) / len(win)

        return current_speeds

    def mean_speed(self, track_id: int) -> float | None:
        """Return overall mean speed (km/h) for a track, or None if insufficient samples."""
        if self._frame_counts.get(track_id, 0) < self.min_track_frames:
            return None
        vals = self._all_speeds.get(track_id, [])
        if not vals:
            return None
        return float(sum(vals) / len(vals))
