from src.tracking.tracker import Track
from src.counting.line_counter import LineCounter


def test_line_counter_counts_once_and_detects_direction():
    counter = LineCounter(p1=(0, 100), p2=(300, 100), direction_labels=("down", "up"))
    ev0 = counter.update([Track(1, (100, 50, 140, 80), "car", 1, 0)], frame_idx=0, timestamp_s=0.0)
    ev1 = counter.update([Track(1, (100, 90, 140, 120), "car", 2, 0)], frame_idx=1, timestamp_s=0.04)
    # Oscillates back above line -> must NOT double-count track 1
    ev2 = counter.update([Track(1, (100, 50, 140, 80), "car", 3, 0)], frame_idx=2, timestamp_s=0.08)
    assert ev0 == []
    assert len(ev1) == 1
    assert ev1[0].direction == "down"
    assert ev1[0].class_name == "car"
    assert ev2 == []
    assert counter.summary() == {"car": {"down": 1, "up": 0}}
