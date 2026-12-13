"""Evaluate UA-DETRAC (MOTA, IDF1, ID switches, counting accuracy) for MOG2 vs YOLO."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.counting.line_counter import LineCounter
from src.detectors.classical_mog2 import MOG2Detector
from src.detectors.yolo_detector import YOLODetector
from src.eval.mot_metrics import Box, compute_mot_metrics
from src.tracking.tracker import SortTracker, Track


def parse_ua_detrac_xml(
    xml_path: Path,
) -> tuple[list[tuple[int, int, int, int]], dict[int, list[tuple[int, Box]]]]:
    """Parse UA-DETRAC XML into ignore_regions and 0-indexed frame -> [(track_id, bbox)]."""
    root = ET.parse(xml_path).getroot()
    ignore_regions: list[tuple[int, int, int, int]] = []
    ign = root.find("ignored_region")
    if ign is not None:
        for box in ign.findall("box"):
            l = int(float(box.attrib["left"]))
            t = int(float(box.attrib["top"]))
            w = int(float(box.attrib["width"]))
            h = int(float(box.attrib["height"]))
            ignore_regions.append((l, t, l + w, t + h))

    gt_frames: dict[int, list[tuple[int, Box]]] = {}
    for frame_el in root.findall("frame"):
        f_idx = int(frame_el.attrib["num"]) - 1
        targets: list[tuple[int, Box]] = []
        tlist = frame_el.find("target_list")
        if tlist is not None:
            for tgt in tlist.findall("target"):
                tid = int(tgt.attrib["id"])
                box = tgt.find("box")
                if box is None:
                    continue
                l = float(box.attrib["left"])
                t = float(box.attrib["top"])
                w = float(box.attrib["width"])
                h = float(box.attrib["height"])
                targets.append((tid, (l, t, l + w, t + h)))
        gt_frames[f_idx] = targets
    return ignore_regions, gt_frames


def parse_ua_detrac_csv(
    csv_path: Path,
) -> tuple[list[tuple[int, int, int, int]], dict[int, list[tuple[int, Box]]]]:
    """Parse HuggingFace UA-DETRAC annotations.csv into ignore_regions and 0-indexed frame tracks."""
    ignore_set: set[tuple[int, int, int, int]] = set()
    gt_frames: dict[int, list[tuple[int, Box]]] = {}
    frame_map: dict[str, int] = {}

    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fname = row["filename"].strip()
            if fname not in frame_map:
                # Extract 1-based frame index from img00001.jpg -> 0-based
                digits = "".join(ch for ch in Path(fname).stem if ch.isdigit())
                frame_map[fname] = (int(digits) - 1) if digits else len(frame_map)
            f_idx = frame_map[fname]

            cls_name = row["class"].strip().lower()
            xmin = float(row["xmin"])
            ymin = float(row["ymin"])
            xmax = float(row["xmax"])
            ymax = float(row["ymax"])

            if cls_name == "ignored":
                ignore_set.add((int(xmin), int(ymin), int(xmax), int(ymax)))
            else:
                tid = int(float(row["target_id"]))
                gt_frames.setdefault(f_idx, []).append((tid, (xmin, ymin, xmax, ymax)))

    return sorted(ignore_set), gt_frames


def evaluate_sequence(
    seq_dir: Path,
    ann_path: Path,
    cfg: dict,
    mode: str = "yolo",
) -> dict[str, float | int]:
    """Run detector + tracker + virtual-line counter on one UA-DETRAC image sequence."""
    if ann_path.suffix.lower() == ".csv":
        ignore_regions, gt_frames = parse_ua_detrac_csv(ann_path)
    else:
        ignore_regions, gt_frames = parse_ua_detrac_xml(ann_path)
    det_cfg = cfg["detector"]
    if mode == "mog2":
        detector: MOG2Detector | YOLODetector = MOG2Detector(
            history=det_cfg.get("mog2_history", 500),
            var_threshold=det_cfg.get("mog2_var_threshold", 16.0),
            min_area=det_cfg.get("mog2_min_area", 400),
            kernel_size=det_cfg.get("mog2_kernel_size", 5),
        )
    else:
        detector = YOLODetector(
            weights_path=cfg["paths"]["weights_path"],
            conf_threshold=det_cfg.get("conf_threshold", 0.25),
            iou_threshold=det_cfg.get("iou_threshold", 0.45),
            device=det_cfg.get("device", "cpu"),
        )

    trk_cfg = cfg["tracker"]
    tracker = SortTracker(
        max_age=trk_cfg.get("max_age", 15),
        min_hits=trk_cfg.get("min_hits", 3),
        iou_threshold=trk_cfg.get("iou_threshold", 0.3),
    )

    line_cfg = cfg["counting_line"]
    pred_counter = LineCounter(tuple(line_cfg["p1"]), tuple(line_cfg["p2"]))
    gt_counter = LineCounter(tuple(line_cfg["p1"]), tuple(line_cfg["p2"]))

    pred_frames: dict[int, list[tuple[int, Box]]] = {}
    img_paths = sorted(seq_dir.glob("*.jpg"))
    for f_idx, img_path in enumerate(img_paths):
        frame = cv2.imread(str(img_path))
        if frame is None:
            continue
        dets = detector.detect(frame, ignore_regions=ignore_regions)
        tracks = tracker.update(dets)
        pred_frames[f_idx] = [(t.track_id, t.bbox) for t in tracks]
        pred_counter.update(tracks, frame_idx=f_idx, timestamp_s=f_idx / 25.0)

        gt_tracks = [Track(tid, box, "vehicle", 1, 0) for tid, box in gt_frames.get(f_idx, [])]
        gt_counter.update(gt_tracks, frame_idx=f_idx, timestamp_s=f_idx / 25.0)

    mot = compute_mot_metrics(gt_frames, pred_frames, iou_threshold=0.5)
    pred_cnt = len(pred_counter.events)
    gt_cnt = len(gt_counter.events)
    cnt_acc = 1.0 - abs(pred_cnt - gt_cnt) / float(gt_cnt) if gt_cnt > 0 else (1.0 if pred_cnt == 0 else 0.0)
    mot["pred_count"] = pred_cnt
    mot["gt_count"] = gt_cnt
    mot["counting_accuracy"] = max(0.0, float(cnt_acc))
    return mot


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate UA-DETRAC test sequences (A2, A3, C5).")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--images-root", type=Path, required=True)
    parser.add_argument("--xml-root", type=Path, help="Directory of XML annotations (if using XML).")
    parser.add_argument("--csv-layout", action="store_true", help="Use detrac_*/annotations.csv layout.")
    parser.add_argument("--mode", choices=["yolo", "mog2"], default="yolo")
    parser.add_argument("--max-sequences", type=int, default=10)
    parser.add_argument("--out", type=Path, default=Path("runs/ua_detrac_eval.json"))
    args = parser.parse_args()

    cfg = load_config(args.config)
    per_seq: dict[str, dict] = {}
    if args.csv_layout:
        seq_dirs = sorted(p for p in args.images_root.iterdir() if p.is_dir())[: args.max_sequences]
        for seq_dir in seq_dirs:
            csv_path = seq_dir / "annotations.csv"
            if csv_path.exists():
                per_seq[seq_dir.name] = evaluate_sequence(seq_dir, csv_path, cfg, mode=args.mode)
    else:
        if not args.xml_root:
            parser.error("--xml-root is required when --csv-layout is not set")
        xml_files = sorted(args.xml_root.glob("*.xml"))[: args.max_sequences]
        for xml_path in xml_files:
            seq_dir = args.images_root / xml_path.stem
            if seq_dir.exists():
                per_seq[xml_path.stem] = evaluate_sequence(seq_dir, xml_path, cfg, mode=args.mode)

    summary: dict[str, float | int] = {}
    if per_seq:
        n = len(per_seq)
        summary = {
            "sequences": n,
            "mean_MOTA": sum(v["MOTA"] for v in per_seq.values()) / n,
            "mean_IDF1": sum(v["IDF1"] for v in per_seq.values()) / n,
            "total_id_switches": sum(v["id_switches"] for v in per_seq.values()),
            "mean_counting_accuracy": sum(v["counting_accuracy"] for v in per_seq.values()) / n,
        }

    payload = {"summary": summary, "per_sequence": per_seq}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
