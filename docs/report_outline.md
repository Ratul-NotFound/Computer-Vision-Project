# IEEE Report Outline (C12 — 6–8 Pages)

1. **Title & Author:** Mixed-Traffic Analytics: Vehicle Detection, Counting, and Speed Estimation — Mahmud Hasan (`0242310005101298`), Section 64_D, DIU.
2. **Problem & Industry Context:** Dhaka mixed traffic (rickshaws, CNGs, human haulers, buses), heavy occlusion, why COCO detectors fail.
3. **Related Work (`>= 5` references):** YOLO family, SORT/ByteTrack, Dhaka-AI, UA-DETRAC, VS13 speed estimation.
4. **Datasets & Protocol (`C2`, `C4`):**
   - Dhaka-AI (`80/10/10` stratified split, SHA-256 hashes committed).
   - UA-DETRAC (`>= 10` official test sequences, ignore regions respected).
   - VS13 (author train/test split, unseen test vehicles).
5. **Method (`F1`–`F6`):**
   - Classical baseline: MOG2 + morphology + contours (`F1`, `C5`).
   - Deep detector: YOLO fine-tuned on Dhaka-AI (`F2`).
   - Tracker: Kalman/Hungarian SORT + majority-vote class (`F3`).
   - Virtual-line counter (`F4`) & geometric speed estimator (`F5`).
6. **Results (`A1`–`A5`, `C8`, `C9`):**
   - Dhaka-AI `mAP@0.5` & per-class AP (`A1`).
   - UA-DETRAC `MOTA`, `IDF1`, ID switches (`A2`) & counting accuracy (`A3`).
   - VS13 speed MAE (`A4`).
   - Latency mean/p95 over `>= 100` runs on Colab T4 & local i3 CPU (`A5`, `C9`).
7. **Ablations (`C6`):** MOG2 vs YOLO, majority-vote class on/off, speed smoothing window.
8. **Error Analysis (`C7`):** `>= 10` failure-case images grouped by cause (occlusion, ID switch, rare class, speed jitter) + proposed fix per group.
9. **Ethics, Licences & Limitations (`C14`):** Non-commercial licences, no redistributed dataset images, calibration assumptions.
