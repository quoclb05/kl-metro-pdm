"""W3 T4: sensitivity of the duty rule to its threshold (G3 2.1).

Absolute rule: duty60 >= tau. Relative rule: duty60 - baseline >= delta, baseline = causal 7-day median.
Per threshold: detections, pre-onset, timely (2 h), median lead times, pooled FA/30 days (fold 1 vs 2-4),
and FA when the failure-like runs outside reports (T5) are masked (G3 Q3c).
Run from repo root:  python scripts/w3_t4_tau_curve.py
"""
import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import evaluate_events, in_intervals, merge_intervals, pooled_fa_rate, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.viz import style as st  # noqa: E402

TAUS = np.round(np.arange(0.20, 0.901, 0.05), 2)
DELTAS = np.round(np.arange(0.05, 0.601, 0.05), 2)
PRESET = 0.5
T5_RUNS = W3 / "t5/t5_runs.csv"


def score_threshold(alerts, folds, gaps, masks):
    ev, sums = [], []
    for f, r in folds.iterrows():
        e, s = evaluate_events(alerts, OFFICIAL, gaps, r.test_start, r.test_end, masks=masks)
        ev.append(e); sums.append(dict(fold=f, **s))
    return pd.concat(ev, ignore_index=True), pd.DataFrame(sums)


def summary_row(rule, thr, ev, s, s_run):
    hit = ev.outcome.isin(["pre_onset", "timely", "late"])
    return dict(rule=rule, threshold=thr, detected=int(hit.sum()), pre_onset=int((ev.outcome == "pre_onset").sum()),
                timely_2h=int((ev.L_func_h >= 2).sum()), long_pre_alert=int(ev.long_pre_alert.sum()),
                L_onset_med_h=ev.L_onset_h.median(), L_func_med_h=ev.L_func_h.median(),
                fa_per_30d=pooled_fa_rate(s.to_dict("records")),
                fa_fold1=int(s.loc[s.fold == 1, "n_fa"].sum()), fa_fold2_4=int(s.loc[s.fold > 1, "n_fa"].sum()),
                fa_per_30d_runs_masked=pooled_fa_rate(s_run.to_dict("records")))


def plot(tab, out):
    rules = [("absolute", "Ngưỡng tuyệt đối τ", PRESET), ("relative", "Ngưỡng tương đối δ (so với mức nền 7 ngày)", None)]
    fig, ax = plt.subplots(4, 2, figsize=(st.WIDTH, 7.2), sharex="col", sharey="row")
    for j, (rule, xlab, preset) in enumerate(rules):
        t = tab[tab.rule == rule]
        ax[0, j].plot(t.threshold, t.detected, marker="o", ms=3, color=st.SERIES[0], label="Phát hiện")
        ax[0, j].plot(t.threshold, t.pre_onset, marker="o", ms=3, color=st.SERIES[1], label="Trước khởi phát")
        ax[1, j].plot(t.threshold, t.fa_per_30d, marker="o", ms=3, color=st.SERIES[0], label="Theo báo cáo chính thức")
        ax[1, j].plot(t.threshold, t.fa_per_30d_runs_masked, marker="o", ms=3, color=st.SERIES[1],
                      label="Che 4 đợt giống sự cố (T5)")
        ax[2, j].plot(t.threshold, t.L_onset_med_h, marker="o", ms=3, color=st.SERIES[0])
        ax[3, j].plot(t.threshold, t.L_func_med_h, marker="o", ms=3, color=st.SERIES[0])
        ax[3, j].set_xlabel(xlab)
        for a in ax[:, j]:
            if preset is not None:
                a.axvline(preset, color=st.INK2, ls="--", lw=0.7)
    ax[0, 0].set_ylabel("Số sự cố (trên 4)")
    ax[0, 0].set_ylim(-0.2, 4.4)
    ax[1, 0].set_ylabel("Báo giả / 30 ngày\n(thang log)")
    ax[1, 0].set_yscale("log")
    ax[1, 0].yaxis.set_major_locator(FixedLocator([1, 3, 10, 30]))
    ax[1, 0].yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax[1, 0].yaxis.set_minor_locator(NullLocator())
    ax[1, 0].axhline(1, color=st.INK2, ls=":", lw=0.7)
    ax[2, 0].set_ylabel("L_onset trung vị (giờ)")
    ax[2, 0].axhline(0, color=st.INK2, lw=0.6)
    ax[3, 0].set_ylabel("L_func trung vị (giờ)")
    ax[3, 0].axhline(2, color=st.INK2, ls=":", lw=0.7)
    ax[0, 1].legend(loc="best")
    ax[1, 1].legend(loc="best")
    for a in ax.flat:
        a.grid(axis="x", visible=False)
    st.panel_labels(ax.T.flat)
    fig.tight_layout()
    st.save(fig, out / "t4_tau_curve.png",
            "Hình. Độ nhạy của quy tắc tỷ lệ chạy máy nén 60 phút theo ngưỡng, tập kiểm tra gộp 4 fold, "
            "mốc sự cố chính thức. Trái: ngưỡng tuyệt đối (đường đứt: τ = 0,5 đặt trước); phải: ngưỡng so với "
            "trung vị 7 ngày trước đó. (b), (f): thang log; đường chấm: ngân sách 1 báo giả/30 ngày và yêu cầu L_func ≥ 2 giờ. "
            "L_onset bị chặn ở 6 giờ.",
            "scripts/w3_t4_tau_curve.py")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(W3 / "t4"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    st.use()

    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    raw = raw[~in_intervals(raw.index, frozen)]
    m = minute_features(raw, cycles(raw))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    runs = pd.read_csv(T5_RUNS, parse_dates=["start", "end"]).query("kind == 'outside' and klass == 'failure-like'")
    masks_run = masks + to_intervals(runs)
    folds = load_folds()

    base = m["duty60"].rolling("7D", min_periods=1440).median().shift(1)
    rows = []
    for rule, grid, sig in [("absolute", TAUS, m["duty60"]), ("relative", DELTAS, m["duty60"] - base)]:
        for thr in grid:
            a = sig >= thr
            ev, s = score_threshold(a, folds, gaps, masks)
            _, s_run = score_threshold(a, folds, gaps, masks_run)
            rows.append(summary_row(rule, thr, ev, s, s_run))
    tab = pd.DataFrame(rows).round(3)
    tab.to_csv(out / "t4_tau_curve.csv", index=False)
    plot(tab, out)

    pre = tab[(tab.rule == "absolute") & (tab.threshold == PRESET)].iloc[0]
    log_runs([dict(fold="pooled", seed=0, stage=2, model=f"duty60>={PRESET}", metric_main=k, value=pre[k])
              for k in ("detected", "pre_onset", "fa_per_30d", "fa_per_30d_runs_masked")],
             "w3_t4_tau_curve", f"taus={TAUS[0]}-{TAUS[-1]};deltas={DELTAS[0]}-{DELTAS[-1]};baseline=7D median")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(tab.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
