"""W4 T4: break-even escalation probability as a function of compressor cost (G4 5, Q5c).

For each C_comp, the smallest q_esc at which adding the detector to LPS pays off: with net benefit > 0 in 50%
and in 95% of the Monte Carlo draws of the other parameters. Net benefit is linear in q_esc for a given draw.
Run from repo root (W3_RESULTS=results/w3_e8h):  python scripts/w4_econ_breakeven.py --out results/econ_v0.2/breakeven_porto
"""
import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w4_econ_mc import alerts, load_outcomes  # noqa: E402
from scripts.w4_econ_tornado import BASELINE, CASES, CONFIG, POLICY  # noqa: E402
from src.econ import costs, params  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.viz import style  # noqa: E402

COMP = np.linspace(0, 60_000, 31)
SHARE = (0.5, 0.95)


def breakeven(p, hours, detector, policy, folds):
    ev, fa = load_outcomes("official", folds)
    base = ev[ev.detector == BASELINE].set_index(["fold", "id"])
    det = ev[ev.detector == detector].set_index(["fold", "id"]).reindex(base.index)
    args = (base.d_h.to_numpy(), alerts(base, hours), alerts(det, hours), fa.loc[detector, "n_fa"], policy)
    rows = []
    for c in COMP:
        nb0, nb1 = (costs.net_benefit({**p, "C_comp": np.full_like(p["C_comp"], c), "q_esc": np.full_like(p["q_esc"], q)},
                                      *args) for q in (0.0, 1.0))
        root = np.where(nb1 > nb0, -nb0 / (nb1 - nb0), np.where(nb0 > 0, 0, np.inf))  # per draw: NB > 0 above this q
        rows.append(dict(C_comp=c, **{f"q_{s:.0%}": np.clip(np.quantile(root, s), 0, None) for s in SHARE}))
    return pd.DataFrame(rows).assign(policy=policy, folds=f"F{folds[0]}-{folds[-1]}")


def plot(t, p, out, title):
    style.use()
    fig, axes = plt.subplots(1, 2, figsize=(style.WIDTH, 2.9), sharey=True)
    box = [np.percentile(p[k], [5, 95]) for k in ("C_comp", "q_esc")]
    for ax, (pol, g) in zip(axes, t.groupby("policy")):
        ax.fill_between(box[0] / 1e3, *box[1], color=style.INK2, alpha=0.13, lw=0, label="Vùng P5–P95 hiện tại")
        for (folds, f), color in zip(g.groupby("folds", sort=False), style.SERIES):
            for s, ls in zip(SHARE, ("-", "--")):
                ax.plot(f.C_comp / 1e3, f[f"q_{s:.0%}"], color=color, ls=ls,
                        label=f"Fold {folds[1:].replace('-', '–')}, có lợi ở {s:.0%} mô phỏng")
        ax.set_title(POLICY[pol], fontsize=8)
        ax.set_xlabel("Chi phí thay, đại tu máy nén (nghìn USD)")
        ax.set_xlim(COMP[0] / 1e3, COMP[-1] / 1e3)
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("Xác suất leo thang hòa vốn")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.53, 1.17))
    fig.tight_layout()
    style.save(fig, out / "breakeven.png", f"Đường hòa vốn theo chi phí máy nén và xác suất leo thang ({title}); "
               "phía trên đường là có lợi", "scripts/w4_econ_breakeven.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="duty60>=0.5")
    ap.add_argument("--site", choices=["porto", "hcmc"], default="porto")
    ap.add_argument("--n", type=int, default=100_000)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")

    p = params.sample(params.load(CONFIG), args.site, args.n, seed=0)
    hours = params.service_hours(CONFIG, args.site)
    t = pd.concat([breakeven(p, hours, args.detector, pol, f) for pol, f in CASES], ignore_index=True)
    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / "breakeven.csv", index=False)
    plot(t, p, out, f"{args.detector}, {args.site}")

    at = t[t.C_comp.isin([10_000, 30_000, 50_000])]
    log_runs([dict(fold=r.folds, seed=0, stage="econ", model=args.detector, metric_main=f"breakeven_q50_C{r.C_comp:.0f}",
                   value=round(r[f"q_{SHARE[0]:.0%}"], 3)) for _, r in at.iterrows()],
             "w4_econ_breakeven", f"site={args.site};n={args.n}")
    print(at.round(3).to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
