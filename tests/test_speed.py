import pytest
from src.tracking.tracker import Track
from src.speed.calibrator import CameraCalibrator
from src.speed.speed_estimator import SpeedEstimator


def test_speed_estimator_computes_expected_kmh():
    cal = CameraCalibrator(pixels_per_meter=10.0)
    est = SpeedEstimator(cal, smoothing_window=3, min_track_frames=2)
    # 10 px per 0.1 s = 100 px/s = 10 m/s = 36 km/h
    speeds = {}
    for i in range(5):
        speeds = est.update(
            [Track(1, (10 + i * 10, 50, 50 + i * 10, 100), "car", i + 1, 0)],
            timestamp_s=i * 0.1,
        )
    assert speeds[1] == pytest.approx(36.0, abs=0.5)
    assert est.mean_speed(1) == pytest.approx(36.0, abs=0.5)


def test_speed_estimator_handles_zero_dt_and_short_tracks():
    cal = CameraCalibrator(pixels_per_meter=10.0)
    est = SpeedEstimator(cal, smoothing_window=3, min_track_frames=3)
    s0 = est.update([Track(1, (10, 50, 50, 100), "car", 1, 0)], timestamp_s=0.0)
    s1 = est.update([Track(1, (20, 50, 60, 100), "car", 2, 0)], timestamp_s=0.0)
    assert s0 == {}
    assert s1 == {}
    assert est.mean_speed(1) is None


def test_calibrator_from_car_length():
    ppm = CameraCalibrator.calibrate_from_car_length(pixel_length=90.0, known_length_m=4.5)
    assert ppm == pytest.approx(20.0)
