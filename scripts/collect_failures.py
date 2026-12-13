"""Export >= 10 annotated failure frames grouped by cause for Error Analysis (C7)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cv2

from src.config import load_config
from src.pipeline import TrafficPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect failure-case frames grouped by cause (C7).")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--mode", choices=["yolo", "mog2"], default="mog2")
    parser.add_argument("--cause", default="occlusion", help="Failure cause folder name.")
    parser.add_argument("--max-frames", type=int, default=10)
    parser.add_argument("--out-dir", type=Path, default=Path("runs/failures"))
    args = parser.parse_args()

    cfg = load_config(args.config)
    pipe = TrafficPipeline(cfg, mode=args.mode)
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {args.video}")

    cause_dir = args.out_dir / args.cause
    cause_dir.mkdir(parents=True, exist_ok=True)

    saved = 0
    frame_idx = 0
    while saved < args.max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        dets = pipe.detector.detect(frame)
        trks = pipe.tracker.update(dets)
        if not dets or len(trks) < len(dets):
            vis = pipe._draw_overlays(frame.copy(), trks, {})
            cv2.imwrite(str(cause_dir / f"frame_{frame_idx:05d}.png"), vis)
            saved += 1
        frame_idx += 1

    cap.release()
    print(f"Saved {saved} failure candidate frames to {cause_dir}")


if __name__ == "__main__":
    main()
