"""YOLO-family detector wrapper for Dhaka-AI and UA-DETRAC inference (F2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from src.detectors import Detection, filter_ignore_regions


class YOLODetector:
    """Wrapper around Ultralytics YOLO with lazy import and ignore-region filtering."""

    def __init__(
        self,
        weights_path: str | Path,
        conf_threshold: float = 0.25,
        iou_threshold: float = 0.45,
        device: str = "cpu",
        model: Any | None = None,
    ) -> None:
        self.weights_path = Path(weights_path)
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        if model is not None:
            self._model = model
        else:
            from ultralytics import YOLO

            self._model = YOLO(str(self.weights_path))

    def detect(
        self,
        frame: np.ndarray,
        ignore_regions: list[tuple[int, int, int, int]] | None = None,
    ) -> list[Detection]:
        """Run YOLO inference on a BGR frame and filter ignore regions."""
        results = self._model.predict(
            frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            device=self.device,
            verbose=False,
        )
        if not results:
            return []

        res = results[0]
        boxes = res.boxes
        if boxes is None or len(boxes.xyxy) == 0:
            return []

        names = getattr(res, "names", {})
        detections: list[Detection] = []
        for xyxy, conf, cls_id in zip(boxes.xyxy, boxes.conf, boxes.cls):
            x1, y1, x2, y2 = [float(v) for v in xyxy]
            cid = int(cls_id)
            cname = str(names.get(cid, cid))
            detections.append(
                Detection(
                    bbox=(x1, y1, x2, y2),
                    score=float(conf),
                    class_id=cid,
                    class_name=cname,
                )
            )
        return filter_ignore_regions(detections, ignore_regions)
