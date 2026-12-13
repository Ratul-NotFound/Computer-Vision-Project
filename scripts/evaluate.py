"""Evaluate detection (A1), tracking (A2), counting (A3), and speed MAE (A4)."""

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


def compute_counting_accuracy(predicted: int, true: int) -> float:
    """Compute A3 counting accuracy: 1 - |predicted - true| / true."""
    if true <= 0:
        return 1.0 if predicted == 0 else 0.0
    return max(0.0, 1.0 - abs(predicted - true) / float(true))


def compute_speed_mae(predicted_speeds: list[float], true_speeds: list[float]) -> float:
    """Compute A4 Mean Absolute Error (km/h)."""
    if not predicted_speeds or len(predicted_speeds) != len(true_speeds):
        raise ValueError("predicted_speeds and true_speeds must be non-empty and equal length")
    return sum(abs(p - t) for p, t in zip(predicted_speeds, true_speeds)) / len(true_speeds)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate CSE437 Project 2 pipeline.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--mode", choices=["yolo", "mog2"], default="yolo")
    parser.add_argument("--video", type=Path, help="Optional single video to evaluate.")
    parser.add_argument("--true-count", type=int, help="Optional ground-truth count for A3.")
    parser.add_argument("--out-dir", type=Path, default=Path("runs/eval"))
    args = parser.parse_args()

    cfg = load_config(args.config)
    results: dict = {"mode": args.mode}

    if args.video:
        pipe = TrafficPipeline(cfg, mode=args.mode)
        summary = pipe.process_video(args.video, args.out_dir, write_video=False)
        results["video_summary"] = summary
        if args.true_count is not None:
            results["counting_accuracy"] = compute_counting_accuracy(
                summary["events"], args.true_count
            )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "eval_results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
