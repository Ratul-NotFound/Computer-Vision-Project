from pathlib import Path
import pytest
from src.config import load_config, set_global_seed


def test_load_config_validates_required_keys(tmp_path: Path):
    bad_cfg = tmp_path / "bad.yaml"
    bad_cfg.write_text("seed: 42\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Missing required config section"):
        load_config(bad_cfg)


def test_load_default_config_succeeds():
    cfg = load_config("configs/default.yaml")
    assert cfg["seed"] == 42
    assert "counting_line" in cfg
    assert "calibration" in cfg
    set_global_seed(cfg["seed"])
