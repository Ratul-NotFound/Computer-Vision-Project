"""Config-driven virtual line counter with per-class/direction counts (F4, A3)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from src.tracking.tracker import Track


@dataclass
class CrossingEvent:
    """Recorded virtual-line crossing event for a single track."""

    track_id: int
    class_name: str
    direction: str
    frame_idx: int
    timestamp_s: float


def _ccw(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _segments_intersect(
    a1: tuple[float, float],
    a2: tuple[float, float],
    b1: tuple[float, float],
    b2: tuple[float, float],
) -> bool:
    d1 = _ccw(b1, b2, a1)
    d2 = _ccw(b1, b2, a2)
    d3 = _ccw(a1, a2, b1)
    d4 = _ccw(a1, a2, b2)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


class LineCounter:
    """Counts tracked vehicles crossing a virtual line segment once per track."""

    def __init__(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        direction_labels: tuple[str, str] = ("in", "out"),
    ) -> None:
        self.p1 = (float(p1[0]), float(p1[1]))
        self.p2 = (float(p2[0]), float(p2[1]))
        self.direction_labels = direction_labels
        self._prev_pts: dict[int, tuple[float, float]] = {}
        self._counted_ids: set[int] = set()
        self._counts: dict[str, dict[str, int]] = defaultdict(
            lambda: {direction_labels[0]: 0, direction_labels[1]: 0}
        )
        self.events: list[CrossingEvent] = []

    def update(
        self,
        tracks: list[Track],
        frame_idx: int,
        timestamp_s: float,
    ) -> list[CrossingEvent]:
        """Update track positions and return new crossing events on this frame."""
        new_events: list[CrossingEvent] = []
        for trk in tracks:
            x1, _, x2, y2 = trk.bbox
            curr_pt = (0.5 * (x1 + x2), float(y2))
            prev_pt = self._prev_pts.get(trk.track_id)
            self._prev_pts[trk.track_id] = curr_pt

            if prev_pt is None or trk.track_id in self._counted_ids:
                continue

            if _segments_intersect(prev_pt, curr_pt, self.p1, self.p2):
                side = _ccw(self.p1, self.p2, curr_pt)
                direction = (
                    self.direction_labels[0] if side >= 0 else self.direction_labels[1]
                )
                self._counted_ids.add(trk.track_id)
                self._counts[trk.class_name][direction] += 1
                ev = CrossingEvent(
                    track_id=trk.track_id,
                    class_name=trk.class_name,
                    direction=direction,
                    frame_idx=frame_idx,
                    timestamp_s=timestamp_s,
                )
                self.events.append(ev)
                new_events.append(ev)

        return new_events

    def summary(self) -> dict[str, dict[str, int]]:
        """Return nested dict of {class_name: {direction: count}}."""
        return {cls: dict(dirs) for cls, dirs in self._counts.items()}
