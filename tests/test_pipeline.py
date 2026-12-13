import cv2
import numpy as np
import pandas as pd
from pathlib import Path
from src.config import load_config
from src.pipeline import TrafficPipeline


def test_pipeline_processes_synthetic_video_and_writes_outputs(tmp_path: Path):
    video_path = tmp_path / "test.mp4"
    writer = cv2.VideoWriter(
        str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), 10.0, (320, 240)
    )
    for i in range(25):
        frame = np.zeros((240, 320, 3), dtype=np.uint8)
        if i >= 10:
            y = 40 + (i - 10) * 10
            frame[y : y + 30, 130:180] = 255
        writer.write(frame)
    writer.release()

    cfg = load_config("configs/default.yaml")
    cfg["counting_line"]["p1"] = [0, 120]
    cfg["counting_line"]["p2"] = [320, 120]
    cfg["detector"]["mog2_history"] = 8
    cfg["detector"]["mog2_min_area"] = 200
    cfg["tracker"]["min_hits"] = 1

    pipeline = TrafficPipeline(cfg, mode="mog2")
    out_dir = tmp_path / "out"
    result = pipeline.process_video(video_path, out_dir, write_video=True)

    assert (out_dir / "annotated.mp4").exists()
    assert (out_dir / "tracks.csv").exists()
    assert (out_dir / "counts_per_minute.png").exists()
    df = pd.read_csv(out_dir / "tracks.csv")
    assert list(df.columns) == [
        "track_id",
        "class",
        "direction",
        "crossing_time",
        "mean_speed",
    ]
    assert "counts" in result
