"""Train YOLO detector on Dhaka-AI 21 vehicle classes (F2, A1, C3 <= 2 GPU-hours)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config, set_global_seed
from src.data.splits import verify_split_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLO detector on Dhaka-AI.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--data-yaml", required=True, help="Ultralytics dataset YAML.")
    parser.add_argument("--manifest", type=Path, help="Optional split_hashes.json to verify first.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    set_global_seed(cfg["seed"])

    if args.manifest and not verify_split_manifest(args.manifest):
        raise RuntimeError(f"Split manifest verification failed: {args.manifest}")

    from ultralytics import YOLO

    det_cfg = cfg["detector"]
    model = YOLO(det_cfg["model_name"])
    model.train(
        data=args.data_yaml,
        epochs=det_cfg["epochs"],
        imgsz=det_cfg["imgsz"],
        batch=det_cfg["batch"],
        device=det_cfg["device"],
        seed=cfg["seed"],
        project=cfg["paths"]["output_dir"],
        name="dhaka_ai_yolo",
    )


if __name__ == "__main__":
    main()
