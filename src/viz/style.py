"""Shared figure style for the thesis: static PNG at A4 text width, captions kept outside the image."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.dates as mdates
import pandas as pd
from matplotlib.patches import Patch

WIDTH = 6.3                                    # inches, ~16 cm text width
SERIES = ["#257de0", "#f47230", "#00b894"]     # categorical slots 1-3 (CVD-validated set)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
ZONES = {
    "official": ("#ec4647", 0.15, "Sự cố chính thức"),
    "unofficial": ("#f2a600", 0.18, "Rò khí không chính thức"),
    "gap": ("#9e9e9e", 0.25, "Trống hoặc đóng băng"),
    "run": ("#6a4ce2", 0.15, "Đợt chạy liên tục"),
}


def use():
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "legend.fontsize": 7, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": INK2, "axes.linewidth": 0.6, "axes.labelcolor": INK,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.axisbelow": True, "axes.prop_cycle": mpl.cycler(color=SERIES),
        "lines.linewidth": 0.9, "scatter.edgecolors": "none",
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
    })


def shade(ax, lo, hi, gaps=(), official=None, unofficial=None, runs=()):
    """Context bands clipped to [lo, hi]."""
    spans = [("gap", a, b) for a, b in gaps] + [("run", a, b) for a, b in runs]
    for key, df in (("official", official), ("unofficial", unofficial)):
        if df is not None:
            spans += [(key, a, b) for a, b in zip(df.start, df.end)]
    for key, a, b in spans:
        if b >= lo and a <= hi:
            c, alpha, _ = ZONES[key]
            ax.axvspan(max(a, lo), min(b, hi), color=c, alpha=alpha, lw=0, zorder=0)
    ax.set_xlim(lo, hi)


def zone_legend(fig, keys, extra=()):
    """One legend for context bands (and extra handles) above the panels."""
    h = [Patch(color=ZONES[k][0], alpha=ZONES[k][1] + 0.15, lw=0, label=ZONES[k][2]) for k in keys]
    h += list(extra)
    fig.legend(handles=h, loc="upper center", ncol=len(h), bbox_to_anchor=(0.5, 1.0),
               handlelength=1.4, columnspacing=1.2)


def envelope(ax, s, color, win="30min", label=None):
    """Min-max band plus rolling mean: readable for cyclic signals."""
    r = s.rolling(win)
    ax.fill_between(s.index, r.min(), r.max(), color=color, alpha=0.25, lw=0)
    ax.plot(s.index, r.mean(), color=color, lw=0.8, label=label)


def time_axis(ax):
    loc = mdates.AutoDateLocator(minticks=4, maxticks=8)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(
        loc, formats=["%Y", "%m/%Y", "%d/%m", "%H:%M", "%H:%M", "%S"],
        zero_formats=["", "%Y", "%m/%Y", "%d/%m", "%H:%M", "%H:%M"],
        offset_formats=["", "%Y", "%Y", "%m/%Y", "%d/%m/%Y", "%d/%m/%Y"]))


def panel_labels(axes):
    for i, ax in enumerate(axes):
        ax.text(-0.08, 1.02, f"({chr(97 + i)})", transform=ax.transAxes, fontweight="bold",
                va="bottom", ha="left", color=INK)


def vline(ax, t, label=None, ls="--"):
    ax.axvline(pd.Timestamp(t), color=INK2, ls=ls, lw=0.7, zorder=1)
    if label:
        ax.text(pd.Timestamp(t), 1.0, f" {label}", transform=ax.get_xaxis_transform(),
                color=INK2, fontsize=6.5, va="bottom", ha="left")


def save(fig, path, caption, script):
    """PNG plus a caption file (title, source, script) for the Word document (G1 5.4-5.5)."""
    path = Path(path)
    fig.savefig(path)
    path.with_suffix(".txt").write_text(
        f"{caption}\nNguồn: tác giả tính từ MetroPT-3 (Davari et al., 2023). Script: {script}\n", encoding="utf-8")
