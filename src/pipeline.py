"""End-to-end mixed-traffic analytics pipeline (F1-F6)."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.counting.line_counter import LineCounter
from src.detectors.classical_mog2 import MOG2Detector
from src.detectors.yolo_detector import YOLODetector
from src.speed.calibrator import CameraCalibrator
from src.speed.speed_estimator import SpeedEstimator
from src.tracking.tracker import SortTracker


class TrafficPipeline:
    """Runs detection -> tracking -> counting -> speed estimation on a video."""

    def __init__(self, cfg: dict[str, Any], mode: str = "yolo") -> None:
        self.cfg = cfg
        self.mode = mode
        det_cfg = cfg["detector"]

        if mode == "mog2":
            self.detector: MOG2Detector | YOLODetector = MOG2Detector(
                history=det_cfg.get("mog2_history", 500),
                var_threshold=det_cfg.get("mog2_var_threshold", 16.0),
                min_area=det_cfg.get("mog2_min_area", 400),
                kernel_size=det_cfg.get("mog2_kernel_size", 5),
            )
        elif mode == "yolo":
            self.detector = YOLODetector(
                weights_path=cfg["paths"]["weights_path"],
                conf_threshold=det_cfg.get("conf_threshold", 0.25),
                iou_threshold=det_cfg.get("iou_threshold", 0.45),
                device=det_cfg.get("device", "cpu"),
            )
        else:
            raise ValueError(f"Unsupported pipeline mode: {mode}")

        trk_cfg = cfg["tracker"]
        self.tracker = SortTracker(
            max_age=trk_cfg.get("max_age", 15),
            min_hits=trk_cfg.get("min_hits", 3),
            iou_threshold=trk_cfg.get("iou_threshold", 0.3),
        )

        line_cfg = cfg["counting_line"]
        self.counter = LineCounter(
            p1=tuple(line_cfg["p1"]),
            p2=tuple(line_cfg["p2"]),
            direction_labels=tuple(line_cfg.get("direction_labels", ["in", "out"])),
        )

        cal_cfg = cfg["calibration"]
        self.calibrator = CameraCalibrator(
            pixels_per_meter=cal_cfg.get("pixels_per_meter", 12.0),
            homography=cal_cfg.get("homography"),
        )
        spd_cfg = cfg.get("speed", {})
        self.speed_estimator = SpeedEstimator(
            calibrator=self.calibrator,
            smoothing_window=spd_cfg.get("smoothing_window", 5),
            min_track_frames=spd_cfg.get("min_track_frames", 3),
        )

    def process_video(
        self,
        video_path: str | Path,
        out_dir: str | Path,
        write_video: bool = True,
        ignore_regions: list[tuple[int, int, int, int]] | None = None,
    ) -> dict[str, Any]:
        """Process a video file and emit annotated.mp4, tracks.csv, and counts_per_minute.png."""
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise FileNotFoundError(f"Could not open video: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or self.cfg["calibration"].get("fps", 25.0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        out_path = Path(out_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        writer = None
        if write_video:
            writer = cv2.VideoWriter(
                str(out_path / "annotated.mp4"),
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (width, height),
            )

        frame_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            timestamp_s = frame_idx / fps
            detections = self.detector.detect(frame, ignore_regions=ignore_regions)
            tracks = self.tracker.update(detections)
            self.counter.update(tracks, frame_idx=frame_idx, timestamp_s=timestamp_s)
            speeds = self.speed_estimator.update(tracks, timestamp_s=timestamp_s)

            if writer is not None:
                vis = self._draw_overlays(frame.copy(), tracks, speeds)
                writer.write(vis)
            frame_idx += 1

        cap.release()
        if writer is not None:
            writer.release()

        rows = []
        for ev in self.counter.events:
            mean_spd = self.speed_estimator.mean_speed(ev.track_id)
            rows.append(
                {
                    "track_id": ev.track_id,
                    "class": ev.class_name,
                    "direction": ev.direction,
                    "crossing_time": round(ev.timestamp_s, 3),
                    "mean_speed": round(mean_spd, 2) if mean_spd is not None else None,
                }
            )

        df = pd.DataFrame(
            rows,
            columns=["track_id", "class", "direction", "crossing_time", "mean_speed"],
        )
        df.to_csv(out_path / "tracks.csv", index=False)
        self._save_count_chart(out_path / "counts_per_minute.png")

        return {
            "frames": frame_idx,
            "fps": fps,
            "counts": self.counter.summary(),
            "events": len(self.counter.events),
        }

    def _draw_overlays(
        self,
        frame: Any,
        tracks: list[Any],
        speeds: dict[int, float],
    ) -> Any:
        p1 = tuple(int(v) for v in self.counter.p1)
        p2 = tuple(int(v) for v in self.counter.p2)
        cv2.line(frame, p1, p2, (0, 255, 255), 2)

        for trk in tracks:
            x1, y1, x2, y2 = [int(v) for v in trk.bbox]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
            spd_txt = f" {speeds[trk.track_id]:.1f}km/h" if trk.track_id in speeds else ""
            label = f"#{trk.track_id} {trk.class_name}{spd_txt}"
            cv2.putText(
                frame,
                label,
                (x1, max(15, y1 - 6)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
            )
        return frame

    def _save_count_chart(self, chart_path: Path) -> None:
        per_min: dict[int, int] = defaultdict(int)
        for ev in self.counter.events:
            per_min[int(ev.timestamp_s // 60)] += 1

        minutes = sorted(per_min.keys()) if per_min else [0]
        counts = [per_min.get(m, 0) for m in minutes]

        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.bar([str(m) for m in minutes], counts, color="#2563eb")
        ax.set_xlabel("Minute")
        ax.set_ylabel("Vehicle Count")
        ax.set_title("Per-Minute Vehicle Count")
        fig.tight_layout()
        fig.savefig(chart_path, dpi=120)
        plt.close(fig)
