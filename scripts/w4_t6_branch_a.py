"""W4 T6: branch A, one attempt: AE and IForest on 3 h residuals with k-of-n alerts and a cooldown (G4 section 2).

Protocol and success criterion: configs/w4_branch_a.yaml, committed before the test stage.
Run from repo root (W3_RESULTS=results/w3_e8h):
  python scripts/w4_t6_branch_a.py select   # validation only -> results/w4/t6_branch_a/selected.csv
  python scripts/w4_t6_branch_a.py test     # once, with the committed selection
"""
import argparse
import itertools
import sys
from functools import partial
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scripts.w3_t2a_residual_detectors as t2a  # noqa: E402
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from scripts.w3_t2b_cycle_detectors import GRID  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import evaluate_events, merge_intervals, pooled_fa_rate, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, IForest  # noqa: E402
from src.paths import W3  # noqa: E402

CFG = yaml.safe_load((ROOT / "configs/w4_branch_a.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "results/w4/t6_branch_a"
STAGE1 = {"cnn": W3 / "t6", "lgbm": ROOT / "results/w4/t6_lgbm_pred"}
MODELS = {"AE": AE, "IForest": IForest}
CANDIDATES = [CFG["primary"], *CFG["secondary"]]
TEST_FOLDS = [2, 3, 4]


def policy(score, thr, k, n, cooldown_h):
    """Alert when k of the last n minutes are above thr; with a cooldown, one alert then silence."""
    a = (score >= thr).astype(int).rolling(n, min_periods=1).sum() >= k
    if cooldown_h == 0:
        return a
    out, wait = pd.Series(False, index=a.index), pd.Timedelta(hours=cooldown_h)
    on, i = a.index[a], 0
    while i < len(on):
        out[on[i]] = True
        i = on.searchsorted(on[i] + wait)
    return out


def scores(cand, seed, folds):
    det, s1 = cand.split("_")
    t2a.T6 = STAGE1[s1]
    return {k: t2a.fold_score(k, seed, partial(MODELS[det], seed=seed), CFG["horizon"], r)[:2] for k, r in folds.iterrows()}


def context():
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(pd.read_csv(W3 / "t1/frozen_segments.csv"), "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    return load_folds(), gaps, masks


def summary(events):
    ev = pd.concat(events)
    return dict(early=int((ev.L_onset_h >= CFG["criterion"]["early_min_h"]).sum()) if len(ev) else 0,
                timely=int(ev.timely.sum()) if len(ev) else 0, lead=ev.L_func_h.sum() if len(ev) else 0.0)


def select():
    folds, gaps, masks = context()
    settings = list(itertools.product(GRID, CFG["grid"]["k_of_n"], CFG["grid"]["cooldown_h"]))
    rows = []
    for cand, seed in itertools.product(CANDIDATES, CFG["seeds"]):
        sc = scores(cand, seed, folds)
        val = {}
        for (thr, (k, n), cd), j in itertools.product(settings, folds.index):
            s, mid = sc[j]
            s = s[s.index <= folds.loc[j, "train_end"]]
            val[thr, k, n, cd, j] = evaluate_events(policy(s, thr, k, n, cd), OFFICIAL, gaps, mid,
                                                    folds.loc[j, "train_end"], masks=masks)
        for f in TEST_FOLDS:
            t = []
            for thr, (k, n), cd in settings:
                res = [val[thr, k, n, cd, j] for j in folds.loc[:f].index]
                t.append(dict(threshold=thr, k=k, n=n, cooldown_h=cd, val_fa_per_30d=pooled_fa_rate([r[1] for r in res]),
                              **{f"val_{m}": v for m, v in summary([r[0] for r in res]).items()}))
            t = pd.DataFrame(t)
            t["within_budget"] = t.val_fa_per_30d <= CFG["fa_budget_per_30d"]
            best = t.sort_values(["within_budget", "val_early", "val_timely", "val_lead", "val_fa_per_30d", "threshold", "n"],
                                 ascending=[False, False, False, False, True, True, True]).iloc[0]
            rows.append(dict(candidate=cand, seed=seed, fold=f, **best))
        print(f"{cand} seed {seed} done")
    OUT.mkdir(parents=True, exist_ok=True)
    sel = pd.DataFrame(rows)
    sel.to_csv(OUT / "selected.csv", index=False)
    print(sel.round(2).to_string(index=False))


def test():
    folds, gaps, masks = context()
    sel = pd.read_csv(OUT / "selected.csv")
    crit, events, rows = CFG["criterion"], [], []
    for (cand, seed), g in sel.groupby(["candidate", "seed"], sort=False):
        sc, res = scores(cand, seed, folds), []
        for r in g.itertuples():
            f = folds.loc[r.fold]
            a = policy(sc[r.fold][0], r.threshold, r.k, r.n, r.cooldown_h)
            ev, s = evaluate_events(a, OFFICIAL, gaps, f.test_start, f.test_end, masks=masks)
            res.append((ev.assign(candidate=cand, seed=seed, fold=r.fold), s))
        events += [e for e, _ in res]
        m = summary([e for e, _ in res])
        fa = pooled_fa_rate([s for _, s in res])
        rows.append(dict(candidate=cand, seed=seed, early=m["early"], timely=m["timely"], n_fa=sum(s["n_fa"] for _, s in res),
                         fa_per_30d=round(fa, 2), passed=m["early"] >= crit["early_events"] and fa <= crit["max_fa_per_30d"]))
    t = pd.DataFrame(rows)
    pd.concat(events).to_csv(OUT / "test_events.csv", index=False)
    t.to_csv(OUT / "test_summary.csv", index=False)
    log_runs([dict(fold="F2-4", seed=r.seed, stage=2, model=r.candidate, metric_main=c, value=getattr(r, c))
              for r in t.itertuples() for c in ("early", "timely", "fa_per_30d", "passed")],
             "w4_t6_branch_a", "configs/w4_branch_a.yaml;official")
    print(t.to_string(index=False))
    for cand, ok in t.groupby("candidate", sort=False).passed.all().items():
        print(f"{cand}{' (primary)' if cand == CFG['primary'] else ''}: {'PASSED' if ok else 'NOT PASSED'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["select", "test"])
    stage = ap.parse_args().stage
    done = OUT / ("selected.csv" if stage == "select" else "test_summary.csv")
    if done.exists():
        sys.exit(f"{done} exists; branch A is run once")
    select() if stage == "select" else test()


if __name__ == "__main__":
    main()
