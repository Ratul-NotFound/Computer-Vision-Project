from pathlib import Path
from scripts.eval_benchmarks import parse_ua_detrac_xml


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
