"""W3 T5 follow-up: ML detectors when the failure-like runs outside reports are masked (G3 Q3).

Same alerts as T2(a) (thresholds chosen with the standard masks), scored twice on official events:
standard masks, and standard masks + the failure-like runs of T5. Only the scoring changes.
Run from repo root:  python scripts/w3_t5_mask_ml.py --horizon 3h   -> <W3>/t5_mask/
"""
import argparse
import sys
from functools import partial
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from scripts.w3_t2a_residual_detectors import HZ, residual_alerts  # noqa: E402
from scripts.w3_t4_tau_curve import T5_RUNS, score_threshold  # noqa: E402
from src.data.events import UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import merge_intervals, pooled_fa_rate, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, ECOD, LOF, PCA, IForest  # noqa: E402


def row(name, ev, s, s_run):
    return dict(detector=name, detected=int(ev.outcome.isin(["pre_onset", "timely", "late"]).sum()),
                pre_onset=int((ev.outcome == "pre_onset").sum()),
                fa_fold1=int(s.loc[s.fold == 1, "n_fa"].sum()), fa_fold2_4=int(s.loc[s.fold > 1, "n_fa"].sum()),
                fa_per_30d=pooled_fa_rate(s.to_dict("records")),
                fa_fold1_masked=int(s_run.loc[s_run.fold == 1, "n_fa"].sum()),
                fa_fold2_4_masked=int(s_run.loc[s_run.fold > 1, "n_fa"].sum()),
                fa_per_30d_masked=pooled_fa_rate(s_run.to_dict("records")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", choices=list(HZ), default="3h")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--out", default=str(W3 / "t5_mask"))
    args = ap.parse_args()
    out = Path(args.out)
    f_out = out / f"t5_mask_{args.horizon}.csv"
    if f_out.exists():
        sys.exit(f"{f_out} exists; choose another --out")
    out.mkdir(parents=True, exist_ok=True)

    fz = pd.read_csv(W3 / "t1/frozen_segments.csv")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(fz, "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    runs = pd.read_csv(T5_RUNS, parse_dates=["start", "end"]).query("kind == 'outside' and klass == 'failure-like'")
    masks_run = masks + to_intervals(runs)
    folds = load_folds()
    print(f"masked runs: {len(runs)}")

    rows = []
    for seed in args.seeds:
        for det, Det in [("ECOD", ECOD), ("PCA", PCA), ("IForest", partial(IForest, seed=seed)),
                         ("AE", partial(AE, seed=seed)), ("LOF", partial(LOF, seed=seed))]:
            name = f"{det}_res{args.horizon}_s{seed}"
            a, _ = residual_alerts(name, Det, seed, args.horizon, folds, gaps, masks)
            ev, s = score_threshold(a, folds, gaps, masks)
            _, s_run = score_threshold(a, folds, gaps, masks_run)
            rows.append(row(name, ev, s, s_run))
    tab = pd.DataFrame(rows).round(2)
    tab.to_csv(f_out, index=False)
    fam = tab.assign(family=tab.detector.str.rsplit("_", n=1).str[0]).groupby("family").mean(numeric_only=True).round(2)
    fam.to_csv(out / f"t5_mask_{args.horizon}_by_family.csv")
    log_runs([dict(fold="pooled", seed="-".join(map(str, args.seeds)), stage=2, model=f"{f}|res{args.horizon}|official",
                   metric_main=c, value=r[c]) for f, r in fam.iterrows() for c in ("fa_per_30d", "fa_per_30d_masked")],
             "w3_t5_mask_ml", f"horizon={args.horizon};masked_runs={len(runs)};thresholds=standard masks")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(fam.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
