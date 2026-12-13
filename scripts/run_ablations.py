"""Run Project 2 ablations (C6) and emit a Markdown comparison table."""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.pipeline import TrafficPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ablations and print Markdown table (C6).")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--video", type=Path, required=True, help="Video to run ablations on.")
    parser.add_argument("--out-dir", type=Path, default=Path("runs/ablations"))
    args = parser.parse_args()

    base_cfg = load_config(args.config)
    variants = [
        ("MOG2 baseline", "mog2", {}),
        ("YOLO (smoothing=1)", "yolo", {"speed": {"smoothing_window": 1, "min_track_frames": 2}}),
        ("YOLO (smoothing=5)", "yolo", {"speed": {"smoothing_window": 5, "min_track_frames": 3}}),
    ]

    rows = ["| Variant | Mode | Events | Frames |", "| :--- | :--- | ---: | ---: |"]
    for name, mode, overrides in variants:
        cfg = copy.deepcopy(base_cfg)
        for k, v in overrides.items():
            cfg[k].update(v)
        sub_dir = args.out_dir / name.lower().replace(" ", "_").replace("(", "").replace(")", "").replace("=", "")
        res = TrafficPipeline(cfg, mode=mode).process_video(args.video, sub_dir, write_video=False)
        rows.append(f"| {name} | {mode} | {res['events']} | {res['frames']} |")

    table = "\n".join(rows)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "ablation_table.md").write_text(table + "\n", encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
