"""SORT-style Kalman/Hungarian multi-object tracker with majority-vote class assignment (F3)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment

from src.detectors import Detection


@dataclass
class Track:
    """Tracked vehicle state returned per frame."""

    track_id: int
    bbox: tuple[float, float, float, float]
    class_name: str
    hits: int
    age: int


def _bbox_to_z(bbox: tuple[float, float, float, float]) -> np.ndarray:
    x1, y1, x2, y2 = bbox
    w = max(1.0, x2 - x1)
    h = max(1.0, y2 - y1)
    cx = x1 + 0.5 * w
    cy = y1 + 0.5 * h
    return np.array([cx, cy, w * h, w / h], dtype=float)


def _z_to_bbox(z: np.ndarray) -> tuple[float, float, float, float]:
    cx, cy, s, r = z[:4]
    s = max(1.0, s)
    r = max(0.1, r)
    w = np.sqrt(s * r)
    h = s / w
    return (float(cx - 0.5 * w), float(cy - 0.5 * h), float(cx + 0.5 * w), float(cy + 0.5 * h))


def _iou_matrix(
    boxes_a: list[tuple[float, float, float, float]],
    boxes_b: list[tuple[float, float, float, float]],
) -> np.ndarray:
    if not boxes_a or not boxes_b:
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=float)

    a = np.asarray(boxes_a, dtype=float)
    b = np.asarray(boxes_b, dtype=float)
    xx1 = np.maximum(a[:, 0:1], b[:, 0:1].T)
    yy1 = np.maximum(a[:, 1:2], b[:, 1:2].T)
    xx2 = np.minimum(a[:, 2:3], b[:, 2:3].T)
    yy2 = np.minimum(a[:, 3:4], b[:, 3:4].T)

    inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
    area_a = np.maximum(0.0, a[:, 2:3] - a[:, 0:1]) * np.maximum(0.0, a[:, 3:4] - a[:, 1:2])
    area_b = np.maximum(0.0, b[:, 2:3] - b[:, 0:1]) * np.maximum(0.0, b[:, 3:4] - b[:, 1:2])
    union = area_a + area_b.T - inter
    return np.where(union > 1e-6, inter / union, 0.0)


class _KalmanBoxTrack:
    """Internal constant-velocity Kalman filter for a single tracked bounding box."""

    def __init__(self, track_id: int, det: Detection) -> None:
        self.track_id = track_id
        self.x = np.zeros(7, dtype=float)
        self.x[:4] = _bbox_to_z(det.bbox)
        self.P = np.diag([10.0, 10.0, 10.0, 10.0, 1e4, 1e4, 1e4])
        self.F = np.eye(7, dtype=float)
        self.F[0, 4] = 1.0
        self.F[1, 5] = 1.0
        self.F[2, 6] = 1.0
        self.H = np.eye(4, 7, dtype=float)
        self.Q = np.diag([1.0, 1.0, 1.0, 1.0, 0.01, 0.01, 1e-4])
        self.R = np.diag([1.0, 1.0, 10.0, 10.0])

        self.hits = 1
        self.age = 0
        self.time_since_update = 0
        self.class_votes: Counter[str] = Counter([det.class_name])

    def predict(self) -> tuple[float, float, float, float]:
        if self.x[6] + self.x[2] <= 0:
            self.x[6] = 0.0
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        self.age += 1
        self.time_since_update += 1
        return _z_to_bbox(self.x)

    def update(self, det: Detection) -> None:
        z = _bbox_to_z(det.bbox)
        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(7) - K @ self.H) @ self.P
        self.hits += 1
        self.time_since_update = 0
        self.class_votes[det.class_name] += 1

    @property
    def majority_class(self) -> str:
        return self.class_votes.most_common(1)[0][0]


class SortTracker:
    """SORT tracker with IoU Hungarian association and majority-vote class labels."""

    def __init__(
        self,
        max_age: int = 15,
        min_hits: int = 3,
        iou_threshold: float = 0.3,
    ) -> None:
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self._tracks: list[_KalmanBoxTrack] = []
        self._next_id = 1

    def update(self, detections: list[Detection]) -> list[Track]:
        """Advance tracker one frame and return active confirmed tracks."""
        predicted_boxes = [t.predict() for t in self._tracks]
        det_boxes = [d.bbox for d in detections]

        matched_t: set[int] = set()
        matched_d: set[int] = set()

        if self._tracks and detections:
            iou_mat = _iou_matrix(predicted_boxes, det_boxes)
            row_ind, col_ind = linear_sum_assignment(-iou_mat)
            for r, c in zip(row_ind, col_ind):
                if iou_mat[r, c] >= self.iou_threshold:
                    self._tracks[r].update(detections[c])
                    matched_t.add(r)
                    matched_d.add(c)

        for idx, det in enumerate(detections):
            if idx not in matched_d:
                self._tracks.append(_KalmanBoxTrack(self._next_id, det))
                self._next_id += 1

        self._tracks = [t for t in self._tracks if t.time_since_update <= self.max_age]

        active: list[Track] = []
        for t in self._tracks:
            if t.time_since_update == 0 and t.hits >= self.min_hits:
                active.append(
                    Track(
                        track_id=t.track_id,
                        bbox=_z_to_bbox(t.x),
                        class_name=t.majority_class,
                        hits=t.hits,
                        age=t.age,
                    )
                )
        return active
