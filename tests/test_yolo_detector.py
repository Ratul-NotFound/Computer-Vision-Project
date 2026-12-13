from src.detectors import Detection, filter_ignore_regions
from src.detectors.yolo_detector import YOLODetector


def test_filter_ignore_regions_removes_overlapping_boxes():
    dets = [
        Detection(bbox=(10, 10, 50, 50), score=0.9, class_id=0, class_name="car"),
        Detection(bbox=(200, 200, 250, 250), score=0.8, class_id=1, class_name="bus"),
    ]
    kept = filter_ignore_regions(dets, ignore_regions=[(0, 0, 100, 100)])
    assert len(kept) == 1
    assert kept[0].class_name == "bus"


def test_yolo_detector_parses_mocked_results():
    class _FakeBoxes:
        xyxy = [[10.0, 20.0, 50.0, 60.0]]
        conf = [0.88]
        cls = [2]

    class _FakeResult:
        boxes = _FakeBoxes()
        names = {2: "rickshaw"}

    class _FakeModel:
        def predict(self, frame, conf=0.25, iou=0.45, device="cpu", verbose=False):
            return [_FakeResult()]

    det = YOLODetector(weights_path="unused.pt", model=_FakeModel())
    out = det.detect(frame=None)  # type: ignore[arg-type]
    assert len(out) == 1
    assert out[0].class_name == "rickshaw"
    assert out[0].score == 0.88
