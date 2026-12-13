"""Multi-object tracking evaluation metrics (MOTA, IDF1, ID switches) for UA-DETRAC (A2)."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.optimize import linear_sum_assignment

from src.tracking.tracker import _iou_matrix

Box = tuple[float, float, float, float]


def compute_mot_metrics(
    gt_frames: dict[int, list[tuple[int, Box]]],
    pred_frames: dict[int, list[tuple[int, Box]]],
    iou_threshold: float = 0.5,
) -> dict[str, float | int]:
    """Compute MOTA, IDF1, and ID switches across frame-indexed GT and predicted tracks."""
    total_gt = 0
    tp = 0
    fp = 0
    fn = 0
    id_switches = 0

    last_match: dict[int, int] = {}
    gt_counts: dict[int, int] = defaultdict(int)
    pred_counts: dict[int, int] = defaultdict(int)
    pair_matches: dict[tuple[int, int], int] = defaultdict(int)

    all_frames = sorted(set(gt_frames.keys()) | set(pred_frames.keys()))
    for f_idx in all_frames:
        gts = gt_frames.get(f_idx, [])
        preds = pred_frames.get(f_idx, [])
        total_gt += len(gts)
        for gid, _ in gts:
            gt_counts[gid] += 1
        for pid, _ in preds:
            pred_counts[pid] += 1

        if not gts or not preds:
            fn += len(gts)
            fp += len(preds)
            continue

        iou_mat = _iou_matrix([b for _, b in gts], [b for _, b in preds])
        row_ind, col_ind = linear_sum_assignment(-iou_mat)

        matched_g: set[int] = set()
        matched_p: set[int] = set()
        for r, c in zip(row_ind, col_ind):
            if iou_mat[r, c] >= iou_threshold:
                gid = gts[r][0]
                pid = preds[c][0]
                matched_g.add(r)
                matched_p.add(c)
                tp += 1
                pair_matches[(gid, pid)] += 1
                if gid in last_match and last_match[gid] != pid:
                    id_switches += 1
                last_match[gid] = pid

        fn += len(gts) - len(matched_g)
        fp += len(preds) - len(matched_p)

    mota = 1.0 - ((fn + fp + id_switches) / total_gt) if total_gt > 0 else 0.0

    # Global ID assignment for IDF1
    gt_ids = sorted(gt_counts.keys())
    pred_ids = sorted(pred_counts.keys())
    idtp = 0
    if gt_ids and pred_ids:
        cost = np.zeros((len(gt_ids), len(pred_ids)), dtype=float)
        for i, gid in enumerate(gt_ids):
            for j, pid in enumerate(pred_ids):
                cost[i, j] = pair_matches.get((gid, pid), 0)
        r_ind, c_ind = linear_sum_assignment(-cost)
        idtp = int(sum(cost[r, c] for r, c in zip(r_ind, c_ind)))

    total_gt_id = sum(gt_counts.values())
    total_pred_id = sum(pred_counts.values())
    idf1 = (2.0 * idtp) / (total_gt_id + total_pred_id) if (total_gt_id + total_pred_id) > 0 else 0.0

    return {
        "MOTA": float(mota),
        "IDF1": float(idf1),
        "id_switches": int(id_switches),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
    }
