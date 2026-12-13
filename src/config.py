"""Configuration loading and deterministic seeding utilities."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any

import numpy as np
import yaml

REQUIRED_SECTIONS = ("seed", "paths", "detector", "tracker", "counting_line", "calibration")


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file and validate required sections."""
    cfg_path = Path(path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config file not found: {cfg_path}")

    with cfg_path.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    if not isinstance(cfg, dict):
        raise ValueError(f"Config must be a mapping, got {type(cfg).__name__}")

    for key in REQUIRED_SECTIONS:
        if key not in cfg:
            raise ValueError(f"Missing required config section: '{key}'")

    return cfg


def set_global_seed(seed: int) -> None:
    """Set deterministic seeds for Python random, NumPy, and PyTorch (if installed)."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass
