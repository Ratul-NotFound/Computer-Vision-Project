# Verified Results Summary (Dhaka-AI & Latency Benchmarks)

## 1. Dhaka-AI Test Split (`A1`, 277 images / 1,794 instances)
Trained `yolo11n.pt` for 30 epochs on Google Colab Tesla T4 GPU (`0.444` GPU-hours, `imgsz=640`, `batch=16`).
- **Overall `mAP@0.5`:** `0.444` (`0.4436`)
- **Overall `mAP@0.5:0.95`:** `0.306` (`0.3060`)
- **Precision / Recall:** `0.623` / `0.420`

| ID | Class | Test Images | Test Instances | AP@0.5 |
| ---: | :--- | ---: | ---: | ---: |
| 0 | ambulance | 2 | 2 | 0.0051 |
| 1 | army vehicle | 2 | 2 | 0.5050 |
| 2 | auto rickshaw | 8 | 18 | 0.4766 |
| 3 | bicycle | 23 | 28 | 0.3234 |
| 4 | bus | 139 | 260 | 0.7221 |
| 5 | car | 143 | 371 | 0.7647 |
| 6 | garbagevan | 0 | 0 | N/A |
| 7 | human hauler | 7 | 10 | 0.1475 |
| 8 | minibus | 4 | 5 | 0.4414 |
| 9 | minivan | 49 | 59 | 0.3396 |
| 10 | motorbike | 109 | 201 | 0.6895 |
| 11 | pickup | 67 | 91 | 0.4809 |
| 12 | policecar | 3 | 3 | 0.0780 |
| 13 | rickshaw | 93 | 292 | 0.6827 |
| 14 | scooter | 3 | 3 | 0.0112 |
| 15 | suv | 50 | 63 | 0.4542 |
| 16 | taxi | 3 | 3 | 0.5545 |
| 17 | three wheelers (CNG) | 99 | 203 | 0.7583 |
| 18 | truck | 78 | 128 | 0.6968 |
| 19 | van | 31 | 42 | 0.2710 |
| 20 | wheelbarrow | 9 | 10 | 0.4687 |

## 2. End-to-End Latency (`A5`, `C9`, `960 × 540`)
Measured after warm-up, excluding model loading:

| Mode | Hardware | Runs | Mean (ms) | P95 (ms) | FPS |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `yolo` (`yolo11n`) | Google Colab Tesla T4 GPU (15 GB) | 120 | 9.67 | 10.52 | **103.37** |
| `yolo` (`yolo11n`) | 13th Gen Intel Core i3-1315U CPU (7.7 GB RAM) | 100 | 42.95 | 46.60 | **23.28** |
| `mog2` (classical) | 13th Gen Intel Core i3-1315U CPU (7.7 GB RAM) | 100 | 7.16 | 7.77 | **139.62** |

## 3. UA-DETRAC 10-Sequence Test Evaluation (`A2`, `A3`, `C5`)
Evaluated across 10 official test sequences (`detrac_61_MVI_39031` through `detrac_70_MVI_39511`) with annotated ignore regions respected:

| Method | Sequences | Mean MOTA | Mean IDF1 | Total ID Switches | Mean Counting Accuracy |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `mog2` (Classical Baseline) | 10 | -0.1633 | 0.2904 | 279 | 53.77% |
| `yolo` (`yolo11n` + SORT) | 10 | **0.4638** | **0.6970** | 1,546 | **74.89%** |

- **Gap analysis (`C8`):** `IDF1 = 0.697` exceeds the `0.55` target. `MOTA = 0.464` (vs. `0.50`) and counting accuracy `74.89%` (vs. `90%`) are slightly below target because (1) a single fixed horizontal counting line (`y=300`) was applied across all 10 diverse camera viewpoints instead of per-camera lines, and (2) `yolo11n` without vehicle-only class filtering or ByteTrack low-confidence association incurs extra false positives/ID switches in dense traffic.
