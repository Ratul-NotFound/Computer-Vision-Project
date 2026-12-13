import numpy as np
from src.detectors.classical_mog2 import MOG2Detector


def test_mog2_detects_moving_rectangle():
    det = MOG2Detector(history=10, var_threshold=16.0, min_area=200, kernel_size=3)
    bg = np.zeros((240, 320, 3), dtype=np.uint8)
    for _ in range(10):
        det.detect(bg)
    frame = bg.copy()
    frame[100:140, 120:170] = 255
    results = det.detect(frame)
    assert len(results) == 1
    x1, y1, x2, y2 = results[0].bbox
    assert 115 <= x1 <= 125 and 165 <= x2 <= 175
    assert results[0].class_name == "vehicle"


def test_mog2_respects_ignore_regions():
    det = MOG2Detector(history=10, var_threshold=16.0, min_area=200, kernel_size=3)
    bg = np.zeros((240, 320, 3), dtype=np.uint8)
    for _ in range(10):
        det.detect(bg)
    frame = bg.copy()
    frame[10:50, 10:60] = 255
    results = det.detect(frame, ignore_regions=[(0, 0, 80, 80)])
    assert results == []
