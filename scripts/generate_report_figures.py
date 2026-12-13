"""Generate publication-quality vector PDF figures for the IEEE journal report."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 9,
        "axes.labelsize": 9,
        "axes.titlesize": 9.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

OUT_DIR = Path("docs/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def plot_dhaka_ai_ap() -> None:
    """Horizontal bar chart of verified Dhaka-AI test-split AP@0.5 across 20 evaluated classes."""
    data = [
        ("car (371)", 0.7647),
        ("three wheelers / CNG (203)", 0.7583),
        ("bus (260)", 0.7221),
        ("truck (128)", 0.6968),
        ("motorbike (201)", 0.6895),
        ("rickshaw (292)", 0.6827),
        ("taxi (3)", 0.5545),
        ("army vehicle (2)", 0.5050),
        ("pickup (91)", 0.4809),
        ("auto rickshaw (18)", 0.4766),
        ("wheelbarrow (10)", 0.4687),
        ("suv (63)", 0.4542),
        ("minibus (5)", 0.4414),
        ("minivan (59)", 0.3396),
        ("bicycle (28)", 0.3234),
        ("van (42)", 0.2710),
        ("human hauler (10)", 0.1475),
        ("policecar (3)", 0.0780),
        ("scooter (3)", 0.0112),
        ("ambulance (2)", 0.0051),
    ]
    data.reverse()
    labels = [d[0] for d in data]
    vals = [d[1] for d in data]
    colors = ["#1f4e79" if v >= 0.45 else "#8faadc" for v in vals]

    fig, ax = plt.subplots(figsize=(3.55, 4.3))
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=colors, height=0.72, edgecolor="none")
    ax.axvline(0.45, color="#c00000", linestyle="--", linewidth=1.0, label="Target threshold (0.45)")
    ax.axvline(0.4436, color="#2e7d32", linestyle=":", linewidth=1.1, label="All-class mean (0.444)")

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 0.90)
    ax.set_xlabel("Average Precision at IoU = 0.50 (AP@0.5)")
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    ax.set_axisbelow(True)

    for bar, v in zip(bars, vals):
        ax.text(
            v + 0.014,
            bar.get_y() + bar.get_height() / 2,
            f"{v:.3f}",
            va="center",
            fontsize=6.8,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.4, alpha=0.88),
            zorder=5,
        )

    ax.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#cccccc")
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT_DIR / "dhaka_ai_ap.pdf", format="pdf", bbox_inches="tight")
    plt.close(fig)


def plot_vs13_scatter() -> None:
    """Scatter plot of verified unseen Peugeot208 test speed predictions vs. ground truth."""
    true_kmh = np.array([34.0, 37.0, 43.0, 50.0, 57.0, 60.0, 64.0, 67.0, 71.0, 73.0])
    pred_tuned = np.array([63.8, 67.8, 88.2, 91.7, 92.9, 97.5, 90.1, 89.3, 122.0, 85.2])
    pred_len = np.array([13.6, 14.5, 18.9, 19.6, 19.9, 20.9, 19.3, 19.1, 26.1, 18.2])

    r_val = float(np.corrcoef(true_kmh, pred_tuned)[0, 1])

    fig, ax = plt.subplots(figsize=(3.45, 2.55))
    ax.plot([25, 125], [25, 125], linestyle="--", color="#555555", linewidth=0.9, label="Ideal ($y = x$)")
    ax.scatter(true_kmh, pred_tuned, color="#1f4e79", marker="o", s=30, label=f"Train-tuned ppm=38.95 ($r={r_val:.2f}$)")
    ax.scatter(true_kmh, pred_len, color="#c55a11", marker="^", s=30, label="Car-length ppm=182.13")

    ax.set_xlim(28, 80)
    ax.set_ylim(5, 130)
    ax.set_xlabel("Ground-Truth Speed (km/h)")
    ax.set_ylabel("Estimated Speed (km/h)")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=True, framealpha=0.92, edgecolor="#cccccc", fontsize=7.2)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT_DIR / "vs13_scatter.pdf", format="pdf", bbox_inches="tight")
    plt.close(fig)


def plot_pipeline_arch() -> None:
    """Clean two-column-width vector system architecture diagram."""
    fig, ax = plt.subplots(figsize=(7.0, 1.55))
    ax.set_xlim(0, 14.2)
    ax.set_ylim(0, 2.8)
    ax.axis("off")

    boxes = [
        (0.15, 0.85, 1.85, 1.15, "Video Input\n& YAML Config\n(seed, line, calib.)", "#edf2f8", "#1f4e79"),
        (2.45, 0.85, 2.15, 1.15, "Detector Stage\nYOLO11n (Dhaka-AI)\nor MOG2 Baseline", "#e8f0fe", "#1f4e79"),
        (5.05, 0.85, 2.05, 1.15, "Ignore-Region\nFilter\n(UA-DETRAC)", "#f3f4f6", "#4b5563"),
        (7.55, 0.85, 2.30, 1.15, "SORT Tracker\nKalman + Hungarian\n+ Majority Vote", "#e8f5e9", "#2e7d32"),
        (10.30, 1.48, 1.80, 1.05, "Line Counter\nDirected Cross\nNo Double-Count", "#fff3e0", "#c55a11"),
        (10.30, 0.25, 1.80, 1.05, "Speed Estimator\nGround Scale\n+ MA Smoothing", "#fce4ec", "#ad1457"),
        (12.50, 0.85, 1.55, 1.15, "Outputs\nVideo, CSV,\nChart, UI", "#edf2f8", "#1f4e79"),
    ]

    for x, y, w, h, text, fc, ec in boxes:
        rect = mpatches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.06,rounding_size=0.10",
            facecolor=fc,
            edgecolor=ec,
            linewidth=1.1,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.6, color="#111111")

    arrow_kw = dict(arrowstyle="-|>", color="#333333", lw=1.0, mutation_scale=10)
    arrows = [
        ((2.06, 1.425), (2.40, 1.425)),
        ((4.66, 1.425), (5.00, 1.425)),
        ((7.16, 1.425), (7.50, 1.425)),
        ((9.91, 1.60), (10.25, 1.95)),
        ((9.91, 1.25), (10.25, 0.80)),
        ((12.16, 1.95), (12.45, 1.60)),
        ((12.16, 0.80), (12.45, 1.25)),
    ]
    for start, end in arrows:
        ax.annotate("", xy=end, xytext=start, arrowprops=arrow_kw)

    fig.tight_layout(pad=0.1)
    fig.savefig(OUT_DIR / "pipeline_arch.pdf", format="pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_dhaka_ai_ap()
    plot_vs13_scatter()
    plot_pipeline_arch()
    print("Generated vector figures in", OUT_DIR)
