"""Benchmark mean and 95th-percentile frame latency over >= 100 runs after warm-up (C9, A5)."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from src.config import load_config
from src.pipeline import TrafficPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark pipeline latency (C9, A5).")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--mode", choices=["yolo", "mog2"], default="mog2")
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=540)
    args = parser.parse_args()

    cfg = load_config(args.config)
    pipe = TrafficPipeline(cfg, mode=args.mode)
    frame = np.random.randint(0, 255, (args.height, args.width, 3), dtype=np.uint8)

    for _ in range(args.warmup):
        dets = pipe.detector.detect(frame)
        trks = pipe.tracker.update(dets)
        pipe.counter.update(trks, frame_idx=0, timestamp_s=0.0)
        pipe.speed_estimator.update(trks, timestamp_s=0.0)

    latencies_ms: list[float] = []
    for idx in range(args.runs):
        t0 = time.perf_counter()
        dets = pipe.detector.detect(frame)
        trks = pipe.tracker.update(dets)
        pipe.counter.update(trks, frame_idx=idx, timestamp_s=idx * 0.04)
        pipe.speed_estimator.update(trks, timestamp_s=idx * 0.04)
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)

    arr = np.asarray(latencies_ms, dtype=float)
    mean_ms = float(np.mean(arr))
    p95_ms = float(np.percentile(arr, 95))
    mean_fps = 1000.0 / mean_ms if mean_ms > 0 else 0.0
    print(f"Mode={args.mode} | Runs={args.runs} | Mean={mean_ms:.2f} ms | P95={p95_ms:.2f} ms | FPS={mean_fps:.2f}")


if __name__ == "__main__":
    main()
