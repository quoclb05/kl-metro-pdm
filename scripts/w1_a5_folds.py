"""A5: rolling-origin folds with embargo for MetroPT-3; MetroPT-2 as external test.

Outputs (results/w1/): folds_mt3.csv, fig_folds_mt3.png
"""
import sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402

OUT = ROOT / "results" / "w1"
OUT.mkdir(parents=True, exist_ok=True)
MT3 = ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv"

CUTS = ["2020-03-01", "2020-04-20", "2020-05-31", "2020-06-09"]  # test starts; each test holds 1 official failure
EMBARGO = pd.Timedelta(hours=7)   # max horizon 6 h + window 1 h (G1: >= H + window)
VAL = pd.Timedelta(days=14)       # validation = last 14 days of train


def make_folds(t0, t1):
    starts = [pd.Timestamp(c) for c in CUTS]
    ends = starts[1:] + [t1]
    rows = []
    for k, (ts, te) in enumerate(zip(starts, ends), 1):
        tr_end = ts - EMBARGO
        rows.append(dict(fold=k, train_start=t0, val_start=tr_end - VAL, train_end=tr_end,
                         test_start=ts, test_end=te))
    return pd.DataFrame(rows)


def count(ev, a, b):
    return int(((ev.start < b) & (ev.end > a)).sum())


def hours(ts, a, b):
    d = ts[(ts >= a) & (ts < b)].diff().dt.total_seconds().clip(upper=60)
    return round(d.sum() / 3600, 1)


def main():
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
    ts = pd.read_csv(MT3, usecols=["timestamp"], parse_dates=["timestamp"]).timestamp.sort_values()
    f = make_folds(ts.iloc[0], ts.iloc[-1] + pd.Timedelta(seconds=1))
    for part, a, b in [("fit", "train_start", "val_start"), ("val", "val_start", "train_end"),
                       ("test", "test_start", "test_end")]:
        f[f"{part}_h"] = [hours(ts, r[a], r[b]) for _, r in f.iterrows()]
        f[f"{part}_off"] = [count(OFFICIAL, r[a], r[b]) for _, r in f.iterrows()]
        f[f"{part}_unoff"] = [count(UNOFFICIAL, r[a], r[b]) for _, r in f.iterrows()]
    f.to_csv(OUT / "folds_mt3.csv", index=False)
    print(f.to_string(index=False))

    # overlap check: no event may span the embargo boundary into both train and test
    for _, r in f.iterrows():
        for name, ev in [("official", OFFICIAL), ("unofficial", UNOFFICIAL)]:
            x = ev[(ev.start < r.train_end) & (ev.end > r.test_start)]
            if len(x):
                print(f"WARNING fold {r.fold}: {name} {x.id.tolist()} spans train/test boundary")

    num = mdates.date2num
    plt.rcParams.update({"font.size": 9.5})
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    for _, r in f.iterrows():
        y = len(f) - r.fold
        ax.broken_barh([(num(r.train_start), num(r.val_start) - num(r.train_start))], (y - .3, .6), color="#9bbbd4")
        ax.broken_barh([(num(r.val_start), num(r.train_end) - num(r.val_start))], (y - .3, .6), color="#4a7fa8")
        ax.broken_barh([(num(r.test_start), num(r.test_end) - num(r.test_start))], (y - .3, .6), color="#e59866")
    for ev, col, lw, ls in [(OFFICIAL, "#c0392b", 1.4, "-"), (UNOFFICIAL, "#7f8c8d", .7, ":")]:
        for r in ev.itertuples():
            ax.axvline(num(r.start), color=col, lw=lw, ls=ls)
    ax.legend(handles=[Patch(color="#9bbbd4", label="Train"), Patch(color="#4a7fa8", label="Validation"),
                       Patch(color="#e59866", label="Test"), Line2D([], [], color="#c0392b", lw=1.4, label="Sự cố chính thức"),
                       Line2D([], [], color="#7f8c8d", lw=.7, ls=":", label="Không chính thức")],
              loc="upper center", bbox_to_anchor=(.5, -.38), ncol=5, frameon=False, fontsize=9,
              handlelength=1.2, columnspacing=1)
    ax.set_yticks(range(len(f)), [f"Fold {k}" for k in f.fold[::-1]])
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"T{mdates.num2date(x).month}"))
    ax.set_xlabel(f"Năm {f.train_start.min().year}")
    ax.set_xlim(f.train_start.min(), f.test_end.max())
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_folds_mt3.png", dpi=200)
    print("\nMT2: external test only (2 failures, 2022), not split into folds.")
    print("Saved ->", OUT)


if __name__ == "__main__":
    main()
