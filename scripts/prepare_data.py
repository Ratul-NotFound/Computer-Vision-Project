"""Prepare fixed dataset splits and SHA-256 manifests for Dhaka-AI, UA-DETRAC, and VS13."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.data.splits import stratified_split, verify_split_manifest, write_split_manifest


def prepare_dhaka_ai(images_dir: Path, annotations_dir: Path, out_dir: Path, seed: int) -> dict[str, str]:
    """Scan Dhaka-AI Pascal VOC XMLs, keep labelled images, and write 80/10/10 stratified split."""
    items: list[tuple[str, str]] = []
    for xml_path in sorted(annotations_dir.glob("*.xml")):
        tree = ET.parse(xml_path)
        root = tree.getroot()
        objs = root.findall("object")
        if not objs:
            continue
        primary_class = objs[0].findtext("name", default="unknown").strip()
        filename = root.findtext("filename", default=f"{xml_path.stem}.jpg").strip()
        if (images_dir / filename).exists():
            items.append((filename, primary_class))

    if not items:
        raise RuntimeError(f"No labelled Dhaka-AI images found in {images_dir} / {annotations_dir}")

    splits = stratified_split(items, ratios=(0.8, 0.1, 0.1), seed=seed)
    return write_split_manifest(splits, out_dir / "dhaka_ai")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and verify CSE437 Project 2 dataset splits.")
    parser.add_argument("--config", default="configs/default.yaml", help="Path to YAML config.")
    parser.add_argument("--dataset", choices=["dhaka_ai", "verify"], required=True)
    parser.add_argument("--images-dir", type=Path, help="Dhaka-AI images directory.")
    parser.add_argument("--annotations-dir", type=Path, help="Dhaka-AI XML annotations directory.")
    parser.add_argument("--manifest", type=Path, help="Path to split_hashes.json for verification.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.dataset == "dhaka_ai":
        if not args.images_dir or not args.annotations_dir:
            parser.error("--images-dir and --annotations-dir are required for dhaka_ai")
        hashes = prepare_dhaka_ai(args.images_dir, args.annotations_dir, Path(cfg["paths"]["splits_dir"]), cfg["seed"])
        print("Dhaka-AI split hashes:", hashes)
    elif args.dataset == "verify":
        if not args.manifest:
            parser.error("--manifest is required for verify")
        ok = verify_split_manifest(args.manifest)
        print("Manifest valid:" if ok else "Manifest INVALID:", args.manifest)
        raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
