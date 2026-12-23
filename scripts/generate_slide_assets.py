"""Generate high-DPI PNG visual assets for the CSE437 in-person presentation."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
SLIDE_ASSETS = ROOT / "docs" / "slide_assets"
SLIDE_ASSETS.mkdir(parents=True, exist_ok=True)


def render_pdf_to_png(pdf_path: Path, png_path: Path, dpi: int = 300) -> None:
    doc = pymupdf.open(str(pdf_path))
    page = doc[0]
    mat = pymupdf.Matrix(dpi / 72.0, dpi / 72.0)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    pix.save(str(png_path))
    doc.close()


def make_ua_detrac_chart(out_path: Path) -> None:
    """Clean grouped bar chart comparing MOG2 vs. YOLO11n+SORT on UA-DETRAC."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
            "font.size": 11,
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
        }
    )
    metrics = ["MOTA", "IDF1", "Count Acc."]
    mog2 = [-0.163, 0.290, 0.538]
    yolo = [0.464, 0.697, 0.749]

    x = np.arange(len(metrics))
    w = 0.34

    fig, ax = plt.subplots(figsize=(5.6, 3.3), dpi=300)
    b1 = ax.bar(x - w / 2, mog2, w, label="MOG2 Baseline", color="#94A3B8", edgecolor="#64748B", linewidth=0.7)
    b2 = ax.bar(x + w / 2, yolo, w, label="YOLO11n + SORT", color="#1D6FA5", edgecolor="#0F2A4A", linewidth=0.7)

    ax.axhline(0.0, color="#475569", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=11, fontweight="bold", color="#0F2A4A")
    ax.set_ylabel("Score (0–1 scale)", fontsize=10.5, color="#334155")
    ax.set_ylim(-0.28, 0.92)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bars in (b1, b2):
        for bar in bars:
            val = bar.get_height()
            va = "bottom" if val >= 0 else "top"
            offset = 0.025 if val >= 0 else -0.025
            lbl = f"{val*100:.1f}%" if abs(bar.get_x() - 2) < 0.6 else f"{val:.3f}"
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + offset,
                lbl,
                ha="center",
                va=va,
                fontsize=9.5,
                fontweight="bold",
                color="#0F2A4A",
            )

    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="upper left", fontsize=9.5)
    ax.set_title("UA-DETRAC (10 Test Sequences)", fontsize=11.5, fontweight="bold", color="#0F2A4A", pad=8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)


def make_fps_chart(out_path: Path) -> None:
    """Horizontal FPS throughput bar chart with 15 FPS target line."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
            "font.size": 10.5,
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
        }
    )
    labels = ["YOLO11n\n(i3-1315U CPU)", "YOLO11n\n(Tesla T4 GPU)", "MOG2\n(i3-1315U CPU)"]
    fps = [23.28, 103.37, 139.62]
    colors = ["#2563EB", "#0F2A4A", "#64748B"]

    fig, ax = plt.subplots(figsize=(5.8, 2.7), dpi=300)
    y = np.arange(len(labels))
    bars = ax.barh(y, fps, height=0.55, color=colors, edgecolor="#0F172A", linewidth=0.6)
    ax.axvline(15.0, color="#DC2626", linestyle="--", linewidth=1.3, label="Target (15 FPS)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.8, fontweight="bold", color="#0F2A4A")
    ax.set_xlabel("End-to-End Throughput (FPS at 960×540)", fontsize=10, color="#334155")
    ax.set_xlim(0, 168)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, val in zip(bars, fps):
        ax.text(
            val + 2.8,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f} FPS",
            va="center",
            ha="left",
            fontsize=9.8,
            fontweight="bold",
            color="#0F2A4A",
        )

    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    for name in ("pipeline_arch", "dhaka_ai_ap", "vs13_scatter"):
        render_pdf_to_png(FIG_DIR / f"{name}.pdf", SLIDE_ASSETS / f"{name}.png", dpi=300)
    make_ua_detrac_chart(SLIDE_ASSETS / "ua_detrac_compare.png")
    make_fps_chart(SLIDE_ASSETS / "latency_fps.png")
    print("Generated slide assets in", SLIDE_ASSETS)


if __name__ == "__main__":
    main()
