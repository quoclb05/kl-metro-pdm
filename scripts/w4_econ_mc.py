"""Econ v0.2: Monte Carlo of CF, CTP, CFA (RQ2) and net benefit of adding each detector to LPS (eq. 3', G4 3.6).

Detector outcomes come from the event tables behind main table v1 (official events, 3 h residuals).
Parameters are in configs/econ_params.yaml; placeholders are listed in the output and must be replaced.
Run from repo root:  python scripts/w4_econ_mc.py --policy a --folds 2 3 4
-> results/econ_v0.2/<site>_<policy>_F2-4/   (--q-esc 4 5: sensitivity on the escalation probability)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.econ import costs, params  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.paths import W3  # noqa: E402

T2A = ("t2a_events_3h.csv", "t2a_summary_3h.csv")
# (folder, events csv, summary csv, suffix that separates the two stage-1 models)
SOURCES = [(W3 / "t1", "t4_events.csv", "t4_summary.csv", ""),
           (W3 / "t2a", *T2A, "_cnn"),
           (ROOT / "results/w4/t2a_lgbm", *T2A, "_lgbm"),
           (W3 / "t2d", "t2d_events_3h.csv", "t2d_summary_3h.csv", "_cnn")]
KEEP = ("duty60", "IForest", "AE", "ECOD", "XGBOD")  # rows of main table v1
Q = [5, 50, 95]


def family(name):
    parts = name.split("_")
    return "_".join(parts[:-1]) if len(parts) > 1 and parts[-1][:1] == "s" and parts[-1][1:].isdigit() else name


def load_outcomes(events_def, folds):
    ev, fa = [], []
    for folder, e_csv, s_csv, sfx in SOURCES:
        e, s = pd.read_csv(folder / e_csv), pd.read_csv(folder / s_csv)
        for df in (e, s):
            df["detector"] = df.detector.str.replace("_res3h", f"_res3h{sfx}", regex=False)
        ev.append(e[(e.events_def == events_def) & e.fold.astype(str).isin(map(str, folds))])
        s = s[(s.events_def == events_def) & s.fold.astype(str).isin(map(str, folds))]
        fa.append(s.groupby("detector")[["n_fa", "data_days"]].sum())
    ev = pd.concat(ev).drop_duplicates(["detector", "fold", "id"])
    ev = ev[ev.outcome != "not_evaluable"]
    ev["d_h"] = (pd.to_datetime(ev.e) - pd.to_datetime(ev.s)) / pd.Timedelta("1h")
    ev["lead"] = ev.L_func_h.where(ev.outcome != "missed")
    fa = pd.concat(fa)
    return ev, fa[~fa.index.duplicated()]


def alerts(g, hours):
    """(L_func, hours to end of service) of each incident."""
    return list(zip(g.lead, costs.hours_to_close(pd.to_datetime(g.t_a), *hours)))


def qs(x):
    return dict(zip([f"P{q}" for q in Q], np.percentile(x, Q)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", choices=["porto", "hcmc"], default="porto")
    ap.add_argument("--policy", choices=["a", "b"], default="a")
    ap.add_argument("--baseline", default="LPS_inservice_x30")
    ap.add_argument("--folds", type=int, nargs="+", default=[2, 3, 4])
    ap.add_argument("--events-def", default="official")
    ap.add_argument("--n", type=int, default=100_000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--params", default=str(ROOT / "configs/econ_params.yaml"))
    ap.add_argument("--q-esc", type=float, nargs=2, default=None, metavar=("A", "B"), help="Beta(A, B) for q_esc")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    tag = f"F{min(args.folds)}-{max(args.folds)}"
    q = "q_esc~Beta({:g},{:g})".format(*args.q_esc) if args.q_esc else "q_esc~config"
    sfx = "_qesc{:g}-{:g}".format(*args.q_esc) if args.q_esc else ""
    out = Path(args.out or ROOT / f"results/econ_v0.2/{args.site}_{args.policy}_{tag}{sfx}")
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")
    out.mkdir(parents=True)

    table = params.load(args.params)
    hours = params.service_hours(args.params, args.site)
    if args.q_esc:
        table["q_esc"][args.site] = dict(dist="beta", a=args.q_esc[0], b=args.q_esc[1])
    ph = params.placeholders(table)
    p = params.sample(table, args.site, args.n, args.seed)

    unit = pd.DataFrame([{"item": k, **qs(v)} for k, v in
                         [("CF", costs.cf(p)), ("CTP", costs.ctp(p, args.policy)),
                          ("CFA", costs.cfa(p, args.policy)), ("escalation", costs.escalation(p))]])
    unit.to_csv(out / "unit_costs.csv", index=False)

    ev, fa = load_outcomes(args.events_def, args.folds)
    base = ev[ev.detector == args.baseline].set_index(["fold", "id"])
    if base.empty:
        sys.exit(f"baseline {args.baseline} not found")
    days = fa.loc[args.baseline, "data_days"]
    keys = base.index
    d = base.d_h.to_numpy()

    hour = pd.DataFrame([{"fold": f, "id": i, "D_h": round(dh, 2),
                          **qs(p["C_wear"] + p["q_esc"] * costs.escalation(p) / dh)}
                         for (f, i), dh in zip(keys, d)])
    hour.to_csv(out / "value_per_lead_hour.csv", index=False)

    rows = []
    for det, g in ev[ev.detector.str.startswith(KEEP)].groupby("detector"):
        g = g.set_index(["fold", "id"]).reindex(keys)
        if g.outcome.isna().any() or det not in fa.index:
            continue
        sav = costs.saving(p, d, alerts(base, hours), alerts(g, hours), args.policy)
        n_fa = fa.loc[det, "n_fa"]
        nb = sav - n_fa * costs.cfa(p, args.policy)
        rows.append({"detector": det, "family": family(det), "detected": int(g.lead.notna().sum()),
                     "n_fa": n_fa, "mean_nb": nb.mean(), **{f"nb_{k}": v for k, v in qs(nb).items()},
                     "p_nb_pos": (nb > 0).mean(), "nb_per_30d_P50": np.median(nb) * 30 / days,
                     "breakeven_fa_P50": np.median(sav / costs.cfa(p, args.policy))})
    nb = pd.DataFrame(rows)
    nb.to_csv(out / "net_benefit.csv", index=False)
    fam = nb.groupby("family").agg(seeds=("detector", "size"), detected=("detected", "mean"),
                                   n_fa=("n_fa", "mean"), nb_P50=("nb_P50", "mean"),
                                   nb_P5=("nb_P5", "mean"), nb_P95=("nb_P95", "mean"),
                                   p_nb_pos=("p_nb_pos", "mean")).round(2).sort_values("nb_P50", ascending=False)
    fam.to_csv(out / "net_benefit_by_family.csv")

    (out / "run_info.txt").write_text(
        f"site={args.site} policy={args.policy} baseline={args.baseline} folds={args.folds} "
        f"events={args.events_def} n={args.n} seed={args.seed} {q} W3={W3}\n"
        f"placeholders ({len(ph)}): {', '.join(ph)}\n", encoding="utf-8")
    log_runs([dict(fold=tag, seed=args.seed, stage="econ", model=f, metric_main="nb_P50", value=v)
              for f, v in fam.nb_P50.items()], "w4_econ_v0.2",
             f"site={args.site};policy={args.policy};n={args.n};{q}")
    if ph:
        print(f"WARNING: {len(ph)} placeholder parameters, results are not for reporting: {', '.join(ph)}")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(unit.round(0).to_string(index=False), "\n\n", fam.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
