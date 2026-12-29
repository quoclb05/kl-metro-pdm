"""W4 T3: main results table v1 and per-event table (G4 3.1-3.4, Table 1 T3).

Official events. Detectors: LPS, duty rule, IForest / AE / ECOD on 3 h residuals (CNN-LSTM and LightGBM), XGBOD.
Early = L_onset >= 30 min; 0 < L_onset < 30 min = at onset. Metrics are computed per seed, then mean [min, max];
median lead times cover detected events only.
L_onset is capped at W = 6 h, so capped alerts are rebuilt to get the true start of the alert episode.
XGBOD has no Fold 1 (no event before its test); its alerts are not rebuilt, so a capped start stays empty.
Run from repo root (W3_RESULTS=results/w3_e8h):  python scripts/w4_t3_main_table.py --out results/w4/main_v1
"""
import argparse
import sys
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scripts.w3_t2a_residual_detectors as t2a  # noqa: E402
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import evaluate_events, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, ECOD, IForest  # noqa: E402
from src.paths import W3  # noqa: E402

W4 = ROOT / "results/w4"
EARLY_H, TIMELY_H, W_H = 0.5, 2.0, 6.0
HZ = "3h"
# label -> (events csv, summary csv, detector prefix)
SOURCES = {
    "LPS in service": (W3 / "t1/t4_events.csv", W3 / "t1/t4_summary.csv", "LPS_inservice_x30"),
    "Duty rule": (W3 / "t1/t4_events.csv", W3 / "t1/t4_summary.csv", "duty60>=0.5"),
    **{f"{d} / {s1}": (p / f"t2a_events_{HZ}.csv", p / f"t2a_summary_{HZ}.csv", f"{d}_res{HZ}_s")
       for s1, p in (("CNN-LSTM", W3 / "t2a"), ("LightGBM", W4 / "t2a_lgbm")) for d in ("IForest", "AE", "ECOD")},
    "XGBOD / CNN-LSTM": (W3 / f"t2d/t2d_events_{HZ}.csv", W3 / f"t2d/t2d_summary_{HZ}.csv", f"XGBOD_res{HZ}_s"),
}
STAGE1 = {"CNN-LSTM": W3 / "t6", "LightGBM": W4 / "t6_lgbm_pred"}
MODELS = {"IForest": lambda s: partial(IForest, seed=s), "AE": lambda s: partial(AE, seed=s), "ECOD": lambda s: ECOD}
METRICS = ["detected", "timely", "early", "med_L_onset", "med_L_func", "fa_per_30d"]


def load():
    ev, fa = [], []
    for label, (e_csv, s_csv, prefix) in SOURCES.items():
        e, s = (pd.read_csv(p).query("events_def == 'official'") for p in (e_csv, s_csv))
        s = s[s.fold.astype(str) != "pooled"]
        for df, sink in ((e, ev), (s, fa)):
            df = df[df.detector.str.startswith(prefix)].assign(label=label)
            sink.append(df.astype({c: int for c in ("fold", "id") if c in df}))
    return pd.concat(ev, ignore_index=True), pd.concat(fa, ignore_index=True)


def add_true_start(ev):
    """Uncapped start of the alert episode; rebuilt only where t_a = s - W."""
    ev["true_start"] = pd.to_datetime(ev.t_a)
    capped = ev.L_onset_h >= W_H - 1e-6
    ev.loc[capped, "true_start"] = pd.NaT
    fz = pd.read_csv(W3 / "t1/frozen_segments.csv")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(fz, "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()
    for (label, name), g in ev[capped & ~ev.label.str.startswith("XGBOD")].groupby(["label", "detector"]):
        det, s1 = label.split(" / ")
        seed = int(name.split("_s")[-1])
        t2a.T6 = STAGE1[s1]
        a, _ = t2a.residual_alerts(name, MODELS[det](seed), seed, HZ, folds, gaps, masks)
        for i, r in g.iterrows():
            f = folds.loc[r.fold]
            new, _, ep = evaluate_events(a, OFFICIAL, gaps, f.test_start, f.test_end, masks=masks, return_episodes=True)
            if new.set_index("id").t_a[r.id] != pd.Timestamp(r.t_a):
                sys.exit(f"{label} {name} event {r.id}: rebuilt alert differs from the saved table")
            s, e = pd.Timestamp(r.s), pd.Timestamp(r.e)
            ev.loc[i, "true_start"] = ep[(ep.end >= s - pd.Timedelta(hours=W_H)) & (ep.start <= e)].start.min()
    lead = (pd.to_datetime(ev.s) - ev.true_start) / pd.Timedelta("1h")
    ev["true_lead_h"] = lead.where(ev.L_onset_h.notna())  # event 1 has no data before onset
    return ev


def classify(r):
    if r.outcome != "pre_onset":
        return r.outcome
    return "early" if r.L_onset_h >= EARLY_H else "at_onset"


def per_seed(ev, fa, folds):
    e, f = ev[ev.fold.isin(folds)], fa[fa.fold.isin(folds)]
    key = ["label", "detector"]
    t = e.groupby(key).agg(n_folds=("fold", "nunique"), events=("id", "size"),
                           detected=("cls", lambda c: (~c.isin(["missed", "not_evaluable"])).sum()),
                           timely=("L_func_h", lambda x: (x >= TIMELY_H).sum()),
                           early=("cls", lambda c: (c == "early").sum()),
                           med_L_onset=("L_onset_h", "median"), med_L_func=("L_func_h", "median"))
    q = f.groupby(key)[["n_fa", "data_days"]].sum()
    t["fa_per_30d"] = 30 * q.n_fa / q.data_days
    return t[t.n_folds == len(folds)].reset_index()


def text(g, c, how="mean"):
    x = g[c].dropna()
    if x.empty:
        return "-"
    d = 0 if c in ("detected", "timely", "early") and x.nunique() == 1 else 2
    out = f"{x.agg(how):.{d}f}"
    return out if x.nunique() == 1 else f"{out} [{x.min():.2f}, {x.max():.2f}]"


def md(df):
    rows = [df.columns, ["---"] * df.shape[1], *df.astype(str).to_numpy()]
    return "\n".join("| " + " | ".join(r) + " |" for r in rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args().out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")

    ev, fa = load()
    ev["cls"] = ev.apply(classify, axis=1)
    ev = add_true_start(ev)
    out.mkdir(parents=True, exist_ok=True)

    long, wide = [], pd.DataFrame({"Detector": list(SOURCES)}).set_index("Detector")
    for tag, folds in (("F2-4", [2, 3, 4]), ("F1-4", [1, 2, 3, 4])):
        t = per_seed(ev, fa, folds)
        long.append(t.assign(folds=tag))
        for c in METRICS:
            wide[f"{c} {tag}"] = pd.Series({k: text(g, c) for k, g in t.groupby("label")})
    long = pd.concat(long, ignore_index=True)
    wide = wide.fillna("-").reset_index()
    wide = wide[["Detector", *[f"{c} {t}" for c in METRICS for t in ("F2-4", "F1-4")]]]

    cols = ["label", "detector", "fold", "id", "cls", "t_a", "true_start", "L_onset_h", "true_lead_h", "L_func_h"]
    ev[cols].to_csv(out / "events_by_seed.csv", index=False)
    long.to_csv(out / "main_by_seed.csv", index=False)
    wide.to_csv(out / "main_table.csv", index=False)

    rows = []
    for (label, i), g in ev.groupby(["label", "id"], sort=False):
        n = g.cls.value_counts()
        rows.append({"Detector": label, "Event": i, "Class (seeds)": ", ".join(f"{k} {v}" for k, v in n.items()),
                     **{k: text(g, c, "median") for k, c in (("Median L_onset (h)", "L_onset_h"),
                                                             ("Median true lead (h)", "true_lead_h"),
                                                             ("Median L_func (h)", "L_func_h"))}})
    per = pd.DataFrame(rows)
    per.to_csv(out / "event_table.csv", index=False)
    (out / "main_table.md").write_text(f"## Main table v1\n\n{md(wide)}\n\n## Per event\n\n{md(per)}\n", encoding="utf-8")

    m = long.groupby(["folds", "label"])[METRICS].mean()
    log_runs([dict(fold=f, seed="mean", stage=2, model=k, metric_main=c, value=round(r[c], 3))
              for (f, k), r in m.iterrows() for c in METRICS if np.isfinite(r[c])],
             "w4_t3_main_table", f"official;horizon={HZ};early>=30min;timely>=2h")
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        for tag in ("F2-4", "F1-4"):
            print(f"\n{tag}\n", wide[["Detector", *[c for c in wide if c.endswith(tag)]]].to_string(index=False))
        print("\n", per.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
