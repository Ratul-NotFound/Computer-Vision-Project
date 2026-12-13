"""Convert Dhaka-AI Pascal VOC XML annotations + committed splits to Ultralytics YOLO format."""

from __future__ import annotations

import argparse
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def convert_voc_to_yolo(
    images_dir: Path,
    annotations_dir: Path,
    splits_dir: Path,
    out_dir: Path,
) -> Path:
    """Convert VOC XMLs for committed train/val/test splits into YOLO format and write data.yaml."""
    class_names: list[str] = []
    class_to_id: dict[str, int] = {}

    split_files = {s: (splits_dir / f"{s}.txt") for s in ("train", "val", "test")}
    split_entries: dict[str, list[str]] = {}
    for split, path in split_files.items():
        if path.exists():
            split_entries[split] = [
                line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
            ]
        else:
            split_entries[split] = []

    # First pass: collect sorted class names deterministically
    all_classes: set[str] = set()
    for xml_path in sorted(annotations_dir.glob("*.xml")):
        tree = ET.parse(xml_path)
        for obj in tree.getroot().findall("object"):
            name = obj.findtext("name", default="").strip()
            if name:
                all_classes.add(name)
    class_names = sorted(all_classes)
    class_to_id = {name: idx for idx, name in enumerate(class_names)}

    for split, filenames in split_entries.items():
        img_out = out_dir / "images" / split
        lbl_out = out_dir / "labels" / split
        img_out.mkdir(parents=True, exist_ok=True)
        lbl_out.mkdir(parents=True, exist_ok=True)

        for fname in filenames:
            src_img = images_dir / fname
            xml_path = annotations_dir / f"{Path(fname).stem}.xml"
            if not src_img.exists() or not xml_path.exists():
                continue

            shutil.copy2(src_img, img_out / fname)
            root = ET.parse(xml_path).getroot()
            size = root.find("size")
            w = float(size.findtext("width", default="1")) if size is not None else 1.0
            h = float(size.findtext("height", default="1")) if size is not None else 1.0

            lines: list[str] = []
            for obj in root.findall("object"):
                cname = obj.findtext("name", default="").strip()
                if cname not in class_to_id:
                    continue
                bnd = obj.find("bndbox")
                if bnd is None:
                    continue
                xmin = float(bnd.findtext("xmin", default="0"))
                ymin = float(bnd.findtext("ymin", default="0"))
                xmax = float(bnd.findtext("xmax", default="0"))
                ymax = float(bnd.findtext("ymax", default="0"))
                cx = ((xmin + xmax) / 2.0) / w
                cy = ((ymin + ymax) / 2.0) / h
                bw = (xmax - xmin) / w
                bh = (ymax - ymin) / h
                lines.append(f"{class_to_id[cname]} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")

            (lbl_out / f"{Path(fname).stem}.txt").write_text(
                "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8"
            )

    yaml_path = out_dir / "dhaka_ai.yaml"
    data_cfg = {
        "path": str(out_dir.resolve()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": {i: name for i, name in enumerate(class_names)},
    }
    yaml_path.write_text(yaml.safe_dump(data_cfg, sort_keys=False), encoding="utf-8")
    return yaml_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Dhaka-AI VOC XMLs to YOLO format.")
    parser.add_argument("--images-dir", type=Path, required=True)
    parser.add_argument("--annotations-dir", type=Path, required=True)
    parser.add_argument("--splits-dir", type=Path, default=Path("data/splits/dhaka_ai"))
    parser.add_argument("--out-dir", type=Path, default=Path("data/dhaka_ai_yolo"))
    args = parser.parse_args()

    yaml_path = convert_voc_to_yolo(
        args.images_dir, args.annotations_dir, args.splits_dir, args.out_dir
    )
    print(f"Wrote YOLO dataset YAML: {yaml_path}")


if __name__ == "__main__":
    main()
