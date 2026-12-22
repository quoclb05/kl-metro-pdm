"""MetroPT-2 out-of-sample check of the preset rules (G1 4.4 / G2: "có thể"): duty rule and in-service LPS.

No training: tau = 0.5 and the LPS start-up masks are the MetroPT-3 presets, applied unchanged.
Frozen spans are gaps, as in MetroPT-3. The air leak is the case study; the oil leak is a different
failure type and is reported apart (G2). Scored over the whole file and over the test period of
Jakobs et al. (from 2022-06-01), with lead time vs the first in-service LPS alert.
Run from repo root:  python scripts/w3_mt2_rule.py
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w2_t3_event_profiles import cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import STARTUP_X, lps_inservice  # noqa: E402
from scripts.w3_t1_rerun_t4 import TAU  # noqa: E402
from src.data.events import OFFICIAL_MT2  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import evaluate_events, in_intervals, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402

RAW = ROOT / "data/raw/metropt2/MetroPT2.csv"
GAPS = ROOT / "results/w1/mt2_gaps.csv"
JAKOBS_TEST = pd.Timestamp("2022-06-01")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(RAW))
    ap.add_argument("--out", default=str(ROOT / "results/mt2_rule"))
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} already has files; pick a new --out folder")
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(args.raw)
    frozen = find_frozen(raw)
    gaps = merge_intervals(to_intervals(pd.read_csv(GAPS), "gap_start", "gap_end"), frozen)
    raw = raw[~in_intervals(raw.index, frozen)]
    m = minute_features(raw, cycles(raw))
    lo, hi = m.index[0], m.index[-1]

    alerts = {f"duty60>={TAU}": m["duty60"] >= TAU,
              **{f"LPS_inservice_x{x}": lps_inservice(m, gaps, x) for x in STARTUP_X}}
    lps_first = {r.id: (a := alerts["LPS_inservice_x30"][r.start - pd.Timedelta("6h"):r.end])[a].index.min()
                 for r in OFFICIAL_MT2.itertuples()}

    rows, sums = [], []
    for period, start in (("all", lo), ("from 2022-06-01", JAKOBS_TEST)):
        for name, a in alerts.items():
            ev, s = evaluate_events(a, OFFICIAL_MT2, gaps, start, hi)
            ev.insert(0, "detector", name)
            ev.insert(0, "period", period)
            ev["type"] = OFFICIAL_MT2.set_index("id").loc[ev.id, "type"].to_numpy()
            ev["lps_first"] = ev.id.map(lps_first)
            ev["lead_vs_lps_h"] = (ev.lps_first - ev.t_a) / pd.Timedelta("1h")
            rows.append(ev)
            sums.append(dict(period=period, detector=name, **s))
    ev, sums = pd.concat(rows, ignore_index=True), pd.DataFrame(sums).round(2)
    ev.to_csv(out / "mt2_events.csv", index=False)
    sums.to_csv(out / "mt2_fa.csv", index=False)
    pd.DataFrame(frozen, columns=["start", "end"]).to_csv(out / "mt2_frozen.csv", index=False)

    log_runs([dict(fold=r.period, seed=0, stage=2, model=f"{r.detector}|MetroPT-2", metric_main="fa_per_30d",
                   value=r.fa_per_30d) for r in sums.itertuples()]
             + [dict(fold=r.period, seed=0, stage=2, model=f"{r.detector}|MetroPT-2 #{r.id} {r.type}",
                     metric_main="L_onset_h", value=r.L_onset_h) for r in ev.itertuples()],
             "w3_mt2_rule", f"tau={TAU} preset;no training;frozen spans={len(frozen)}")
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(f"Frozen spans: {len(frozen)}; minutes {lo} -> {hi}")
        print("\n", ev[["period", "detector", "id", "type", "t_a", "L_onset_h", "L_func_h", "lead_vs_lps_h",
                        "long_pre_alert", "outcome"]].to_string(index=False))
        print("\n", sums.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
