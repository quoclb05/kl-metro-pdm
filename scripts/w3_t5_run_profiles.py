"""W3 T5: continuous compressor runs (>= 60 min) outside failures, profiled and classified (G3 Q3).

Every run is listed with its overlap (official / unofficial / outside) so the criteria can be checked
against known leaks. Also an overview of Feb–Apr (fold 1) to judge drift vs an unreported slow leak.
Run from repo root:  python scripts/w3_t5_run_profiles.py
"""
import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import RAW, RUN_MIN, W1, cycles, minute_features  # noqa: E402
from src.data.cycle_features import cycle_features  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL, healthy_mask  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import in_intervals, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.viz import style as st  # noqa: E402

PAD = pd.Timedelta("24h")
PRE, POST = pd.Timedelta("6h"), pd.Timedelta("24h")   # same buffer as the evaluator
FILL = pd.Timedelta("30min")                           # fill-up from low pressure, excluded
SLOPE_MAX = 0.1                                        # bar/h; at or below = not rising
OVERVIEW = ("2020-02-01", "2020-04-20")


def overlaps(a, b, df):
    return bool(((df.start <= b) & (df.end >= a)).any())


def run_table(seg, raw, p_cut, oil_hi):
    """Failure-like = compressor loading but pressure not rising (after a 30-min fill-up), below cut-off, hot oil."""
    runs = seg[(seg["on"] == 1) & (seg["min"] >= RUN_MIN)]
    near = OFFICIAL.assign(start=OFFICIAL.start - PRE, end=OFFICIAL.end + POST)
    rows = []
    for r in runs.itertuples():
        x = raw.loc[r.start:r.end]
        p = x.loc[r.start + FILL:, "Reservoirs"].resample("1min").mean().dropna()
        slope = np.polyfit(np.arange(len(p)), p.to_numpy(), 1)[0] * 60 if len(p) > 1 else np.nan
        kind = ("official" if overlaps(r.start, r.end, OFFICIAL)
                else "unofficial" if overlaps(r.start, r.end, UNOFFICIAL)
                else "official_buffer" if overlaps(r.start, r.end, near) else "outside")
        not_rising = slope < SLOPE_MAX and p.median() < p_cut
        hot = x["Oil_temperature"].max() > oil_hi
        rows.append(dict(start=r.start, end=r.end, run_h=round(r.min / 60, 1), kind=kind,
                         p_plateau=round(p.median(), 2), slope_bar_h=round(slope, 3),
                         oil_max=round(x["Oil_temperature"].max(), 1), not_rising=not_rising, oil_high=hot,
                         klass="failure-like" if not_rising and hot else "other",
                         klass_no_oil="failure-like" if not_rising else "other"))
    return pd.DataFrame(rows)


def profile(r, m, f, seg, gaps, out, i):
    lo, hi = r.start - PAD, r.end + PAD
    x, y = m.loc[lo:hi], f.loc[lo:hi]
    idle = seg[(seg["on"] == 0) & (seg["min"] >= 1) & (seg["start"] >= lo) & (seg["start"] <= hi)]
    fig, ax = plt.subplots(4, 1, figsize=(st.WIDTH, 6.2), sharex=True)
    st.envelope(ax[0], x["Reservoirs"], st.SERIES[0])
    ax[0].set_ylabel("Áp suất bình chứa\n(bar)")
    ax[1].plot(x.index, x["duty60"], color=st.SERIES[0])
    ax[1].set_ylabel("Tỷ lệ chạy máy nén\n60 phút")
    ax[1].set_ylim(0, 1.05)
    st.envelope(ax[2], x["Oil_temperature"], st.SERIES[0])
    ax[2].set_ylabel("Nhiệt độ dầu\n(°C)")
    ax[3].scatter(idle["start"], idle["drop_bar_min"], s=3, color=st.SERIES[0], alpha=0.35,
                  label="Từng lần nghỉ")
    ax[3].plot(y.index, y["idle_drop"].where(y["load_run_min"] <= 60), color=st.SERIES[0], lw=1.0,
               label="Trung vị 60 phút")
    ax[3].set_ylabel("Tốc độ giảm áp khi nghỉ\n(bar/phút)")
    ax[3].legend(loc="best")
    for a in ax:
        st.shade(a, lo, hi, gaps, OFFICIAL, UNOFFICIAL, runs=[(r.start, r.end)])
        a.yaxis.set_label_coords(-0.075, 0.5)
    st.time_axis(ax[-1])
    st.panel_labels(ax)
    st.zone_legend(fig, ["run", "official", "unofficial", "gap"])
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    st.save(fig, out / f"t5_run_{i}_{r.start:%m%d}.png",
            f"Hình. Đợt máy nén chạy liên tục {r.start:%d/%m %H:%M} – {r.end:%d/%m %H:%M}/2020 "
            f"({r.run_h} giờ, xếp loại: {r.klass}), cửa sổ ±24 giờ. (a), (c): dải là min–max và đường "
            "là trung bình trong 30 phút; (d): mỗi điểm là một lần máy nén nghỉ.",
            "scripts/w3_t5_run_profiles.py")
    plt.close(fig)


def overview(m, f, gaps, runs, out):
    lo, hi = map(pd.Timestamp, OVERVIEW)
    x = pd.concat([m[["duty60", "Reservoirs", "Oil_temperature"]], f[["idle_drop", "fill_min"]]],
                  axis=1).loc[lo:hi].resample("6h").median()
    fold = load_folds().loc[1]
    labels = {"duty60": "Tỷ lệ chạy\nmáy nén 60 phút", "idle_drop": "Giảm áp khi nghỉ\n(bar/phút)",
              "fill_min": "Thời gian nạp\n(phút)", "Oil_temperature": "Nhiệt độ dầu\n(°C)"}
    fig, ax = plt.subplots(len(labels), 1, figsize=(st.WIDTH, 6.0), sharex=True)
    spans = [(r.start, r.end) for r in runs.itertuples()]
    for a, (c, lab) in zip(ax, labels.items()):
        a.plot(x.index, x[c], color=st.SERIES[0], marker="o", ms=1.8)
        a.set_ylabel(lab)
        a.yaxis.set_label_coords(-0.075, 0.5)
        st.shade(a, lo, hi, gaps, OFFICIAL, UNOFFICIAL, runs=spans)
        st.vline(a, fold.val_start, "Validation fold 1" if a is ax[0] else None)
        st.vline(a, fold.test_start, "Kiểm tra fold 1" if a is ax[0] else None)
    st.time_axis(ax[-1])
    st.panel_labels(ax)
    st.zone_legend(fig, ["run", "official", "unofficial", "gap"])
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    st.save(fig, out / "t5_overview_feb_apr.png",
            "Hình. Đặc trưng mức chu kỳ máy nén từ 01/02 đến 20/04/2020 (giai đoạn của Fold 1), "
            "trung vị mỗi 6 giờ. Đường đứng nét đứt: bắt đầu validation và bắt đầu tập kiểm tra của Fold 1.",
            "scripts/w3_t5_run_profiles.py")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(W3 / "t5"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    st.use()

    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    raw = raw[~in_intervals(raw.index, frozen)]
    seg = cycles(raw)
    m = minute_features(raw, seg)
    f = cycle_features(m, seg)

    hs = seg[healthy_mask(pd.DatetimeIndex(seg["start"]))]
    p_cut = hs.loc[(hs["on"] == 1) & (hs["min"] >= 1), "p1"].quantile(0.01)
    oil_hi = raw.loc[healthy_mask(raw.index), "Oil_temperature"].quantile(0.99)
    runs = run_table(seg, raw, p_cut, oil_hi)
    runs.to_csv(out / "t5_runs.csv", index=False)
    known = runs[runs.kind.isin(["official", "unofficial"])]
    check = known.groupby("kind")[["klass", "klass_no_oil"]].agg(lambda c: f"{(c == 'failure-like').sum()}/{len(c)}")
    for i, r in enumerate(runs[runs.kind == "outside"].itertuples(), 1):
        profile(r, m, f, seg, gaps, out, i)
    overview(m, f, gaps, runs, out)

    d = m["duty60"].resample("1D").median()
    periods = {"Feb 01-29": ("2020-02-01", "2020-02-29"), "Mar 01-11": ("2020-03-01", "2020-03-11"),
               "Mar 13-31": ("2020-03-13", "2020-03-31"), "Apr 01-17": ("2020-04-01", "2020-04-17")}
    lvl = pd.DataFrame({k: d.loc[a:b].describe()[["count", "50%", "25%", "75%"]] for k, (a, b) in periods.items()}).T
    lvl.to_csv(out / "t5_duty_levels.csv")
    outside = runs[runs.kind == "outside"]
    log_runs([dict(fold="all", seed="-", stage="data", model="run_profile", metric_main="n_runs_outside",
                   value=len(outside)),
              dict(fold="all", seed="-", stage="data", model="run_profile", metric_main="n_failure_like_outside_v3",
                   value=int((outside.klass == "failure-like").sum()))],
             "w3_t5", f"p_cut={p_cut:.2f};oil_hi={oil_hi:.1f};run_min={RUN_MIN};slope_max={SLOPE_MAX}")

    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(f"Criteria: pressure cut-off p1 1% = {p_cut:.2f} bar; oil 99% = {oil_hi:.1f} °C\n")
        print(runs.to_string(index=False))
        print("\nCriteria check on known leaks (failure-like / runs):\n", check.to_string())
        print("\nDaily median duty60 by period:\n", lvl.round(3).to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
