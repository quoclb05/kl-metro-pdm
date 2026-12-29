"""W4 T4: one-at-a-time sensitivity (tornado) of net benefit, to pick the parameters worth sourcing (G4 5, Q5a).

Each parameter is fixed at its P5 and at its P95 while the others keep their Monte Carlo draws; the bar is the
median net benefit (econ v0.2, eq. 3'). Ranking: swing / largest swing, averaged over policies and fold sets.
Run from repo root (W3_RESULTS=results/w3_e8h):  python scripts/w4_econ_tornado.py --out results/econ_v0.2/tornado_porto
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
from src.econ import costs, params  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.viz import style  # noqa: E402

CONFIG = ROOT / "configs/econ_params.yaml"
BASELINE = "LPS_inservice_x30"
CASES = [(p, f) for p in "ab" for f in ([2, 3, 4], [1, 2, 3, 4])]
POLICY = {"a": "Chính sách a (rút tàu ngay)", "b": "Chính sách b (cuối ngày)"}
LABELS = {"VTTS": "Giá trị thời gian", "w_s": "Trọng số kẹt tàu", "w_w": "Trọng số chờ", "N_on": "Khách trên tàu hỏng",
          "N_trip": "Khách mỗi chuyến", "h": "Giãn cách", "D_str": "Thời gian kẹt", "N_blk": "Khách bị chặn",
          "D_blk": "Trễ do chặn", "K": "Chuyến hủy do sự cố", "K_PM": "Chuyến hủy khi rút tàu",
          "T_act": "Thời gian rút tàu", "C_op": "Cứu hộ, sửa đột xuất",
          "C_corr": "Sửa rò khí", "C_PM": "Sửa có kế hoạch", "C_insp": "Kiểm tra sau báo giả",
          "C_wear": "Hao mòn máy nén", "C_comp": "Thay, đại tu máy nén", "q_esc": "Xác suất leo thang"}


def tornado(p, hours, detector, policy, folds):
    ev, fa = load_outcomes("official", folds)
    base = ev[ev.detector == BASELINE].set_index(["fold", "id"])
    det = ev[ev.detector == detector].set_index(["fold", "id"]).reindex(base.index)
    args = (base.d_h.to_numpy(), alerts(base, hours), alerts(det, hours), fa.loc[detector, "n_fa"], policy)
    mid = np.median(costs.net_benefit(p, *args))
    rows = []
    for k, v in p.items():
        lo, hi = np.percentile(v, [5, 95])
        nb = [np.median(costs.net_benefit({**p, k: np.full_like(v, x)}, *args)) for x in (lo, hi)]
        rows.append(dict(param=k, value_P5=lo, value_P95=hi, nb_at_P5=nb[0], nb_at_P95=nb[1], swing=abs(nb[1] - nb[0])))
    t = pd.DataFrame(rows).assign(policy=policy, folds=f"F{folds[0]}-{folds[-1]}", nb_median=mid)
    return t.assign(rel_swing=t.swing / t.swing.max())


def plot(t, order, out, title):
    style.use()
    fig, axes = plt.subplots(2, 2, figsize=(style.WIDTH, 5.2), sharey=True)
    y = np.arange(len(order))[::-1]
    for ax, ((pol, folds), g) in zip(axes.flat, t.groupby(["policy", "folds"], sort=False)):
        mid = g.nb_median.iloc[0] / 1e3
        g = g.set_index("param").loc[order, ["nb_at_P5", "nb_at_P95"]] / 1e3
        for c, color, lab in (("nb_at_P5", style.SERIES[0], "Tham số ở P5"), ("nb_at_P95", style.SERIES[1], "Tham số ở P95")):
            ax.barh(y, g[c] - mid, left=mid, height=0.65, color=color, label=lab)
        ax.axvline(mid, color=style.INK, lw=0.7)
        ax.axvline(0, color=style.INK2, lw=0.7, ls=":")
        ax.set_yticks(y, [f"{LABELS[k]} ({k})" for k in order])
        ax.set_title(f"{POLICY[pol]}, Fold {folds[1:].replace('-', '–')}", fontsize=8)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
    for ax in axes[1]:
        ax.set_xlabel("Lợi ích ròng trung vị (nghìn USD)")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.55, 1.03))
    fig.tight_layout()
    style.save(fig, out / "tornado.png", f"Độ nhạy của lợi ích ròng theo từng tham số ({title})",
               "scripts/w4_econ_tornado.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="duty60>=0.5")
    ap.add_argument("--site", choices=["porto", "hcmc"], default="porto")
    ap.add_argument("--n", type=int, default=100_000)
    ap.add_argument("--top", type=int, default=10, help="parameters shown in the figure")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")

    table = params.load(CONFIG)
    p = params.sample(table, args.site, args.n, seed=0)
    hours = params.service_hours(CONFIG, args.site)
    t = pd.concat([tornado(p, hours, args.detector, pol, f) for pol, f in CASES], ignore_index=True)
    rank = t.groupby("param").rel_swing.agg(["mean", "max"]).sort_values("mean", ascending=False)
    rank.insert(0, "status", [table[k]["status"] for k in rank.index])

    out.mkdir(parents=True, exist_ok=True)
    t.to_csv(out / "tornado.csv", index=False)
    rank.round(3).to_csv(out / "ranking.csv")
    plot(t, list(rank.index[:args.top]), out, f"{args.detector}, {args.site}")
    log_runs([dict(fold="all", seed=0, stage="econ", model=args.detector, metric_main=f"rel_swing_{k}", value=round(v, 3))
              for k, v in rank["mean"].items()], "w4_econ_tornado_v0.2", f"site={args.site};n={args.n};P5-P95;median NB")
    print(rank.round(2).to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
