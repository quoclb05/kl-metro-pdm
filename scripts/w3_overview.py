"""W3 overview: one table per experiment from whatever result files exist.

A missing or broken file is listed as such instead of stopping the run, so the report frame is
always complete. Stage 2: official events, pooled over folds 1-4 and over folds 2-4 (Fold 1 = cold
start, and the only folds where supervised detectors apply); stochastic detectors summarised over seeds.
Stage 1: mean skill vs persistence and Diebold-Mariano counts.
Run from repo root:  python scripts/w3_overview.py   -> <W3 results>/w3_overview.md
"""
import datetime
from pathlib import Path

import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402

# id, question, result file, command
EVENTS = [
    ("T1", "Duty rule and LPS baselines after frozen-data fix", "t1/t4_summary.csv",
     "python scripts/w3_t1_rerun_t4.py"),
    ("T2(b)", "Detectors on cycle-level features (no stage 1)", "t2b/t2b_summary.csv",
     "python scripts/w3_t2b_cycle_detectors.py"),
    *[(f"T2(a) {h}", f"Detectors on stage-1 residuals, horizon {h}, fit on own fold", f"t2a/t2a_summary_{h}.csv",
       f"python scripts/w3_t2a_residual_detectors.py --horizon {h}") for h in ("1h", "3h", "6h")],
    *[(f"T2(a) {h} exp", f"As T2(a) {h}, fit on validation 1..k pooled", f"t2a_fitexp/t2a_summary_{h}.csv",
       f"python scripts/w3_t2a_residual_detectors.py --horizon {h} --fit expanding") for h in ("1h", "3h", "6h")],
    ("T2(c) 3h", "Stage-2 hyperparameters tuned on validation", "t2c/t2c_summary_3h.csv",
     "python scripts/w3_t2c_tune_residual.py --horizon 3h"),
    *[(f"T2(d) {h}", f"Supervised XGBOD and LightGBM on residuals, horizon {h} (folds 2-4 only)",
       f"t2d/t2d_summary_{h}.csv", f"python scripts/w3_t2d_supervised.py --horizon {h}") for h in ("1h", "3h", "6h")],
    *[(f"T7 det {h}", f"Detectors on cycle-feature forecast residuals, horizon {h}", f"t7/t7_summary_{h}.csv",
       "python scripts/w3_t7_cycle_forecast.py") for h in ("1h", "3h", "6h")],
]
FORECASTS = [
    ("T6", "LightGBM vs CNN-LSTM, stage 1, with Diebold-Mariano", "t6_lgbm/t6_summary.csv", "t6_lgbm/t6_dm_counts.csv",
     "python scripts/w3_t6_lgbm_dm.py"),
    ("T7", "Forecasting cycle-level features (LightGBM) vs persistence", "t7/t7_skill_summary.csv", None,
     "python scripts/w3_t7_cycle_forecast.py"),
    ("T6 TCN", "TCN vs CNN-LSTM, stage 1, with Diebold-Mariano", "t6_tcn_dm/t6_tcn_skill_by_horizon.csv",
     "t6_tcn_dm/t6_tcn_dm_counts.csv", "python scripts/w3_t6_tcn_dm.py"),
]
PROTOCOLS = ("Protocols", "Same alerts scored under the thesis, Davari-like and Toribio-like protocols",
             "protocols/protocols_by_detector.csv", "python scripts/w3_protocols.py")
PROTO_COLS = ["detected", "timely_2h", "fa_per_30d", "TP", "FP", "recall_davari", "precision_davari",
              "precision_point", "recall_point", "F1"]
COLS = ["detected", "pre_onset", "n_fa", "fa_per_30d"]


def family(name):
    parts = name.split("_")
    return "_".join(parts[:-1]) if len(parts) > 1 and parts[-1][:1] == "s" and parts[-1][1:].isdigit() else name


def pooled_rows(t, folds=None, events_def="official"):
    """Pooled rows as written by the script (folds=None) or recomputed from per-fold rows."""
    if "events_def" in t:
        t = t[t.events_def == events_def]
    if folds is None:
        return t[t.fold.astype(str) == "pooled"]
    per = t[t.fold.astype(str).isin([str(f) for f in folds])]
    g = per.groupby("detector", sort=False)[["detected", "pre_onset", "n_fa", "data_days"]].sum()
    g["events"] = per.groupby("detector", sort=False).size()
    g["fa_per_30d"] = (30 * g.n_fa / g.data_days).round(2)
    return g.reset_index()


def by_family(rows):
    rows = rows.assign(family=rows.detector.map(family))
    g = rows.groupby("family", sort=False)
    out = g[COLS].agg(["mean", "min", "max"])
    out.columns = [f"{c}_{a}" for c, a in out.columns]
    out.insert(0, "n_seeds", g.size())
    if "events" in rows:
        out.insert(1, "events", g["events"].first())
    return out.round(2).reset_index()


def cell(row, c):
    lo, hi = row[f"{c}_min"], row[f"{c}_max"]
    return f"{lo:g}" if lo == hi else f"{row[f'{c}_mean']:g} ({lo:g}–{hi:g})"


def event_table(tab, title):
    ev = "events" in tab
    head = "| Detector | Seeds | " + ("Events | " if ev else "") + "Detected | Pre-onset | FA | FA/30 days |"
    lines = [f"*{title}*", "", head, "|" + "---|" * (head.count("|") - 1)]
    for _, r in tab.iterrows():
        lead = f"| {r['family']} | {r['n_seeds']} | " + (f"{r['events']:g} | " if ev else "")
        lines.append(lead + " | ".join(cell(r, c) for c in COLS) + " |")
    return lines + [""]


def md_table(df):
    if not isinstance(df.index, pd.RangeIndex):
        df = df.reset_index()
    cols = [" / ".join(map(str, c)) if isinstance(c, tuple) else str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(f"{v:.3g}" if isinstance(v, float) else str(v) for v in r) + " |")
    return lines + [""]


def section(path, cmd, build):
    if not path.exists():
        return "not run", ["**Status: not run.**", ""]
    try:
        body = build(path)
    except Exception as e:  # keep the frame even if one file is malformed
        return f"error: {e}", [f"**Status: error reading file** ({e}).", ""]
    when = datetime.datetime.fromtimestamp(path.stat().st_mtime)
    return f"done {when:%d/%m %H:%M}", [f"Status: done {when:%d/%m %H:%M}", "", *body]


def build_events(path):
    t = pd.read_csv(path)
    out = (event_table(by_family(pooled_rows(t)), "As written by the script (pooled over its folds)")
           + event_table(by_family(pooled_rows(t, folds=(2, 3, 4))), "Folds 2-4 only (Fold 1 excluded)"))
    if "events_def" in t and (t.events_def == "all16").any():
        out += event_table(by_family(pooled_rows(t, events_def="all16")),
                           "Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)")
    return out


def build_forecast(path, dm_rel):
    t = pd.read_csv(path, header=[0, 1], index_col=0) if "skill_summary" in path.name else pd.read_csv(path)
    body = md_table(t.round(3))
    if dm_rel and (W3 / dm_rel).exists():
        body += ["*Diebold-Mariano counts (a vs b; sig_a = a significantly better at 5%, HAC + HLN)*", "",
                 *md_table(pd.read_csv(W3 / dm_rel))]
    return body


def build_protocols(path):
    t = pd.read_csv(path)
    g = t.groupby("family", sort=False)
    out = g[PROTO_COLS].mean()
    out.insert(0, "n_seeds", g.size())
    return ["*Mean over seeds. Thesis: official events (detected, timely_2h, FA). Davari-like: 16 intervals, "
            "hit = any alert in [s, e] (TP, FP, recall, precision). Toribio-like: per-minute labels (point "
            "precision, recall, F1).*", "", *md_table(out.round(3))]


def main():
    lines = [f"# W3 overview (generated {datetime.datetime.now():%Y-%m-%d %H:%M})", "",
             "Official events unless stated. Range = min–max over seeds. Do not read a single seed as the result (G1).", ""]
    status, body = [], []
    for eid, question, rel, cmd in EVENTS:
        st, sec = section(W3 / rel, cmd, build_events)
        status.append((eid, st))
        body += [f"## {eid}: {question}", "", f"`{cmd}` → `{W3.relative_to(ROOT).as_posix()}/{rel}`", "", *sec]
    for eid, question, rel, dm_rel, cmd in FORECASTS:
        st, sec = section(W3 / rel, cmd, lambda p, d=dm_rel: build_forecast(p, d))
        status.append((eid, st))
        body += [f"## {eid}: {question}", "", f"`{cmd}` → `{W3.relative_to(ROOT).as_posix()}/{rel}`", "", *sec]
    eid, question, rel, cmd = PROTOCOLS
    st, sec = section(W3 / rel, cmd, build_protocols)
    status.append((eid, st))
    body += [f"## {eid}: {question}", "", f"`{cmd}` → `{W3.relative_to(ROOT).as_posix()}/{rel}`", "", *sec]
    lines += ["| Experiment | Status |", "|---|---|", *[f"| {e} | {s} |" for e, s in status], "", *body]
    (W3 / "w3_overview.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(f"{e:14s} {s}" for e, s in status))
    print(f"Saved -> {W3 / 'w3_overview.md'}")


if __name__ == "__main__":
    main()
