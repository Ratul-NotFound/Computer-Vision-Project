"""Interactive Streamlit demo for CSE437 Project 2 live viva (C11)."""

from __future__ import annotations

from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st

from src.config import load_config
from src.pipeline import TrafficPipeline

st.set_page_config(page_title="CSE437 Mixed-Traffic Analytics", layout="wide")
st.title("CSE437 Project 2: Mixed-Traffic Analytics")

cfg = load_config("configs/default.yaml")

with st.sidebar:
    st.header("Configuration")
    mode = st.selectbox("Detector Mode", ["mog2", "yolo"], index=0)
    x1 = st.number_input("Line x1", value=int(cfg["counting_line"]["p1"][0]))
    y1 = st.number_input("Line y1", value=int(cfg["counting_line"]["p1"][1]))
    x2 = st.number_input("Line x2", value=int(cfg["counting_line"]["p2"][0]))
    y2 = st.number_input("Line y2", value=int(cfg["counting_line"]["p2"][1]))
    ppm = st.number_input(
        "Pixels per meter",
        min_value=0.5,
        value=float(cfg["calibration"]["pixels_per_meter"]),
    )

uploaded = st.file_uploader("Upload traffic video (.mp4 / .avi)", type=["mp4", "avi", "mkv"])
video_path_input = st.text_input("Or local video path", value="")

if st.button("Run Analytics"):
    target_video: Path | None = None
    if uploaded is not None:
        tmp_dir = Path(tempfile.mkdtemp())
        target_video = tmp_dir / uploaded.name
        target_video.write_bytes(uploaded.read())
    elif video_path_input.strip():
        target_video = Path(video_path_input.strip())

    if target_video is None or not target_video.exists():
        st.error("Please upload a video or provide a valid local video path.")
    else:
        cfg["counting_line"]["p1"] = [int(x1), int(y1)]
        cfg["counting_line"]["p2"] = [int(x2), int(y2)]
        cfg["calibration"]["pixels_per_meter"] = float(ppm)
        out_dir = Path("runs/streamlit_demo")
        with st.spinner("Processing video..."):
            result = TrafficPipeline(cfg, mode=mode).process_video(target_video, out_dir)

        st.success(f"Processed {result['frames']} frames ({result['events']} crossings).")
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Annotated Video")
            st.video(str(out_dir / "annotated.mp4"))
        with col2:
            st.subheader("Per-Minute Count Chart")
            st.image(str(out_dir / "counts_per_minute.png"))

        st.subheader("Per-Track Results (CSV)")
        df = pd.read_csv(out_dir / "tracks.csv")
        st.dataframe(df, use_container_width=True)
        st.download_button(
            "Download tracks.csv",
            data=df.to_csv(index=False),
            file_name="tracks.csv",
            mime="text/csv",
        )
