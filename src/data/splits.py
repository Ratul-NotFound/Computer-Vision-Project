"""Deterministic stratified dataset splitting and SHA-256 manifest verification (C4)."""

from __future__ import annotations

import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path


def stratified_split(
    items: list[tuple[str, str]],
    ratios: tuple[float, float, float] = (0.8, 0.1, 0.1),
    seed: int = 42,
) -> dict[str, list[str]]:
    """Split (item_id, class_label) pairs into train/val/test preserving class proportions."""
    if abs(sum(ratios) - 1.0) > 1e-6:
        raise ValueError(f"Split ratios must sum to 1.0, got {ratios}")

    by_class: dict[str, list[str]] = defaultdict(list)
    for item_id, label in items:
        by_class[label].append(item_id)

    rng = random.Random(seed)
    splits: dict[str, list[str]] = {"train": [], "val": [], "test": []}

    for label in sorted(by_class):
        group = sorted(by_class[label])
        rng.shuffle(group)
        n = len(group)
        n_train = int(round(n * ratios[0]))
        n_val = int(round(n * ratios[1]))
        # Ensure we don't exceed n
        n_train = min(n_train, n)
        n_val = min(n_val, n - n_train)
        splits["train"].extend(group[:n_train])
        splits["val"].extend(group[n_train : n_train + n_val])
        splits["test"].extend(group[n_train + n_val :])

    for key in splits:
        splits[key].sort()
    return splits


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_split_manifest(
    splits: dict[str, list[str]],
    out_dir: str | Path,
) -> dict[str, str]:
    """Write split text files and a split_hashes.json SHA-256 manifest."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    hashes: dict[str, str] = {}

    for split_name, entries in splits.items():
        file_path = out_path / f"{split_name}.txt"
        file_path.write_text("\n".join(entries) + ("\n" if entries else ""), encoding="utf-8")
        hashes[split_name] = _sha256_file(file_path)

    manifest_path = out_path / "split_hashes.json"
    manifest_path.write_text(json.dumps(hashes, indent=2, sort_keys=True), encoding="utf-8")
    return hashes


def verify_split_manifest(manifest_path: str | Path) -> bool:
    """Verify that every split file matches its recorded SHA-256 hash."""
    m_path = Path(manifest_path)
    if not m_path.exists():
        return False

    expected: dict[str, str] = json.loads(m_path.read_text(encoding="utf-8"))
    for split_name, expected_hash in expected.items():
        split_file = m_path.parent / f"{split_name}.txt"
        if not split_file.exists():
            return False
        if _sha256_file(split_file) != expected_hash:
            return False
    return True
