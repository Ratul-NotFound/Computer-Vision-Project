# CSE437 Project 2: Mixed-Traffic Analytics (Vehicle Detection, Counting & Speed)

**Author:** Mahmud Hasan (`0242310005101298`), Section 64_D, Daffodil International University (Fall 2026)

## Datasets (C2 — Public Data Only)
- **Dhaka-AI (Dhaka Traffic Detection Challenge 2020):** ~3,000 labelled images, 21 vehicle classes (`80/10/10` stratified split). URL: https://www.kaggle.com/datasets/rifat963/dhakaai-dhaka-based-traffic-detection-dataset *(Version / Download date: record upon download)*
- **UA-DETRAC:** 100 fixed-camera traffic videos, official train/test sequences (`>= 10` test sequences). URL: https://sites.google.com/view/daweidu/projects/ua-detrac *(Version / Download date: record upon download)*
- **VS13:** 400 full-HD videos of 13 cars at 30–105 km/h, author train/test split. URL: http://slobodan.ucg.ac.me/science/vs13/ *(Version / Download date: record upon download)*

## Quickstart (C10 — One Command Each)
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Prepare splits & SHA-256 manifests
python scripts/prepare_data.py --help

# 3. Train detector (run on Google Colab / Kaggle T4 GPU <= 2 GPU-hours)
python scripts/train_detector.py --config configs/default.yaml

# 4. Evaluate on test splits
python scripts/evaluate.py --config configs/default.yaml --mode yolo

# 5. Run CLI demo (supports live viva --line override)
python scripts/demo_cli.py --config configs/default.yaml --video path/to/video.mp4 --mode mog2

# 6. Run Streamlit interactive demo
streamlit run app.py
```

## Verification
```bash
pytest -v
```
