"""Build the lean, standard, projector-ready CSE437 Project 2 PowerPoint deck."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "slide_assets"
FAILURES = ROOT / "runs" / "failures" / "occlusion"
OUT_PPTX = ROOT / "docs" / "CSE437_Project2_Presentation.pptx"

# Clean Academic Projector Palette (Light Canvas, High Contrast)
NAVY = RGBColor(0x0F, 0x2A, 0x4A)
BLUE = RGBColor(0x1D, 0x6F, 0xA5)
LIGHT_BLUE = RGBColor(0xE8, 0xF1, 0xF8)
TEAL_BG = RGBColor(0xF0, 0xF9, 0xFF)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xB4, 0x53, 0x09)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)
CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FONT = "Segoe UI"
TOTAL_SLIDES = 11


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    """Insert picture preserving exact aspect ratio centered inside box."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    if max_w / max_h > aspect:
        h = max_h
        w = h * aspect
    else:
        w = max_w
        h = w / aspect
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def add_header_footer(slide, title: str, section_tag: str, slide_num: int) -> None:
    """Consistent lean academic header bar + subtle footer."""
    # Top thin navy accent stripe
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Section tag (small uppercase pill-like text)
    tb_tag = slide.shapes.add_textbox(Inches(0.6), Inches(0.22), Inches(8.0), Inches(0.28))
    tf_tag = tb_tag.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    r_tag = p_tag.add_run()
    r_tag.text = section_tag.upper()
    r_tag.font.name = FONT
    r_tag.font.size = Pt(10.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = BLUE

    # Slide title
    tb_t = slide.shapes.add_textbox(Inches(0.6), Inches(0.46), Inches(12.1), Inches(0.55))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title
    r_t.font.name = FONT
    r_t.font.size = Pt(25)
    r_t.font.bold = True
    r_t.font.color.rgb = NAVY

    # Thin divider line below header
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.06), Inches(12.133), Inches(0.018))
    rule.fill.solid()
    rule.fill.fore_color.rgb = BORDER
    rule.line.fill.background()

    # Footer divider + metadata
    frule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(7.05), Inches(12.133), Inches(0.012))
    frule.fill.solid()
    frule.fill.fore_color.rgb = BORDER
    frule.line.fill.background()

    tb_f = slide.shapes.add_textbox(Inches(0.6), Inches(7.11), Inches(10.0), Inches(0.28))
    tf_f = tb_f.text_frame
    tf_f.margin_left = tf_f.margin_top = tf_f.margin_right = tf_f.margin_bottom = 0
    p_f = tf_f.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "CSE437 Computer Vision  •  Project 2: Mixed-Traffic Analytics  |  Mahmud Hasan Ratul (0242310005101298)"
    r_f.font.name = FONT
    r_f.font.size = Pt(10)
    r_f.font.color.rgb = TEXT_MUTED

    tb_n = slide.shapes.add_textbox(Inches(11.5), Inches(7.11), Inches(1.233), Inches(0.28))
    tf_n = tb_n.text_frame
    tf_n.margin_left = tf_n.margin_top = tf_n.margin_right = tf_n.margin_bottom = 0
    p_n = tf_n.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    r_n = p_n.add_run()
    r_n.text = f"{slide_num} / {TOTAL_SLIDES}"
    r_n.font.name = FONT
    r_n.font.size = Pt(10)
    r_n.font.bold = True
    r_n.font.color.rgb = NAVY


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_rgb: RGBColor = CARD_BG,
    border_rgb: RGBColor = BORDER,
    accent_left_rgb: RGBColor | None = None,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_rgb
    card.line.color.rgb = border_rgb
    card.line.width = Pt(0.85)
    if accent_left_rgb is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.06), Inches(0.08), Inches(height - 0.12)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_left_rgb
        strip.line.fill.background()
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_size: float = 14.5,
    space_after: float = 10,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18

        rb = p.add_run()
        rb.text = "▪  "
        rb.font.name = FONT
        rb.font.size = Pt(font_size)
        rb.font.bold = True
        rb.font.color.rgb = BLUE

        if lead:
            rl = p.add_run()
            rl.text = lead + " "
            rl.font.name = FONT
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = NAVY

        rt = p.add_run()
        rt.text = body
        rt.font.name = FONT
        rt.font.size = Pt(font_size)
        rt.font.color.rgb = TEXT_DARK


def add_kpi_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    value: str,
    label: str,
    sub: str,
    accent: RGBColor = BLUE,
    bg: RGBColor = CARD_BG,
    value_size: float = 24,
) -> None:
    add_card(slide, left, top, width, height, fill_rgb=bg, border_rgb=BORDER, accent_left_rgb=accent)
    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.12), Inches(width - 0.3), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = value
    r1.font.name = FONT
    r1.font.size = Pt(value_size)
    r1.font.bold = True
    r1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = label
    r2.font.name = FONT
    r2.font.size = Pt(12.5)
    r2.font.bold = True
    r2.font.color.rgb = NAVY

    if sub:
        p3 = tf.add_paragraph()
        p3.space_before = Pt(2)
        r3 = p3.add_run()
        r3.text = sub
        r3.font.name = FONT
        r3.font.size = Pt(10.5)
        r3.font.color.rgb = TEXT_MUTED


def style_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    font_size: float = 12.5,
    align_right_cols: set[int] | None = None,
    bold_rows: set[int] | None = None,
):
    align_right_cols = align_right_cols or set()
    bold_rows = bold_rows or set()
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    # Header row
    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.06)
        cell.margin_bottom = Inches(0.06)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if ci in align_right_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Data rows
    for ri, row in enumerate(rows):
        bg = WHITE if ri % 2 == 0 else ROW_ALT
        is_bold = ri in bold_rows
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if ci in align_right_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = is_bold or (ci == 0)
            r.font.color.rgb = NAVY if is_bold else TEXT_DARK
    return shape


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)

    # Left deep-navy structural panel
    left_panel = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    left_panel.fill.solid()
    left_panel.fill.fore_color.rgb = NAVY
    left_panel.line.fill.background()

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(0), Inches(0.10), Inches(7.5))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = BLUE
    accent_bar.line.fill.background()

    # Course badge
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(1.05), Inches(4.5), Inches(0.44))
    badge.adjustments[0] = 0.25
    badge.fill.solid()
    badge.fill.fore_color.rgb = LIGHT_BLUE
    badge.line.color.rgb = BLUE
    badge.line.width = Pt(1.0)
    tf_b = badge.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_b = tf_b.paragraphs[0]
    p_b.alignment = PP_ALIGN.CENTER
    r_b = p_b.add_run()
    r_b.text = "CSE437 COMPUTER VISION  •  PROJECT 2"
    r_b.font.name = FONT
    r_b.font.size = Pt(12)
    r_b.font.bold = True
    r_b.font.color.rgb = NAVY

    # Main Title
    tb_title = s1.shapes.add_textbox(Inches(1.1), Inches(1.75), Inches(11.3), Inches(1.75))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    p_t1 = tf_title.paragraphs[0]
    r_t1 = p_t1.add_run()
    r_t1.text = "Mixed-Traffic Analytics for South Asian Roads"
    r_t1.font.name = FONT
    r_t1.font.size = Pt(38)
    r_t1.font.bold = True
    r_t1.font.color.rgb = NAVY

    p_t2 = tf_title.add_paragraph()
    p_t2.space_before = Pt(10)
    r_t2 = p_t2.add_run()
    r_t2.text = "Regional Vehicle Detection, Multi-Object Tracking, Virtual-Line Counting & Monocular Speed Estimation"
    r_t2.font.name = FONT
    r_t2.font.size = Pt(18.5)
    r_t2.font.color.rgb = BLUE

    # Divider
    div1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(3.85), Inches(11.2), Inches(0.025))
    div1.fill.solid()
    div1.fill.fore_color.rgb = BORDER
    div1.line.fill.background()

    # Presenter & Institution Card
    add_card(s1, 1.1, 4.2, 6.2, 2.2, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=NAVY)
    tb_p = s1.shapes.add_textbox(Inches(1.42), Inches(4.42), Inches(5.7), Inches(1.8))
    tf_p = tb_p.text_frame
    tf_p.word_wrap = True
    lines_p = [
        ("PRESENTED BY", 10.5, True, BLUE),
        ("Mahmud Hasan Ratul", 22, True, NAVY),
        ("Student ID: 0242310005101298   |   Section: 64_D", 13.5, True, TEXT_DARK),
        ("Department of Computer Science and Engineering", 12.5, False, TEXT_MUTED),
        ("Daffodil International University  •  Fall 2026", 12.5, False, TEXT_MUTED),
    ]
    for i, (txt, sz, bld, col) in enumerate(lines_p):
        p = tf_p.paragraphs[0] if i == 0 else tf_p.add_paragraph()
        p.space_before = Pt(4 if i > 0 else 0)
        r = p.add_run()
        r.text = txt
        r.font.name = FONT
        r.font.size = Pt(sz)
        r.font.bold = bld
        r.font.color.rgb = col

    # Right summary highlights box on Title slide
    add_card(s1, 7.65, 4.2, 4.65, 2.2, fill_rgb=TEAL_BG, border_rgb=BLUE)
    tb_h = s1.shapes.add_textbox(Inches(7.92), Inches(4.42), Inches(4.15), Inches(1.8))
    tf_h = tb_h.text_frame
    tf_h.word_wrap = True
    p_hh = tf_h.paragraphs[0]
    r_hh = p_hh.add_run()
    r_hh.text = "AT A GLANCE"
    r_hh.font.name = FONT
    r_hh.font.size = Pt(10.5)
    r_hh.font.bold = True
    r_hh.font.color.rgb = BLUE
    for item in [
        "21-class Dhaka-AI YOLO11n (0.444 GPU-hrs)",
        "10 UA-DETRAC seqs: MOG2 vs. YOLO11n",
        "Zero-leakage VS13 monocular speed eval",
        "103.4 FPS (T4 GPU)  •  23.3 FPS (CPU)",
    ]:
        p = tf_h.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = "•  " + item
        r.font.name = FONT
        r.font.size = Pt(12.2)
        r.font.color.rgb = TEXT_DARK

    set_notes(
        s1,
        "Good morning/afternoon everyone. I am Mahmud Hasan Ratul, ID 0242310005101298, Section 64_D. "
        "Today I am presenting CSE437 Project 2: a modular, configuration-driven mixed-traffic analytics "
        "pipeline built for South Asian roads covering regional detection, tracking, counting, and speed estimation.",
    )

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & OBJECTIVES
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Problem Statement & Project Objectives", "1. Context & Motivation", 2)

    # Left Card: Why South Asian Roads Break Standard Pipelines
    add_card(s2, 0.6, 1.32, 6.2, 5.45, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=NAVY)
    tb_l2 = s2.shapes.add_textbox(Inches(0.92), Inches(1.52), Inches(5.6), Inches(0.4))
    p = tb_l2.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Why Standard Detectors Fail in Dhaka Traffic"
    r.font.name = FONT
    r.font.size = Pt(17)
    r.font.bold = True
    r.font.color.rgb = NAVY

    add_bullets(
        s2,
        0.92,
        2.05,
        5.55,
        4.4,
        [
            ("Missing Regional Classes:", "MS-COCO has no labels for cycle rickshaws, CNG three-wheelers, or human haulers."),
            ("Dense Non-Lane Flow:", "Tightly packed queues, lateral weaving, and severe occlusion break classical blob detectors."),
            ("Deployment Rigidity:", "Municipal cameras cannot afford code rewrites—counting lines and calibration must live in YAML config."),
            ("Evaluation Rigor:", "Public benchmarks only, locked SHA-256 splits, classical baseline comparison, and zero speed-test leakage."),
        ],
        font_size=14.2,
        space_after=14,
    )

    # Right Grid: 4 Lean Objective Cards (F1-F6 / A1-A5)
    goals = [
        ("F1 / F2  •  Detection", "Fine-tune YOLO11n on 21 Dhaka-AI classes (≤ 2 GPU-hrs) and benchmark vs. classical MOG2.", BLUE),
        ("F3 / F4  •  Track & Count", "Kalman + Hungarian SORT with majority-vote class & no-double-count virtual line.", NAVY),
        ("F5  •  Monocular Speed", "Ground-plane displacement with 5-frame moving average; calibrate strictly on VS13 train vehicle.", BLUE),
        ("F6 / C11  •  Real-Time Demo", "≥ 15 FPS end-to-end throughput + CLI & Streamlit app for live line/scale changes at viva.", GREEN),
    ]
    for idx, (head, desc, col) in enumerate(goals):
        gy = 1.32 + idx * 1.40
        add_card(s2, 7.12, gy, 5.61, 1.24, fill_rgb=WHITE, border_rgb=BORDER, accent_left_rgb=col)
        tb = s2.shapes.add_textbox(Inches(7.38), Inches(gy + 0.14), Inches(5.18), Inches(0.98))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = head
        r1.font.name = FONT
        r1.font.size = Pt(14)
        r1.font.bold = True
        r1.font.color.rgb = col
        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.name = FONT
        r2.font.size = Pt(12.8)
        r2.font.color.rgb = TEXT_DARK

    set_notes(
        s2,
        "Standard COCO detectors miss rickshaws and CNG three-wheelers, which make up a massive share of Dhaka streets. "
        "Our goal is a single YAML-driven pipeline that covers all six functional requirements F1 to F6 and is rigorously evaluated across three public benchmarks.",
    )

    # =========================================================================
    # SLIDE 3: DATASETS & EXPERIMENTAL HYGIENE
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Public Datasets & Experimental Hygiene", "2. Data & Protocol (C2, C4, C14)", 3)

    style_table(
        s3,
        0.6,
        1.35,
        12.13,
        2.95,
        headers=["Dataset", "Fixed Partition Protocol", "Evaluation Role", "License & Ethics"],
        rows=[
            [
                "Dhaka-AI (2020)",
                "2,742 valid frames → 2,193 train / 272 val / 277 test (80/10/10 stratified, seed=42)",
                "21-class regional detection (mAP@0.5, per-class AP)",
                "GPL-2.0 • No raw images in Git",
            ],
            [
                "UA-DETRAC",
                "10 official test sequences (MVI_39031 – MVI_39511, 960×540, 25 FPS)",
                "MOTA, IDF1, ID switches, virtual-line counting accuracy",
                "Academic • Ignore regions applied",
            ],
            [
                "VS13 Speed",
                "Train: 21 Citroen C4 Picasso (L=4.428 m)\nTest: 11 unseen Peugeot 208 videos",
                "Unseen-vehicle speed MAE (km/h) & rank correlation (r)",
                "Academic • Zero test-speed leakage",
            ],
        ],
        col_widths=[2.05, 4.18, 3.35, 2.55],
        font_size=12.5,
    )

    # Bottom 3 Hygiene Cards
    hygiene = [
        (
            "Dataset Audit & Repair",
            "Quarantined malformed 231.xml (YOLO text inside XML); patched zero width/height headers in Pias (359).xml and Pias (360).xml directly from images.",
            AMBER,
            AMBER_BG,
        ),
        (
            "Locked SHA-256 Split Digests",
            "Committed deterministic split lists before model tuning:\ntrain.txt: dbf7be22...c0e2d\nval.txt: c631d582...77d759\ntest.txt: cbbbc71a...42c37b",
            BLUE,
            TEAL_BG,
        ),
        (
            "Zero-Leakage & Privacy (C14)",
            "VS13 scale tuned solely on Citroen C4 Picasso; Peugeot 208 held strictly unseen. No raw videos, license plates, or personal identifiers redistributed.",
            GREEN,
            GREEN_BG,
        ),
    ]
    for i, (h, body, acc, bg) in enumerate(hygiene):
        cx = 0.6 + i * 4.11
        add_card(s3, cx, 4.58, 3.91, 2.22, fill_rgb=bg, border_rgb=BORDER, accent_left_rgb=acc)
        tb = s3.shapes.add_textbox(Inches(cx + 0.22), Inches(4.74), Inches(3.52), Inches(1.92))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = h
        r1.font.name = FONT
        r1.font.size = Pt(14)
        r1.font.bold = True
        r1.font.color.rgb = acc
        p2 = tf.add_paragraph()
        p2.space_before = Pt(7)
        p2.line_spacing = 1.18
        r2 = p2.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(12)
        r2.font.color.rgb = TEXT_DARK

    set_notes(
        s3,
        "All results come from three public datasets with strict experimental hygiene. During Dhaka-AI preparation we caught and fixed three real XML defects: "
        "one malformed YOLO-format file and two zero-dimension headers. Splits are SHA-256 verified, and VS13 calibration never touches the unseen Peugeot 208 test vehicle.",
    )

    # =========================================================================
    # SLIDE 4: SYSTEM ARCHITECTURE & METHODOLOGY
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Modular Pipeline Architecture & Algorithms", "3. Methodology (F1–F6)", 4)

    # Crisp Architecture Diagram Container
    add_card(s4, 0.6, 1.25, 12.13, 3.05, fill_rgb=WHITE, border_rgb=BORDER)
    add_picture_fit(s4, ASSETS / "pipeline_arch.png", 0.75, 1.35, 11.83, 2.85)

    # 4 Concise Stage Cards Below
    stages = [
        ("1. Detection (F1 / F2)", "MOG2: shadow mask (>200) + 5×5 open/close.\nYOLO11n: 2.60M params, 640×640, 30 epochs on Dhaka-AI; ignore-region filter.", NAVY),
        ("2. Tracking (F3)", "7-state constant-velocity Kalman filter + Hungarian IoU (≥ 0.30). Historical majority-vote class smoothing stops label flicker.", BLUE),
        ("3. Virtual Line (F4)", "Bottom-center contact point checked via 2D CCW segment intersection. Direction from sign; counted_ids prevents double counting.", NAVY),
        ("4. Speed Estimation (F5)", "Homography H or scalar ρ maps pixels → meters. Causal 5-frame moving average (min 3 frames) damps bbox jitter.", BLUE),
    ]
    for i, (title_s, body_s, col) in enumerate(stages):
        sx = 0.6 + i * 3.08
        add_card(s4, sx, 4.50, 2.90, 2.30, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=col)
        tb = s4.shapes.add_textbox(Inches(sx + 0.18), Inches(4.65), Inches(2.58), Inches(2.02))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title_s
        r1.font.name = FONT
        r1.font.size = Pt(13.2)
        r1.font.bold = True
        r1.font.color.rgb = col
        p2 = tf.add_paragraph()
        p2.space_before = Pt(6)
        p2.line_spacing = 1.15
        r2 = p2.add_run()
        r2.text = body_s
        r2.font.name = FONT
        r2.font.size = Pt(11.6)
        r2.font.color.rgb = TEXT_DARK

    set_notes(
        s4,
        "Here is our end-to-end architecture in src/pipeline.py. Everything—thresholds, counting line endpoints, and scale parameters—is loaded from configs/default.yaml. "
        "We compare MOG2 against fine-tuned YOLO11n under the exact same ignore-region filter, Kalman/Hungarian SORT tracker, CCW virtual-line counter, and smoothed ground-plane speed estimator.",
    )

    # =========================================================================
    # SLIDE 5: DHAKA-AI REGIONAL DETECTION RESULTS
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Dhaka-AI 21-Class Regional Detection Results", "4. Results — Detection (A1, C3)", 5)

    # Left: High-DPI Bar Chart
    add_card(s5, 0.6, 1.25, 6.45, 5.55, fill_rgb=WHITE, border_rgb=BORDER)
    add_picture_fit(s5, ASSETS / "dhaka_ai_ap.png", 0.72, 1.32, 6.20, 5.42)

    # Right: 3 KPI Cards + Lean Takeaways
    add_kpi_card(s5, 7.30, 1.25, 2.62, 1.38, "0.621", "High-Support mAP@0.5", "9 classes • Target ≥ 0.45 ✓", GREEN, GREEN_BG)
    add_kpi_card(s5, 10.10, 1.25, 2.63, 1.38, "0.444", "Overall mAP@0.5", "20 classes (mAP50-95: 0.306)", BLUE, TEAL_BG)
    add_kpi_card(s5, 7.30, 2.78, 5.43, 1.05, "0.444 GPU-hrs  •  30 Epochs", "Trained on Free-Tier Colab Tesla T4", "Well within the ≤ 2.0 GPU-hour compute budget (C3)", NAVY, CARD_BG, value_size=21)

    add_card(s5, 7.30, 4.00, 5.43, 2.80, fill_rgb=CARD_BG, border_rgb=BORDER)
    add_bullets(
        s5,
        7.52,
        4.18,
        5.02,
        2.50,
        [
            ("Strong Regional Classes:", "Car 0.765, CNG three-wheeler 0.758, bus 0.722, truck 0.697, motorbike 0.690, rickshaw 0.683."),
            ("Long-Tail Sparsity:", "All-class mean is lowered solely by classes with ≤ 3 test instances (ambulance 0.005, scooter 0.011, policecar 0.078)."),
            ("Zero-Instance Class:", "garbagevan had 0 test instances in the stratified split and is transparently reported as N/A."),
        ],
        font_size=13.0,
        space_after=10,
    )

    set_notes(
        s5,
        "On the held-out 277-image Dhaka-AI test split, fine-tuned YOLO11n hits 0.621 mAP@0.5 across the 9 high-support classes—beating the 0.45 acceptance target by 17.1 percentage points. "
        "Crucially, non-COCO Dhaka classes like CNG three-wheelers reach 0.758 and rickshaws reach 0.683, all trained in just 0.444 GPU-hours on a Colab T4.",
    )

    # =========================================================================
    # SLIDE 6: UA-DETRAC TRACKING & COUNTING (MOG2 VS YOLO11N)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "UA-DETRAC Tracking & Counting: MOG2 vs. YOLO11n", "4. Results — Tracking & Counting (A2, A3, C5)", 6)

    # Left: Chart + Compact Table
    add_card(s6, 0.6, 1.25, 6.45, 3.65, fill_rgb=WHITE, border_rgb=BORDER)
    add_picture_fit(s6, ASSETS / "ua_detrac_compare.png", 0.72, 1.32, 6.20, 3.50)

    style_table(
        s6,
        0.6,
        5.08,
        6.45,
        1.72,
        headers=["Pipeline Mode", "MOTA", "IDF1", "ID Sw.", "Count Acc."],
        rows=[
            ["MOG2 Baseline", "−0.1633", "0.2904", "279", "53.77%"],
            ["YOLO11n + SORT", "0.4638", "0.6970", "1,546", "74.89%"],
        ],
        col_widths=[2.15, 1.05, 1.00, 1.00, 1.25],
        font_size=12.5,
        align_right_cols={1, 2, 3, 4},
        bold_rows={1},
    )

    # Right: KPI + Honest Gap Analysis
    add_kpi_card(s6, 7.30, 1.25, 5.43, 1.35, "0.697 IDF1  (+14.7 pts)", "Tracking Identity Target Met (A2 ≥ 0.55 ✓)", "Outperforms classical MOG2 across MOTA, IDF1, and counting accuracy", GREEN, GREEN_BG, value_size=22)

    add_card(s6, 7.30, 2.80, 5.43, 4.00, fill_rgb=AMBER_BG, border_rgb=BORDER, accent_left_rgb=AMBER)
    tb_g6 = s6.shapes.add_textbox(Inches(7.56), Inches(2.96), Inches(4.95), Inches(0.36))
    p = tb_g6.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Key Takeaways & Honest Gap Analysis (C8)"
    r.font.name = FONT
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = AMBER

    add_bullets(
        s6,
        7.56,
        3.44,
        4.95,
        3.20,
        [
            ("Why MOG2 Fails (MOTA −0.163):", "Stopped queues at signals fade into background while adjacent cars merge into oversized blobs."),
            ("MOTA Gap (0.464 vs. 0.50):", "Single-stage IoU SORT drops occluded cars instead of recovering low-confidence boxes (1,546 IDSW)."),
            ("Count Gap (74.89% vs. 90%):", "Evaluated all 10 diverse camera angles using one fixed horizontal line (y = 300) rather than per-camera lines."),
        ],
        font_size=13.2,
        space_after=12,
    )

    set_notes(
        s6,
        "Across 10 official UA-DETRAC test sequences with ignore regions applied, YOLO11n plus SORT reaches 0.697 IDF1—well above the 0.55 requirement—and dramatically beats the classical MOG2 baseline. "
        "We also report an honest gap analysis: MOTA is slightly below 0.50 due to single-stage SORT ID switches, and counting accuracy reflects using one global y=300 line across 10 different camera geometries.",
    )

    # =========================================================================
    # SLIDE 7: VS13 MONOCULAR SPEED ESTIMATION
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "VS13 Zero-Leakage Monocular Speed Estimation", "4. Results — Speed Calibration (A4, F5)", 7)

    # Left: Scatter Plot
    add_card(s7, 0.6, 1.25, 6.45, 5.55, fill_rgb=WHITE, border_rgb=BORDER)
    add_picture_fit(s7, ASSETS / "vs13_scatter.png", 0.75, 1.40, 6.15, 5.25)

    # Right: KPI + Calibration Comparison Table + Geometric Explanation
    add_kpi_card(s7, 7.30, 1.25, 2.62, 1.32, "r = 0.713", "Pearson Correlation", "Strong monotonic speed ranking", BLUE, TEAL_BG)
    add_kpi_card(s7, 10.10, 1.25, 2.63, 1.32, "30.55 km/h", "Unseen Test MAE", "Strict zero-leakage protocol", AMBER, AMBER_BG)

    style_table(
        s7,
        7.30,
        2.78,
        5.43,
        1.65,
        headers=["Calibration (Train Only)", "Scale ρ", "Test MAE"],
        rows=[
            ["Pass-by car length (4.428 m)", "182.13 px/m", "39.21 km/h"],
            ["Train-speed tuned (C4 Picasso)", "38.95 px/m", "30.55 km/h"],
        ],
        col_widths=[2.73, 1.35, 1.35],
        font_size=12.0,
        align_right_cols={1, 2},
        bold_rows={1},
    )

    add_card(s7, 7.30, 4.62, 5.43, 2.18, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=NAVY)
    add_bullets(
        s7,
        7.55,
        4.78,
        4.98,
        1.90,
        [
            ("Zero Leakage:", "Scale ρ fitted strictly on 21 Citroen C4 Picasso videos; evaluated on 11 unseen Peugeot 208 runs."),
            ("Geometric Root Cause (C8):", "Different camera-to-lane distances create a ~1.7× constant offset across sessions; closing the ≤ 8 km/h gap requires per-camera 4-point homography."),
        ],
        font_size=12.8,
        space_after=10,
    )

    set_notes(
        s7,
        "For speed estimation on VS13, we kept strict zero-leakage separation: calibration used only Citroen C4 Picasso training videos and testing ran on unseen Peugeot 208 videos. "
        "The scatter plot reveals an important geometric insight: our tracker preserves strong linear correlation (r = 0.713), but a single scalar pixel-to-meter constant shifts by about 1.7x when the roadside camera distance changes between sessions.",
    )

    # =========================================================================
    # SLIDE 8: LATENCY BENCHMARKS & ABLATION STUDY
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "Real-Time Throughput & Controlled Ablations", "5. Efficiency & Ablations (A5, C6, C9)", 8)

    # Left Column: FPS Chart + Latency Table
    add_card(s8, 0.6, 1.25, 6.45, 3.30, fill_rgb=WHITE, border_rgb=BORDER)
    add_picture_fit(s8, ASSETS / "latency_fps.png", 0.72, 1.32, 6.20, 3.16)

    style_table(
        s8,
        0.6,
        4.72,
        6.45,
        2.08,
        headers=["Mode", "Hardware (960×540)", "Mean", "P95", "FPS"],
        rows=[
            ["YOLO11n", "Colab Tesla T4 GPU", "9.67 ms", "10.52 ms", "103.37"],
            ["YOLO11n", "Intel i3-1315U CPU", "42.95 ms", "46.60 ms", "23.28"],
            ["MOG2", "Intel i3-1315U CPU", "7.16 ms", "7.77 ms", "139.62"],
        ],
        col_widths=[1.15, 2.25, 1.00, 1.05, 1.00],
        font_size=12.0,
        align_right_cols={2, 3, 4},
        bold_rows={0, 1},
    )

    # Right Column: Speed KPI + Ablation Table + Takeaways
    add_kpi_card(s8, 7.30, 1.25, 5.43, 1.32, "103.4 FPS (T4) • 23.3 FPS (CPU)", "Latency Target Met (~7× above 15 FPS ✓)", "Measured over ≥ 100 runs after 10 warm-up frames, excl. model load", GREEN, GREEN_BG, value_size=21)

    tb_ab = s8.shapes.add_textbox(Inches(7.30), Inches(2.74), Inches(5.43), Inches(0.32))
    p = tb_ab.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Controlled Ablations — MVI_39031 (250 Frames)"
    r.font.name = FONT
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = NAVY

    style_table(
        s8,
        7.30,
        3.12,
        5.43,
        1.85,
        headers=["Configuration Variant", "Mode", "Events"],
        rows=[
            ["Classical MOG2 Baseline", "mog2", "5"],
            ["YOLO11n, Unsmoothed (w = 1)", "yolo", "4"],
            ["YOLO11n, MA Smoothed (w = 5)", "yolo", "4"],
        ],
        col_widths=[3.28, 1.05, 1.10],
        font_size=12.2,
        align_right_cols={2},
        bold_rows={2},
    )

    add_card(s8, 7.30, 5.14, 5.43, 1.66, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=BLUE)
    add_bullets(
        s8,
        7.55,
        5.28,
        4.98,
        1.42,
        [
            ("Detector Ablation:", "MOG2 over-counts (5 vs. 4) due to split foreground blobs on large vehicles."),
            ("Smoothing Ablation:", "5-frame moving average keeps identical counts (4) while damping box-jitter speed spikes."),
        ],
        font_size=12.6,
        space_after=8,
    )

    set_notes(
        s8,
        "End-to-end latency exceeds the 15 FPS requirement by nearly 7x on a Colab T4 GPU at 103.37 FPS, and even runs above real time on my thin-and-light Intel Core i3 laptop CPU at 23.28 FPS. "
        "Our controlled ablation on 250 frames of MVI_39031 confirms MOG2 splits large blobs into extra counts while 5-frame temporal smoothing stabilizes velocity without altering crossings.",
    )

    # =========================================================================
    # SLIDE 9: QUALITATIVE ERROR ANALYSIS & FIXES
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Qualitative Error Analysis & Proposed Fixes", "6. Diagnostics (C7 — 10 Exported Failure Frames)", 9)

    # Top: 4 Representative Exported Failure Frames
    frames = [
        ("frame_00000.png", "Frame 00000 — Dense Queue Occlusion"),
        ("frame_00012.png", "Frame 00012 — Partial Vehicle Overlap"),
        ("frame_00025.png", "Frame 00025 — Far-Field Small Scale"),
        ("frame_00035.png", "Frame 00035 — Track Fragmentation"),
    ]
    for i, (fname, cap) in enumerate(frames):
        fx = 0.6 + i * 3.08
        add_card(s9, fx, 1.25, 2.90, 2.25, fill_rgb=WHITE, border_rgb=BORDER)
        add_picture_fit(s9, FAILURES / fname, fx + 0.08, 1.32, 2.74, 1.72)
        tb_c = s9.shapes.add_textbox(Inches(fx + 0.08), Inches(3.10), Inches(2.74), Inches(0.32))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
        p = tf_c.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = cap
        r.font.name = FONT
        r.font.size = Pt(10.2)
        r.font.bold = True
        r.font.color.rgb = NAVY

    # Bottom: 4-Row Failure Cause -> Mitigation Table
    style_table(
        s9,
        0.6,
        3.72,
        12.13,
        3.08,
        headers=["Failure Category", "Observed Root Cause", "Concrete Proposed Fix"],
        rows=[
            [
                "1. Dense-Queue Occlusion",
                "Trailing sedans behind buses drop below 0.25 confidence and lose track continuity.",
                "Replace single-threshold SORT with ByteTrack two-stage low-confidence matching.",
            ],
            [
                "2. Track Fragmentation / IDSW",
                "IoU-only matching creates new IDs after brief overlap (1,546 ID switches across 10 seqs).",
                "Add lightweight Re-ID appearance embeddings (DeepSORT/BoT-SORT) to re-link tracks.",
            ],
            [
                "3. Long-Tail Sparsity (Dhaka-AI)",
                "Rare classes with ≤ 3 test boxes (ambulance, scooter, policecar) yield AP < 0.08.",
                "Apply class-balanced oversampling, focal loss, and copy-paste rare-vehicle augmentation.",
            ],
            [
                "4. Speed Scale Drift (VS13)",
                "Global scalar px/m drifts ~1.7× across oblique roadside camera positions.",
                "Estimate per-camera 4-point planar homography from lane markings or vanishing points.",
            ],
        ],
        col_widths=[2.85, 4.65, 4.63],
        font_size=12.0,
    )

    set_notes(
        s9,
        "We exported 10 failure frames from MVI_39031 (showing 4 representative views here) and categorized every error across all three datasets into four clear root causes, each paired with a concrete engineering fix.",
    )

    # =========================================================================
    # SLIDE 10: REPRODUCIBILITY, TESTING & LIVE VIVA DEMO
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Software Engineering, Verification & Live Viva Demo", "7. Reproducibility & Deployment (C10, C11, C13)", 10)

    # Left Card: Reproducibility & QA
    add_card(s10, 0.6, 1.30, 5.85, 5.45, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=NAVY)
    tb_l10 = s10.shapes.add_textbox(Inches(0.90), Inches(1.48), Inches(5.30), Inches(0.38))
    p = tb_l10.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Reproducibility & Verification Hygiene"
    r.font.name = FONT
    r.font.size = Pt(16.5)
    r.font.bold = True
    r.font.color.rgb = NAVY

    add_bullets(
        s10,
        0.90,
        2.00,
        5.30,
        4.55,
        [
            ("21 / 21 Automated Tests Passing:", "pytest verifies YAML schema, SHA-256 splits, ignore masks, tracker IDs, single-count guard, zero-Δt safety, and CSV/video outputs."),
            ("Zero Hard-Coded Parameters:", "configs/default.yaml controls detector weights, virtual-line coordinates, and calibration—new cameras require zero code changes."),
            ("One-Command Workflows:", "Dedicated CLI scripts for data prep, training, benchmarking, ablations, latency, and failure export."),
            ("AI Transparency (C13):", "Every coding-agent defect (e.g., .gitignore hiding src/data/, XML errors) was caught, fixed, and documented in Appendix A."),
        ],
        font_size=13.5,
        space_after=12,
    )

    # Right Card: Live Viva Change Readiness
    add_card(s10, 6.78, 1.30, 5.95, 5.45, fill_rgb=TEAL_BG, border_rgb=BLUE, accent_left_rgb=GREEN)
    tb_r10 = s10.shapes.add_textbox(Inches(7.08), Inches(1.48), Inches(5.40), Inches(0.38))
    p = tb_r10.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Live Viva Change Plan (< 2 Min Execution)"
    r.font.name = FONT
    r.font.size = Pt(16.5)
    r.font.bold = True
    r.font.color.rgb = GREEN

    steps_viva = [
        ("Step 1 — Pick Unseen UA-DETRAC Video", "Load instructor-chosen sequence directly into Streamlit UI (app.py) or demo_cli.py on local CPU (23.3 FPS)."),
        ("Step 2 — Draw New Counting Line Live", "Adjust line endpoints (x1, y1, x2, y2) interactively in sidebar or CLI flags—no source edits required."),
        ("Step 3 — Export Counts & Held-Out VS13 Speed", "Generate annotated.mp4, per-track tracks.csv, counts_per_minute.png, and live km/h speed estimate on held-out VS13 clip."),
    ]
    for idx, (st_h, st_b) in enumerate(steps_viva):
        sy = 2.08 + idx * 1.48
        add_card(s10, 7.08, sy, 5.38, 1.30, fill_rgb=WHITE, border_rgb=BORDER)
        tb = s10.shapes.add_textbox(Inches(7.28), Inches(sy + 0.14), Inches(5.00), Inches(1.05))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = st_h
        r1.font.name = FONT
        r1.font.size = Pt(13.5)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = st_b
        r2.font.name = FONT
        r2.font.size = Pt(12.2)
        r2.font.color.rgb = TEXT_DARK

    set_notes(
        s10,
        "The codebase is verified by 21 passing pytest unit and integration tests and has zero hard-coded camera paths or thresholds. "
        "For the live viva change, we can run either the Streamlit dashboard or demo_cli.py directly on this laptop CPU at 23 FPS—updating the counting line and estimating speed on a held-out VS13 video in under two minutes.",
    )

    # =========================================================================
    # SLIDE 11: CONCLUSION & Q&A
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_footer(s11, "Summary Scorecard, Future Work & Q&A", "8. Conclusion", 11)

    # Left: Compact Acceptance Scorecard
    score_tbl_shape = style_table(
        s11,
        0.6,
        1.30,
        6.75,
        3.65,
        headers=["Criterion", "Target", "Achieved", "Status"],
        rows=[
            ["A1  Dhaka-AI (≥ 50 inst.)", "mAP@0.5 ≥ 0.45", "0.6210", "MET ✓"],
            ["A2  UA-DETRAC IDF1", "IDF1 ≥ 0.55", "0.6970", "MET ✓"],
            ["A2  UA-DETRAC MOTA", "MOTA ≥ 0.50", "0.4638", "Gap Analyzed"],
            ["A3  Line Counting Acc.", "Acc ≥ 90%", "74.89%", "Gap Analyzed"],
            ["A4  VS13 Speed MAE", "MAE ≤ 8 km/h", "30.55 (r=0.71)", "Gap Analyzed"],
            ["A5  Throughput (T4 / CPU)", "≥ 15 FPS", "103.4 / 23.3", "MET ✓"],
            ["C3  Training Budget", "≤ 2 GPU-hrs", "0.444 GPU-hrs", "MET ✓"],
        ],
        col_widths=[2.35, 1.55, 1.55, 1.30],
        font_size=12.0,
        align_right_cols={2},
        bold_rows={0, 1, 5, 6},
    )
    score_tbl = score_tbl_shape.table
    for r_idx in range(1, 8):
        status_cell = score_tbl.cell(r_idx, 3)
        run = status_cell.text_frame.paragraphs[0].runs[0]
        if "MET" in run.text:
            run.font.color.rgb = GREEN
            run.font.bold = True
        else:
            run.font.color.rgb = AMBER
            run.font.bold = True

    # Right: Future Work Card
    add_card(s11, 7.65, 1.30, 5.08, 3.65, fill_rgb=CARD_BG, border_rgb=BORDER, accent_left_rgb=BLUE)
    tb_fw = s11.shapes.add_textbox(Inches(7.92), Inches(1.48), Inches(4.60), Inches(0.36))
    p = tb_fw.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Next Engineering Milestones"
    r.font.name = FONT
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = NAVY

    add_bullets(
        s11,
        7.92,
        1.98,
        4.60,
        2.80,
        [
            ("ByteTrack + Re-ID:", "Recover occluded low-confidence boxes and slash ID switches in congested queues."),
            ("4-Point Homography:", "Use vanishing points or lane markings per camera to eliminate oblique speed drift."),
            ("Long-Tail Balancing:", "Copy-paste augmentation and focal loss for rare Dhaka emergency vehicles."),
        ],
        font_size=13.5,
        space_after=14,
    )

    # Bottom Clean Q&A Banner
    banner = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.25), Inches(12.13), Inches(1.55))
    banner.adjustments[0] = 0.08
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()

    tb_qa = s11.shapes.add_textbox(Inches(0.95), Inches(5.25), Inches(11.4), Inches(1.55))
    tf_qa = tb_qa.text_frame
    tf_qa.word_wrap = True
    tf_qa.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_q1 = tf_qa.paragraphs[0]
    p_q1.alignment = PP_ALIGN.CENTER
    r_q1 = p_q1.add_run()
    r_q1.text = "Thank You  —  Questions & Live Demo"
    r_q1.font.name = FONT
    r_q1.font.size = Pt(24)
    r_q1.font.bold = True
    r_q1.font.color.rgb = WHITE

    p_q2 = tf_qa.add_paragraph()
    p_q2.alignment = PP_ALIGN.CENTER
    p_q2.space_before = Pt(8)
    r_q2 = p_q2.add_run()
    r_q2.text = "Mahmud Hasan Ratul (0242310005101298, Section 64_D)   •   github.com/Ratul-NotFound/Computer-Vision-Project"
    r_q2.font.name = FONT
    r_q2.font.size = Pt(13)
    r_q2.font.color.rgb = LIGHT_BLUE

    set_notes(
        s11,
        "To wrap up: we met regional Dhaka-AI detection accuracy (0.621 mAP@0.5), UA-DETRAC identity tracking (0.697 IDF1), real-time throughput on both GPU and laptop CPU, and our compute budget, while transparently analyzing the geometric speed and single-line gaps. "
        "Thank you—I am happy to take questions and run the live demo now.",
    )

    prs.save(str(OUT_PPTX))
    print(f"Saved presentation ({len(prs.slides)} slides) to {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
