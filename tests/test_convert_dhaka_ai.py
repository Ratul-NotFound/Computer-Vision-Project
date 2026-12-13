import xml.etree.ElementTree as ET
from pathlib import Path
from scripts.convert_dhaka_ai_yolo import convert_voc_to_yolo


def test_convert_voc_to_yolo_creates_labels_and_yaml(tmp_path: Path):
    img_dir = tmp_path / "images"
    ann_dir = tmp_path / "annotations"
    splits_dir = tmp_path / "splits"
    out_dir = tmp_path / "yolo_ds"
    img_dir.mkdir()
    ann_dir.mkdir()
    splits_dir.mkdir()

    # Create dummy image and VOC XML
    (img_dir / "img1.jpg").write_bytes(b"fake")
    xml_content = """<annotation>
      <filename>img1.jpg</filename>
      <size><width>100</width><height>200</height></size>
      <object><name>rickshaw</name><bndbox><xmin>10</xmin><ymin>20</ymin><xmax>50</xmax><ymax>100</ymax></bndbox></object>
    </annotation>"""
    (ann_dir / "img1.xml").write_text(xml_content, encoding="utf-8")
    (splits_dir / "train.txt").write_text("img1.jpg\n", encoding="utf-8")
    (splits_dir / "val.txt").write_text("", encoding="utf-8")
    (splits_dir / "test.txt").write_text("", encoding="utf-8")

    yaml_path = convert_voc_to_yolo(img_dir, ann_dir, splits_dir, out_dir)
    assert yaml_path.exists()
    label_txt = out_dir / "labels" / "train" / "img1.txt"
    assert label_txt.exists()
    parts = label_txt.read_text(encoding="utf-8").strip().split()
    assert parts[0] == "0"
    assert float(parts[1]) == 0.3  # cx = 30/100
    assert float(parts[2]) == 0.3  # cy = 60/200
    assert float(parts[3]) == 0.4  # w = 40/100
    assert float(parts[4]) == 0.4  # h = 80/200
