"""W3: same alerts scored under three protocols, for the comparisons with Davari et al. (2021) and
Toribio et al. (2026) (G1 4.5 "nên có"; G2 2.3 "tái lập Toribio").

Detectors: the preset primary set (duty rule, in-service LPS x = 30 min, ECOD and IForest on cycle
features and on stage-1 residuals at 1 h) plus IForest on residuals at 3 h. Thresholds as in T1-T2.
1. Event-based (thesis): official events, W 6 h, B 24 h, unofficial intervals masked, pooled over folds.
2. Davari-like: all 16 intervals, no mask, a hit is an alert inside [s, e]; window 01/04-31/07/2020.
3. Toribio-like point-based: each test minute with data labelled 1 inside any of the 16 intervals;
   accuracy, precision, recall, specificity, F1.
Run from repo root:  python scripts/w3_protocols.py
"""
import argparse
import sys
from functools import partial
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t4_baselines import lps_inservice, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import TAU, score  # noqa: E402
from scripts.w3_t2a_residual_detectors import T6, residual_alerts  # noqa: E402
from scripts.w3_t2b_cycle_detectors import SEEDS, cycle_alerts, prepare  # noqa: E402
from src.data.events import ALL16, OFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import evaluate_events, in_intervals, masked_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import ECOD, IForest  # noqa: E402

DAVARI = (pd.Timestamp("2020-04-01"), pd.Timestamp("2020-07-31 23:59"))


def family(name):
    base, _, seed = name.rpartition("_s")
    return base if seed.isdigit() else name


def point_metrics(a, grid, label):
    p = a.reindex(grid, fill_value=False).astype(bool).to_numpy()
    tp, fp = int((p & label).sum()), int((p & ~label).sum())
    fn, tn = int((~p & label).sum()), int((~p & ~label).sum())
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, accuracy=(tp + tn) / len(p), precision=prec, recall=rec,
                specificity=tn / (tn + fp) if tn + fp else float("nan"),
                F1=2 * prec * rec / (prec + rec) if prec + rec else 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(W3 / "protocols"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    m, f, gaps, masks, ok = prepare()
    folds = load_folds()
    alerts = {f"duty60>={TAU}": m["duty60"] >= TAU, "LPS_inservice_x30": lps_inservice(m, gaps, 30),
              "ECOD_cycle": cycle_alerts(ECOD, f, ok, folds, gaps, masks)[0]}
    for k in SEEDS:
        alerts[f"IForest_cycle_s{k}"] = cycle_alerts(partial(IForest, seed=k), f, ok, folds, gaps, masks)[0]
    seeds = sorted({int(p.stem.split("_seed")[1].split("_")[0]) for p in T6.glob("fold4_seed*_test_pred.npz")})
    for h in ("1h", "3h"):
        for s in seeds:
            dets = [("IForest", partial(IForest, seed=s))] + ([("ECOD", ECOD)] if h == "1h" else [])
            for det, Det in dets:
                alerts[f"{det}_res{h}_s{s}"] = residual_alerts(f"{det}_res{h}_s{s}", Det, s, h, folds, gaps, masks)[0]

    # 1. event-based, thesis protocol
    e_all, s_all = zip(*[score(n, a, OFFICIAL, folds, gaps, masks) for n, a in alerts.items()])
    ev = summarise(pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True))
    ev = ev[ev.fold.astype(str) == "pooled"][["detector", "detected", "pre_onset", "timely_2h", "n_fa", "fa_per_30d"]]

    # 2. Davari-like
    rows = []
    for n, a in alerts.items():
        e, s = evaluate_events(a, ALL16, gaps, *DAVARI, W="1min")
        hit = e.outcome.isin(["pre_onset", "timely", "late"])
        rows.append(dict(detector=n, events=len(e), TP=int(hit.sum()), FN=int((e.outcome == "missed").sum()),
                         not_evaluable=int((e.outcome == "not_evaluable").sum()), FP=s["n_fa"],
                         recall=round(hit.mean(), 3), precision=round(hit.sum() / (hit.sum() + s["n_fa"]), 3)))
    dav = pd.DataFrame(rows)

    # 3. Toribio-like point-based over test minutes with data
    grid = pd.date_range(folds.test_start.min(), folds.test_end.max().floor("1min"), freq="1min")
    grid = grid[~in_intervals(grid, masked_intervals(gaps))]
    label = in_intervals(grid, to_intervals(ALL16))
    pt = pd.DataFrame([dict(detector=n, **point_metrics(a, grid, label)) for n, a in alerts.items()])

    tab = ev.merge(dav, on="detector", suffixes=("", "_davari")).merge(
        pt[["detector", "accuracy", "precision", "recall", "specificity", "F1"]], on="detector",
        suffixes=("_davari", "_point"))
    tab.insert(1, "family", tab.detector.map(family))
    fam = tab.drop(columns="detector").groupby("family", sort=False).agg(["min", "max"]).round(3)
    for name, df in (("protocols_by_detector", tab), ("davari_like", dav), ("toribio_point", pt)):
        df.to_csv(out / f"{name}.csv", index=False)
    fam.to_csv(out / "protocols_by_family.csv")
    log_runs([dict(fold="pooled", seed=r.detector.rpartition("_s")[2] if r.family != r.detector else 0, stage=2,
                   model=f"{r.family}|protocols", metric_main=c, value=round(getattr(r, c), 4))
              for r in tab.itertuples() for c in ("fa_per_30d", "recall_davari", "F1")],
             "w3_protocols", f"Davari window {DAVARI[0]:%Y-%m-%d} to {DAVARI[1]:%Y-%m-%d}; point labels = 16 intervals")
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(f"test minutes with data: {len(grid)}, labelled 1: {int(label.sum())}")
        print(tab.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
