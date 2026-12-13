from src.detectors import Detection
from src.tracking.tracker import SortTracker


def test_tracker_assigns_consistent_id_and_majority_class():
    tracker = SortTracker(max_age=5, min_hits=1, iou_threshold=0.3)
    t1 = tracker.update([Detection((100, 100, 160, 150), 0.9, 0, "car")])
    t2 = tracker.update([Detection((105, 100, 165, 150), 0.85, 0, "car")])
    t3 = tracker.update([Detection((110, 100, 170, 150), 0.7, 1, "bus")])
    assert len(t1) == 1 and len(t2) == 1 and len(t3) == 1
    assert t1[0].track_id == t2[0].track_id == t3[0].track_id
    assert t3[0].class_name == "car"  # majority vote: 2 car vs 1 bus


def test_tracker_handles_empty_detections():
    tracker = SortTracker(max_age=2, min_hits=1, iou_threshold=0.3)
    assert tracker.update([]) == []
    tracker.update([Detection((10, 10, 50, 50), 0.9, 0, "car")])
    # Missing for 3 frames (> max_age=2) -> pruned
    tracker.update([])
    tracker.update([])
    assert tracker.update([]) == []
