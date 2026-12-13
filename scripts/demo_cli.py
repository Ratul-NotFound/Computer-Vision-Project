"""CLI demo supporting live viva line/calibration overrides (C11)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.pipeline import TrafficPipeline


def _parse_line(line_str: str) -> tuple[list[int], list[int]]:
    parts = [int(v.strip()) for v in line_str.split(",")]
    if len(parts) != 4:
        raise ValueError("--line must be 'x1,y1,x2,y2'")
    return [parts[0], parts[1]], [parts[2], parts[3]]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run CSE437 Project 2 CLI demo.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--video", type=Path, required=True, help="Input video path.")
    parser.add_argument("--mode", choices=["yolo", "mog2"], default="yolo")
    parser.add_argument("--line", help="Optional virtual line override 'x1,y1,x2,y2' for live viva.")
    parser.add_argument("--pixels-per-meter", type=float, help="Optional calibration override.")
    parser.add_argument("--out-dir", type=Path, default=Path("runs/demo"))
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.line:
        p1, p2 = _parse_line(args.line)
        cfg["counting_line"]["p1"] = p1
        cfg["counting_line"]["p2"] = p2
    if args.pixels_per_meter is not None:
        cfg["calibration"]["pixels_per_meter"] = args.pixels_per_meter

    pipeline = TrafficPipeline(cfg, mode=args.mode)
    summary = pipeline.process_video(args.video, args.out_dir, write_video=True)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
