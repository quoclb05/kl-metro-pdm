"""W2 T3 + T8: one profile page per MetroPT-3 failure (24h before to 24h after)."""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.load import load_metropt3  # noqa: E402

RAW = ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv"
W1 = ROOT / "results/w1"
PAD = pd.Timedelta("24h")
W = pd.Timedelta("6h")
BREAK = pd.Timedelta("60s")
LOAD_A = 4.0
RUN_MIN = 60


def loading(raw):
    """Compressor loading: intake valve open (COMP == 0) and motor under load."""
    return (raw["COMP"] == 0) & (raw["Motor_current"] > LOAD_A)


def cycles(raw):
    """Loading/idle segments of the compressor."""
    on = loading(raw).astype(int)
    t = raw.index.to_series()
    seg = ((on.diff() != 0) | (t.diff() > BREAK)).cumsum()
    g = pd.DataFrame({"t": t, "on": on, "p": raw["Reservoirs"], "seg": seg}).groupby("seg")
    s = g.agg(start=("t", "first"), end=("t", "last"), on=("on", "first"),
              p0=("p", "first"), p1=("p", "last"))
    s["min"] = (s["end"] - s["start"]).dt.total_seconds() / 60 + 1 / 6
    s["drop_bar_min"] = (s["p1"] - s["p0"]) / s["min"]
    return s


def minute_features(raw, seg):
    """Minute bins labelled at their right edge, so a value is stamped when it is known (causal)."""
    rs = dict(rule="1min", label="right", closed="left")
    m = raw[["TP3", "Reservoirs", "Motor_current", "Oil_temperature"]].resample(**rs).mean()
    m["comp_on"] = loading(raw).astype(float).resample(**rs).mean()
    m["LPS"] = raw["LPS"].resample(**rs).max()
    m["duty30"] = m["comp_on"].rolling(30, min_periods=15).mean()
    m["duty60"] = m["comp_on"].rolling(60, min_periods=30).mean()
    starts = seg.loc[seg["on"] == 1, "start"].dt.ceil("1min").value_counts()
    m["cycles_h"] = starts.reindex(m.index, fill_value=0).rolling(60, min_periods=30).sum()
    return m


def shade(ax, lo, hi, gaps):
    for _, r in OFFICIAL.iterrows():
        ax.axvspan(r.start, r.end, color="tab:red", alpha=0.15, lw=0)
    for _, r in UNOFFICIAL.iterrows():
        ax.axvspan(r.start, r.end, color="tab:orange", alpha=0.15, lw=0)
    for a, b in gaps:
        if b >= lo and a <= hi:
            ax.axvspan(a, b, color="grey", alpha=0.3, lw=0)
    ax.set_xlim(lo, hi)


def profile(ev, m, seg, raw_t, gaps, meta, out):
    s, e = ev.start, ev.end
    lo, hi = s - PAD, e + PAD
    x = m.loc[lo:hi]
    sg = seg[(seg["start"] >= lo) & (seg["start"] <= hi)]
    load, idle = sg[sg["on"] == 1], sg[(sg["on"] == 0) & (sg["min"] >= 1)]

    fig, ax = plt.subplots(7, 1, figsize=(13, 17), sharex=True)
    ax[0].plot(x.index, x["TP3"], lw=0.7, label="TP3")
    ax[0].plot(x.index, x["Reservoirs"], lw=0.7, label="Reservoirs")
    ax[0].set_ylabel("bar"); ax[0].legend(loc="lower left")
    ax[1].plot(x.index, x["Motor_current"], lw=0.7); ax[1].set_ylabel("Motor_current (A)")
    ax[2].plot(x.index, x["duty30"], lw=0.8, label="30 min")
    ax[2].plot(x.index, x["duty60"], lw=0.8, label="60 min")
    ax[2].set_ylabel("Compressor duty"); ax[2].legend(loc="upper left")
    ax[3].plot(x.index, x["Oil_temperature"], lw=0.7); ax[3].set_ylabel("Oil temp (°C)")
    ax[4].step(x.index, x["LPS"], lw=0.8, where="post"); ax[4].set_ylabel("LPS")
    ax5 = ax[5]
    ax5.scatter(load["start"], load["min"], s=4, label="fill time")
    ax5.scatter(idle["start"], idle["min"], s=4, label="idle time")
    ax5.set_ylabel("min"); ax5.set_yscale("log"); ax5.legend(loc="upper left")
    ax5b = ax5.twinx()
    ax5b.plot(x.index, x["cycles_h"], color="k", lw=0.7); ax5b.set_ylabel("cycles/h")
    ax[6].scatter(idle["start"], idle["drop_bar_min"], s=4)
    ax[6].set_ylabel("Idle pressure drop (bar/min)")

    for a in ax:
        shade(a, lo, hi, gaps)
        a.axvline(s - W, color="k", ls=":", lw=0.8)
        if pd.notna(meta.maintenance):
            a.axvline(pd.Timestamp(meta.maintenance), color="tab:purple", ls="--", lw=1)
    fig.suptitle(f"MetroPT-3 failure #{ev.id}: {s:%Y-%m-%d %H:%M} – {e:%Y-%m-%d %H:%M}\n"
                 "red = official, orange = unofficial, grey = data gap, "
                 "dotted = s − 6h, purple dashed = maintenance")
    fig.tight_layout()
    fig.savefig(out / f"t3_failure_{ev.id}.png", dpi=110)
    plt.close(fig)

    run = seg[(seg["on"] == 1) & (seg["min"] >= RUN_MIN)
              & (seg["end"] >= s - W) & (seg["start"] <= e + W)]
    inside = raw_t[(raw_t >= s) & (raw_t <= e)]
    after = raw_t[raw_t > e]
    gap_after = next((b for a, b in gaps if a <= e + pd.Timedelta("30min") and b > e), None)
    return dict(
        id=ev.id, s=s, e=e,
        first_data_in=inside.min(), last_data_in=inside.max(),
        next_data_after_e=after.min(),
        data_stops_after_e=gap_after is not None,
        run_start=run["start"].min(), run_end=run["end"].max(),
        run_h=round(run["min"].sum() / 60, 1),
        maintenance=meta.maintenance,
        lps_first_inservice=meta.lps_first_inservice,
        coverage_in_pct=meta.coverage_in_pct,
        coverage_6h_before_pct=meta.coverage_6h_before_pct,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/w2/t3"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(RAW)
    gaps = list(zip(*[pd.to_datetime(pd.read_csv(W1 / "mt3_gaps.csv")[c]) for c in ("gap_start", "gap_end")]))
    meta = pd.read_csv(W1 / "mt3_events.csv").query("kind == 'official'").set_index("id")
    seg = cycles(raw)
    m = minute_features(raw, seg)

    rows = [profile(ev, m, seg, raw.index, gaps, meta.loc[ev.id], out) for ev in OFFICIAL.itertuples()]
    tab = pd.DataFrame(rows)
    tab.to_csv(out / "t3_failure_summary.csv", index=False)
    print(tab.T.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
