import pytest
from src.eval.mot_metrics import compute_mot_metrics


def test_compute_mot_metrics_perfect_and_id_switch():
    gt = {
        0: [(1, (0, 0, 50, 50))],
        1: [(1, (10, 0, 60, 50))],
    }
    pred_perfect = {
        0: [(10, (0, 0, 50, 50))],
        1: [(10, (10, 0, 60, 50))],
    }
    m1 = compute_mot_metrics(gt, pred_perfect, iou_threshold=0.5)
    assert m1["MOTA"] == pytest.approx(1.0)
    assert m1["IDF1"] == pytest.approx(1.0)
    assert m1["id_switches"] == 0

    pred_switch = {
        0: [(10, (0, 0, 50, 50))],
        1: [(11, (10, 0, 60, 50))],
    }
    m2 = compute_mot_metrics(gt, pred_switch, iou_threshold=0.5)
    assert m2["id_switches"] == 1
    assert m2["MOTA"] == pytest.approx(0.5)
