from pathlib import Path
from scripts.eval_benchmarks import parse_ua_detrac_csv, parse_ua_detrac_xml


def test_parse_ua_detrac_xml_extracts_ignore_regions_and_tracks(tmp_path: Path):
    xml = """<sequence name="MVI_00001">
      <ignored_region>
        <box left="10" top="20" width="100" height="50"/>
      </ignored_region>
      <frame num="1">
        <target_list>
          <target id="7">
            <box left="200" top="100" width="60" height="40"/>
          </target>
        </target_list>
      </frame>
    </sequence>"""
    xml_path = tmp_path / "MVI_00001.xml"
    xml_path.write_text(xml, encoding="utf-8")

    ignore_regions, gt_frames = parse_ua_detrac_xml(xml_path)
    assert ignore_regions == [(10, 20, 110, 70)]
    assert gt_frames[0] == [(7, (200.0, 100.0, 260.0, 140.0))]


def test_parse_ua_detrac_csv_extracts_ignore_regions_and_tracks(tmp_path: Path):
    csv_text = (
        ",filename,width,height,class,xmin,ymin,xmax,ymax,confidence,target_id\n"
        "0,img00001.jpg,960,540,vehicle,100.0,200.0,160.0,250.0,1.0,1\n"
        "1,img00001.jpg,960,540,ignored,10.0,20.0,50.0,80.0,1.0,-1\n"
        "2,img00002.jpg,960,540,vehicle,105.0,202.0,165.0,252.0,1.0,1\n"
    )
    csv_path = tmp_path / "annotations.csv"
    csv_path.write_text(csv_text, encoding="utf-8")

    ignore_regions, gt_frames = parse_ua_detrac_csv(csv_path)
    assert ignore_regions == [(10, 20, 50, 80)]
    assert gt_frames[0] == [(1, (100.0, 200.0, 160.0, 250.0))]
    assert gt_frames[1] == [(1, (105.0, 202.0, 165.0, 252.0))]
