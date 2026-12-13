"""A3-A4: data gaps, LPS episodes, failure table and timeline for MetroPT-3 and MetroPT-2.

Outputs (results/w1/): {mt3,mt2}_gaps.csv, {mt3,mt2}_lps_episodes.csv, {mt3,mt2}_events.csv,
                       gaps_summary.csv, lps_summary.csv, fig_timeline_{mt3,mt2}.png
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.events import OFFICIAL, UNOFFICIAL, OFFICIAL_MT2  # noqa: E402

OUT = ROOT / "results" / "w1"
OUT.mkdir(parents=True, exist_ok=True)

GAP_S = 60          # gap = consecutive records > 60 s apart
STARTUP_MIN = 30    # LPS starting within 30 min after data resumes = startup LPS
MERGE = "5min"      # merge LPS episodes closer than 5 min
W_H, B_H = 6, 24    # look-back window before / buffer after a failure (h)

DATASETS = {
    "MT3": dict(path=ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv", step=10,
                events={"official": OFFICIAL, "unofficial": UNOFFICIAL},
                # maintenance dates from the UCI failure table (#2 "30Apr" is a typo for 30 May)
                maint={2: "2020-05-30 12:00", 3: "2020-06-08 16:00", 4: "2020-07-16 00:00"}),
    "MT2": dict(path=ROOT / "data/raw/metropt2/MetroPT2.csv", step=1,
                events={"official": OFFICIAL_MT2}, maint={}),
}


def load(path):
    df = pd.read_csv(path, usecols=["timestamp", "LPS"], parse_dates=["timestamp"])
    return df.sort_values("timestamp").reset_index(drop=True)


def find_gaps(ts):
    dt = ts.diff().dt.total_seconds()
    m = dt > GAP_S
    g = pd.DataFrame({"gap_start": ts.shift(1)[m].to_numpy(), "gap_end": ts[m].to_numpy()})
    g["hours"] = (g.gap_end - g.gap_start).dt.total_seconds() / 3600
    return g, dt.clip(upper=GAP_S).sum() / 86400  # gaps, operating days


def lps_episodes(ts, lps, gaps):
    on = lps.to_numpy().astype(bool)
    d = np.diff(np.r_[0, on.astype(int), 0])
    s, e = np.where(d == 1)[0], np.where(d == -1)[0] - 1
    ep = pd.DataFrame({"start": ts.to_numpy()[s], "end": ts.to_numpy()[e]})
    gap = ep.start.shift(-1) - ep.end
    grp = np.r_[0, np.cumsum((gap > pd.Timedelta(MERGE)).to_numpy()[:-1])]
    ep = ep.groupby(grp).agg(start=("start", "min"), end=("end", "max")).reset_index(drop=True)
    resume = np.r_[ts.iloc[0].to_datetime64(), gaps.gap_end.to_numpy()]
    i = np.searchsorted(resume, ep.start.to_numpy(), side="right") - 1
    ep["min_since_resume"] = (ep.start.to_numpy() - resume[i]) / np.timedelta64(1, "m")
    ep["startup"] = ep.min_since_resume <= STARTUP_MIN
    ep["duration_min"] = (ep.end - ep.start).dt.total_seconds() / 60
    return ep


def near_event(a, b, events):
    return any(a <= r.end + pd.Timedelta(hours=B_H) and b >= r.start - pd.Timedelta(hours=W_H)
               for ev in events.values() for r in ev.itertuples())


def event_table(ts, svc, cfg):
    rows = []
    for kind, ev in cfg["events"].items():
        for r in ev.itertuples():
            n_in = ((ts >= r.start) & (ts <= r.end)).sum()
            n_pre = ((ts >= r.start - pd.Timedelta(hours=W_H)) & (ts < r.start)).sum()
            exp_in = (r.end - r.start).total_seconds() / cfg["step"] + 1
            w = svc[(svc.start <= r.end) & (svc.end >= r.start - pd.Timedelta(hours=W_H))]
            first = w.start.min()
            rows.append(dict(kind=kind, id=r.id, type=r.type, start=r.start, end=r.end,
                             duration_h=round((r.end - r.start).total_seconds() / 3600, 2),
                             coverage_in_pct=round(min(100, 100 * n_in / exp_in), 1),
                             coverage_6h_before_pct=round(min(100, 100 * n_pre * cfg["step"] / (W_H * 3600)), 1),
                             lps_first_inservice=first,
                             lps_lag_min=round((first - r.start).total_seconds() / 60, 1) if pd.notna(first) else np.nan,
                             maintenance=cfg["maint"].get(r.id) if kind == "official" else None))
    return pd.DataFrame(rows)


def plot(name, ts, gaps, ep, cfg):
    num = mdates.date2num
    rows = ["Dữ liệu", "Sự cố chính thức"] + (["Khoảng không chính thức"] if "unofficial" in cfg["events"] else []) \
        + ["LPS khai thác", "LPS khởi động"]
    y = {k: len(rows) - 1 - i for i, k in enumerate(rows)}
    plt.rcParams.update({"font.size": 9.5})
    fig, ax = plt.subplots(figsize=(6.2, 0.38 * len(rows) + 0.75))
    t0, t1 = ts.iloc[0], ts.iloc[-1]
    ax.broken_barh([(num(t0), num(t1) - num(t0))], (y["Dữ liệu"] - .3, .6), color="#9bbbd4")
    big = gaps[gaps.hours >= 1]
    ax.broken_barh([(num(a), num(b) - num(a)) for a, b in zip(big.gap_start, big.gap_end)],
                   (y["Dữ liệu"] - .3, .6), color="white")
    for kind, row, col in [("official", "Sự cố chính thức", "#c0392b"),
                           ("unofficial", "Khoảng không chính thức", "#e59866")]:
        ev = cfg["events"].get(kind, pd.DataFrame())
        for i, r in enumerate(ev.itertuples()):
            ax.broken_barh([(num(r.start), max(num(r.end) - num(r.start), .6))], (y[row] - .3, .6), color=col)
            if kind == "official":
                near_next = i + 1 < len(ev) and (ev.start.iloc[i + 1] - r.start).days < 10
                near_prev = i > 0 and (r.start - ev.start.iloc[i - 1]).days < 10
                ha = "right" if near_next else "left" if near_prev else "center"
                ax.text(num(r.start), y[row] + .35, f"#{r.id}", fontsize=9, color=col, ha=ha)
                if r.id in cfg["maint"]:
                    ax.plot(num(pd.Timestamp(cfg["maint"][r.id])), y[row], marker="v", color="black", ms=6)
    for row, mask in [("LPS khai thác", ~ep.startup), ("LPS khởi động", ep.startup)]:
        ax.vlines(num(ep.loc[mask, "start"]), y[row] - .3, y[row] + .3, color="#34495e", lw=.8)
    ax.set_yticks(list(y.values()), list(y.keys()))
    ax.set_ylim(-.6, len(rows) - .2)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"T{mdates.num2date(x).month}"))
    ax.set_xlabel(f"Năm {t0.year}")
    ax.set_xlim(t0, t1)
    ax.grid(axis="x", alpha=.3)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / f"fig_timeline_{name.lower()}.png", dpi=200)
    plt.close(fig)


def main():
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
    gap_rows, lps_rows = [], []
    for name, cfg in DATASETS.items():
        df = load(cfg["path"])
        ts = df.timestamp
        gaps, op_days = find_gaps(ts)
        span_h = (ts.iloc[-1] - ts.iloc[0]).total_seconds() / 3600
        gaps.to_csv(OUT / f"{name.lower()}_gaps.csv", index=False)
        gap_rows.append(dict(dataset=name, n_gaps=len(gaps), n_gaps_over_1h=int((gaps.hours > 1).sum()),
                             n_gaps_over_24h=int((gaps.hours > 24).sum()),
                             total_gap_h=round(gaps.hours.sum(), 1),
                             pct_of_span=round(100 * gaps.hours.sum() / span_h, 1),
                             max_gap_h=round(gaps.hours.max(), 1), operating_days=round(op_days, 1)))

        ep = lps_episodes(ts, df.LPS, gaps)
        ep["near_event"] = [near_event(a, b, cfg["events"]) for a, b in zip(ep.start, ep.end)]
        ep.to_csv(OUT / f"{name.lower()}_lps_episodes.csv", index=False)
        svc = ep[~ep.startup]
        fa = svc[~svc.near_event]
        lps_rows.append(dict(dataset=name, episodes=len(ep), startup=int(ep.startup.sum()),
                             in_service=len(svc), in_service_near_event=int(svc.near_event.sum()),
                             in_service_false_alarm=len(fa),
                             false_alarms_per_30d=round(len(fa) / op_days * 30, 2)))

        evt = event_table(ts, svc, cfg)
        evt.to_csv(OUT / f"{name.lower()}_events.csv", index=False)
        plot(name, ts, gaps, ep, cfg)

        print(f"=== {name}")
        print("Largest gaps:\n" + gaps.nlargest(5, "hours").round({"hours": 1}).to_string(index=False))
        print("Events:\n" + evt.drop(columns=["end"]).to_string(index=False), "\n")

    gs, ls = pd.DataFrame(gap_rows), pd.DataFrame(lps_rows)
    gs.to_csv(OUT / "gaps_summary.csv", index=False)
    ls.to_csv(OUT / "lps_summary.csv", index=False)
    print("Gap summary:\n" + gs.to_string(index=False))
    print("\nLPS summary:\n" + ls.to_string(index=False))
    print("\nSaved ->", OUT)


if __name__ == "__main__":
    main()
