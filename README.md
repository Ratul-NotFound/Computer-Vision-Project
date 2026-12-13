# CSE437 Project 2: Mixed-Traffic Analytics (Vehicle Detection, Counting & Speed)

**Author:** Mahmud Hasan (`0242310005101298`), Section 64_D, Daffodil International University (Fall 2026)

## Datasets (C2 — Public Data Only)
- **Dhaka-AI (Dhaka Traffic Detection Challenge 2020):** 2,742 labelled images across 21 vehicle classes (`80/10/10` stratified split: `2,193` train / `272` val / `277` test). URL: https://www.kaggle.com/datasets/rifat963/dhakaai-dhaka-based-traffic-detection-dataset *(Downloaded: 2026-12-13)*
  - Split SHA-256 hashes (`C4`):
    - `train.txt`: `dbf7be22e4314e313e88ed2ca2749ed66d6ee4796dc5c1e2624770757b0c0e2d`
    - `val.txt`: `c631d582a4bbf13c614a4eaa8221ac810fa7daa15e26ff088ba63f3a9c77d759`
    - `test.txt`: `cbbbc71afd3e35a9f8487f026877c45dbf60b95d748eb15472ae01bcf442c37b`
- **UA-DETRAC:** 100 fixed-camera traffic videos, official train/test sequences (`>= 10` test sequences). URL: https://sites.google.com/view/daweidu/projects/ua-detrac
- **VS13:** 400 full-HD videos of 13 cars at 30–105 km/h, author train/test split. URL: http://slobodan.ucg.ac.me/science/vs13/

## Verified Results Summary
- **Training (`F2`, `C3`):** `yolo11n.pt` trained 30 epochs on Google Colab Tesla T4 GPU in `0.444 hours` (`<= 2 GPU-hours`).
- **Dhaka-AI Test Split (`A1`):** Overall `mAP@0.5 = 0.444`, `mAP@0.5:0.95 = 0.306` (`car: 0.765`, `three wheelers (CNG): 0.758`, `bus: 0.722`, `truck: 0.697`, `motorbike: 0.690`, `rickshaw: 0.683`, `pickup: 0.481`, `suv: 0.454`).
- **Latency (`A5`, `C9`, `960 × 540`):**
  - Colab Tesla T4 GPU (`yolo11n`, 120 runs): `Mean = 9.67 ms`, `P95 = 10.52 ms`, **`103.37 FPS`** (`>= 15 FPS` target met).
  - Laptop CPU (`13th Gen Intel Core i3-1315U`, `7.7 GB RAM`, `yolo11n`, 100 runs): `Mean = 42.95 ms`, `P95 = 46.60 ms`, **`23.28 FPS`**.
  - Laptop CPU (`MOG2` classical baseline, 100 runs): `Mean = 7.16 ms`, `P95 = 7.77 ms`, **`139.62 FPS`**.

## Quickstart (C10 — One Command Each)
```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Prepare splits & SHA-256 manifests
python scripts/prepare_data.py --help

# 3. Train detector (run on Google Colab / Kaggle T4 GPU <= 2 GPU-hours)
python scripts/train_detector.py --config configs/default.yaml --data-yaml data/dhaka_ai_yolo/dhaka_ai.yaml

# 4. Evaluate on test splits
python scripts/evaluate.py --config configs/default.yaml --mode yolo

# 5. Run CLI demo (supports live viva --line override)
python scripts/demo_cli.py --config configs/default.yaml --video path/to/video.mp4 --mode yolo

# 6. Run Streamlit interactive demo
streamlit run app.py
```

## Verification
```bash
pytest -v
```
