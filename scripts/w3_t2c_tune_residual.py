"""W3 T2(c): stage-2 hyperparameter tuning on stage-1 residuals, validation only.

Same pipeline as T2(a). For fold k, each config gets its threshold from the second halves of validation
1..k (budget 1 FA/30 days); the config is then chosen on those same halves by: most events detected,
then most pre-onset, then lowest FA, then the default config. Validation halves hold #1 (fold 2),
#2 (fold 3) and #3 (fold 4); fold 1 has no event, so it keeps the default unless the default breaks
the budget. Test is scored once, with the chosen config per fold, next to the default.
Run from repo root:  python scripts/w3_t2c_tune_residual.py --horizon 3h
"""
import argparse
import sys
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import score  # noqa: E402
from scripts.w3_t2a_residual_detectors import HZ, T6, fold_score  # noqa: E402
from scripts.w3_t2b_cycle_detectors import FA_BUDGET, GRID  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import evaluate_events, merge_intervals, pooled_fa_rate, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, LOF, PCA, IForest, pick_threshold  # noqa: E402

# family -> {config name: kwargs}; first entry is the T2(a) default
SPACE = {
    "IForest": {f"n{n}_m{m}": dict(n_estimators=n, max_samples=m)
                for n in (200, 100, 400) for m in ("auto", 1024, 4096)},
    "AE": {f"h{'-'.join(map(str, h))}": dict(hidden=h) for h in ((16, 4, 16), (8, 2, 8), (16, 8, 16), (32, 8, 32))},
    "LOF": {f"k{k}": dict(k=k) for k in (20, 10, 50, 100)},
    "PCA": {f"v{v}": dict(var=v) for v in (0.95, 0.8, 0.9, 0.99)},
}
CLS = {"IForest": IForest, "AE": AE, "LOF": LOF, "PCA": PCA}
SEEDED = {"IForest", "AE", "LOF"}


def val_eval(sc, mids, folds, k, t, gaps, masks):
    """Detections and FA at threshold t on validation second halves 1..k."""
    evs, sums = [], []
    for j in folds.loc[:k].index:
        ev, s = evaluate_events(sc[j] >= t, OFFICIAL, gaps, mids[j], folds.loc[j, "train_end"], masks=masks)
        evs.append(ev); sums.append(s)
    ev = pd.concat(evs, ignore_index=True)
    if ev.empty:  # fold 1 validation holds no event
        ev = pd.DataFrame({"outcome": pd.Series(dtype=str)})
    return dict(val_events=len(ev), val_detected=int(ev.outcome.isin(["pre_onset", "timely", "late"]).sum()),
                val_pre_onset=int((ev.outcome == "pre_onset").sum()), val_fa=round(pooled_fa_rate(sums), 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", choices=list(HZ), default="3h")
    ap.add_argument("--out", default=str(ROOT / "results/w3/t2c"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    fz = pd.read_csv(ROOT / "results/w3/t1/frozen_segments.csv")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(fz, "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()
    seeds = sorted({int(p.stem.split("_seed")[1].split("_")[0]) for p in T6.glob("fold4_seed*_test_pred.npz")})

    grid_rows, grid_rows_sel, alerts = [], [], {}
    for seed in seeds:
        for fam, space in SPACE.items():
            scores, thr = {}, {}
            for cfg, kw in space.items():
                Det = partial(CLS[fam], seed=seed, **kw) if fam in SEEDED else partial(CLS[fam], **kw)
                sc, mids = {}, {}
                for k, r in folds.iterrows():
                    sc[k], mids[k], _ = fold_score(k, seed, Det, args.horizon, r)
                scores[cfg] = sc
                for k in folds.index:
                    def fa(t, k=k):
                        return pooled_fa_rate([evaluate_events(sc[j] >= t, OFFICIAL, gaps, mids[j],
                                                               folds.loc[j, "train_end"], masks=masks)[1]
                                               for j in folds.loc[:k].index])
                    t = pick_threshold(GRID, fa, FA_BUDGET)
                    thr[cfg, k] = t
                    grid_rows.append(dict(seed=seed, family=fam, config=cfg, fold=k, threshold=t,
                                          **val_eval(sc, mids, folds, k, t, gaps, masks)))
                print(f"  seed {seed} {fam} {cfg} done")

            g = pd.DataFrame([r for r in grid_rows if r["seed"] == seed and r["family"] == fam])
            g["ok"] = g.val_fa <= FA_BUDGET
            g["is_default"] = g.config == next(iter(space))
            for tag in ("default", "tuned"):
                a = None
                for k, r in folds.iterrows():
                    gk = g[g.fold == k]
                    if tag == "default":
                        best = gk[gk.is_default].iloc[0]
                    else:
                        best = gk.sort_values(["ok", "val_detected", "val_pre_onset", "val_fa", "is_default"],
                                              ascending=[False, False, False, True, False]).iloc[0]
                    grid_rows_sel.append(dict(seed=seed, family=fam, version=tag, fold=k, config=best.config,
                                              threshold=best.threshold, val_detected=best.val_detected,
                                              val_events=best.val_events, val_pre_onset=best.val_pre_onset,
                                              val_fa=best.val_fa))
                    s = scores[best.config][k]
                    te = (s.index >= r.test_start) & (s.index <= r.test_end)
                    hit = (s >= best.threshold)[te]
                    a = hit if a is None else pd.concat([a, hit])
                alerts[f"{fam}_{tag}_s{seed}"] = a[~a.index.duplicated()]

    grid = pd.DataFrame(grid_rows)
    sel = pd.DataFrame(grid_rows_sel)
    e_all, s_all = zip(*[score(n, a, OFFICIAL, folds, gaps, masks) for n, a in alerts.items()])
    tab = summarise(pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True))
    rule = pd.read_csv(ROOT / "results/w3/t1/t4_summary.csv").query("detector == 'duty60>=0.5' and events_def == 'official'")
    tab = pd.concat([tab, rule[rule.columns.intersection(tab.columns)]], ignore_index=True)

    sfx = f"_{args.horizon}"
    grid.to_csv(out / f"t2c_val_grid{sfx}.csv", index=False)
    sel.to_csv(out / f"t2c_selected{sfx}.csv", index=False)
    tab.to_csv(out / f"t2c_summary{sfx}.csv", index=False)

    pooled = tab[tab.fold == "pooled"].copy()
    per = tab[tab.fold != "pooled"].astype({"fold": int})
    pooled = (pooled.merge(per[per.fold == 1].groupby("detector").n_fa.sum().rename("fa_fold1"), on="detector")
              .merge(per[per.fold > 1].groupby("detector").n_fa.sum().rename("fa_fold2_4"), on="detector"))
    pooled["family"] = pooled.detector.str.split("_").str[0]
    pooled["version"] = pooled.detector.str.split("_").str[1]
    stats = (pooled[pooled.version.isin(["default", "tuned"])]
             .groupby(["family", "version"])[["detected", "pre_onset", "fa_per_30d", "fa_fold1", "fa_fold2_4"]]
             .agg(["mean", "min", "max"]).round(2))
    stats.to_csv(out / f"t2c_stats{sfx}.csv")
    for (fam, ver), g in pooled[pooled.version.isin(["default", "tuned"])].groupby(["family", "version"]):
        log_runs([dict(fold="pooled", seed="-".join(map(str, seeds)), stage=2, model=f"{fam}|res{args.horizon}|{ver}",
                       metric_main=f"{c}_mean", value=round(g[c].mean(), 3))
                  for c in ("detected", "pre_onset", "fa_per_30d", "fa_fold1", "fa_fold2_4")],
                 "w3_t2c_tune", f"horizon={args.horizon};select=val second halves 1..k;"
                                f"order=ok,detected,pre_onset,fa,default;space={ {f: list(s) for f, s in SPACE.items()} }")
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 200):
        print("\nChosen configs:\n", sel[sel.version == "tuned"].pivot_table(
            index=["family", "seed"], columns="fold", values="config", aggfunc="first").to_string())
        print("\n", pooled[["detector", "detected", "pre_onset", "fa_per_30d", "fa_fold1", "fa_fold2_4"]]
              .to_string(index=False))
        print("\n", stats.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
