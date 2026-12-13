# AI-Usage Log (C13)

| Task / Component | Delegated to AI / Agent | What Failed or Needed Correction | Verified / Changed by Team |
| :--- | :--- | :--- | :--- |
| Project scaffolding & config loader | Generated `src/config.py`, `configs/default.yaml`, `pyproject.toml` | Initial `pytest` failed to import `src` without `pyproject.toml` `pythonpath` | Added `pyproject.toml`; verified `pytest tests/test_config.py -v` (2 passed) |
| Stratified splits & SHA-256 manifest | Generated `src/data/splits.py`, `scripts/prepare_data.py` | `.gitignore` `data/` initially ignored `src/data/` | Fixed `.gitignore` to `/data/`; verified `pytest tests/test_splits.py -v` (2 passed) |
| Classical MOG2 baseline & YOLO wrapper | Generated `src/detectors/classical_mog2.py`, `yolo_detector.py` | — | Verified `pytest tests/test_classical_mog2.py tests/test_yolo_detector.py -v` |
| SORT tracker, line counter, speed estimator | Generated `src/tracking/`, `src/counting/`, `src/speed/` | — | Verified `pytest tests/test_tracker.py tests/test_line_counter.py tests/test_speed.py -v` |
| Pipeline, CLI, & Streamlit demo | Generated `src/pipeline.py`, `scripts/demo_cli.py`, `app.py` | `scripts/demo_cli.py` failed with `ModuleNotFoundError: src` when run directly | Added repo-root `sys.path` guard to all `scripts/*.py`; verified full `pytest -v` suite |
| Dhaka-AI Colab training & cleanup | Ran `colab_train_dhaka_ai.ipynb` on T4 GPU via browser agent | `231.xml` was YOLO-format text; `Pias (359/360).xml` had `0x0` size | Quarantined `231.xml`; fixed dimensions from images; verified `mAP@0.5 = 0.444` on test split & `103.37 FPS` on T4 |
