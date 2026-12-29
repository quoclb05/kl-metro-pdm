"""W4 T7: oil-temperature rule of Jakobs et al. applied to MetroPT-3 with its threshold unchanged (G4 section 2).

Rule learned on the MetroPT-2 air leak (their Table 3, flowmeter removed): max oil temperature in a 30-min window
> 72.16 C, windows every 5 min. Nothing is fitted or tuned here.
Run from repo root (W3_RESULTS=results/w3_e8h):  python scripts/w4_t7_oil_rule.py --out results/w4/t7_oil_rule
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w2_t3_event_profiles import RAW, W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import score  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import load_metropt3  # noqa: E402
from src.eval.events import in_intervals, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.paths import W3  # noqa: E402

THR = 72.16
NAME = "oil_max30>72.16"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args().out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")

    frozen = to_intervals(pd.read_csv(W3 / "t1/frozen_segments.csv"), "start", "end")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()
    raw = load_metropt3(RAW)
    raw = raw[~in_intervals(raw.index, frozen)]
    oil = raw["Oil_temperature"].resample("5min", label="right", closed="right").max().rolling(6, min_periods=1).max()

    ev, sums = score(NAME, oil > THR, OFFICIAL, folds, gaps, masks)
    tab = summarise(ev, sums)
    out.mkdir(parents=True, exist_ok=True)
    ev.to_csv(out / "t7_events.csv", index=False)
    tab.to_csv(out / "t7_summary.csv", index=False)

    main_ev, main_s = ev[ev.fold > 1], sums[sums.fold > 1]
    m = dict(timely=int(main_ev.timely.sum()), early=int((main_ev.L_onset_h >= 0.5).sum()),
             fa_per_30d=round(30 * main_s.n_fa.sum() / main_s.data_days.sum(), 2),
             fa_per_30d_F14=round(30 * sums.n_fa.sum() / sums.data_days.sum(), 2))
    log_runs([dict(fold="F2-4", seed=0, stage=2, model=NAME, metric_main=k, value=v) for k, v in m.items()],
             "w4_t7_oil_rule", "threshold from Jakobs et al., MetroPT-2; official")
    print(ev[["fold", "id", "t_a", "L_onset_h", "L_func_h", "outcome"]].round(2).to_string(index=False))
    print(m, "| share of windows above threshold by month:")
    ok = oil.dropna()
    print((ok > THR).groupby(ok.index.to_period("M")).mean().round(3).to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
