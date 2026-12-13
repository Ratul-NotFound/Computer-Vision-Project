from pathlib import Path
from src.data.splits import stratified_split, write_split_manifest, verify_split_manifest


def test_stratified_split_ratios_and_determinism():
    items = [(f"img_{i}.jpg", f"cls_{i % 3}") for i in range(30)]
    s1 = stratified_split(items, (0.8, 0.1, 0.1), seed=42)
    s2 = stratified_split(items, (0.8, 0.1, 0.1), seed=42)
    assert s1 == s2
    assert len(s1["train"]) == 24
    assert len(s1["val"]) == 3
    assert len(s1["test"]) == 3
    assert set(s1["train"]).isdisjoint(s1["val"])
    assert set(s1["train"]).isdisjoint(s1["test"])


def test_write_and_verify_split_manifest(tmp_path: Path):
    splits = {"train": ["a.jpg", "b.jpg"], "val": ["c.jpg"], "test": ["d.jpg"]}
    hashes = write_split_manifest(splits, tmp_path)
    assert set(hashes.keys()) == {"train", "val", "test"}
    assert verify_split_manifest(tmp_path / "split_hashes.json") is True

    # Tampering with a split file must fail verification
    (tmp_path / "test.txt").write_text("tampered.jpg\n", encoding="utf-8")
    assert verify_split_manifest(tmp_path / "split_hashes.json") is False
