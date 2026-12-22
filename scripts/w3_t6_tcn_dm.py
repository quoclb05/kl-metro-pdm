"""W3 T6 (G1 week 3, "TCN if time allows"): TCN vs CNN-LSTM for stage 1.

Both trained by w2_t1_stage1_fix.py with the same data, folds, window, seeds and early stopping
(--arch cnn_lstm / tcn). Skill vs persistence from each run's t1_metrics.csv (healthy test windows);
Diebold-Mariano on absolute errors, same seed paired, rows matched by time (HAC lag H + HLN, and
non-overlapping). d = |e_CNN-LSTM| - |e_TCN| > 0 means TCN is better.
Run from repo root:  python scripts/w3_t6_tcn_dm.py
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w3_t2a_residual_detectors import HZ, to_time  # noqa: E402
from src.eval.dm import dm_hac, dm_nonoverlap  # noqa: E402
from src.log import log_runs  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cnn", default=str(W3 / "t6"))
    ap.add_argument("--tcn", default=str(W3 / "t6_tcn"))
    ap.add_argument("--out", default=str(W3 / "t6_tcn_dm"))
    args = ap.parse_args()
    cnn, tcn, out = Path(args.cnn), Path(args.tcn), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    met = pd.concat({a: pd.read_csv(d / "t1_metrics.csv").query("subset == 'healthy'")
                     for a, d in (("CNN-LSTM", cnn), ("TCN", tcn))}, names=["arch"]).reset_index("arch")
    skill = met.pivot_table(index=["horizon", "variable"], columns="arch", values="skill_mae", aggfunc="mean").round(4)
    skill_sd = met.groupby(["arch", "horizon"]).skill_mae.agg(["mean", "std"]).round(4)

    rows = []
    for p in sorted(tcn.glob("fold*_seed*_test_pred.npz")):
        q = cnn / p.name
        if not q.exists():
            continue
        fold, seed = int(p.stem[4]), int(p.stem.split("_seed")[1].split("_")[0])
        zt, zc = np.load(p), np.load(q)
        it = pd.Series(np.arange(len(zt["t"])), index=to_time(zt["t"]))
        ic = pd.Series(np.arange(len(zc["t"])), index=to_time(zc["t"]))
        both = it.index.intersection(ic.index)
        a, b = it[both].to_numpy(), ic[both].to_numpy()
        ok = zt["healthy"][a] & zc["healthy"][b]
        for h in HZ:
            for j, v in enumerate(zt["targets"]):
                jc = list(zc["targets"]).index(v)
                truth = zt[f"true_{h}"][a, j]
                d = (np.abs(zc[f"pred_{h}"][b, jc] - truth) - np.abs(zt[f"pred_{h}"][a, j] - truth))[ok]
                st, pv, n = dm_hac(d, HZ[h])
                st2, pv2, n2 = dm_nonoverlap(d, HZ[h])
                rows.append(dict(fold=fold, seed=seed, horizon=h, variable=v, n=n, matched=round(len(both) / len(it), 4),
                                 mean_d=d.mean(), dm_hac=st, p_hac=pv, dm_nonoverlap=st2, p_nonoverlap=pv2))
    dm = pd.DataFrame(rows)
    tcn_better = dm.mean_d > 0
    counts = (dm.assign(tcn_better=tcn_better, sig_tcn=(dm.p_hac < 0.05) & tcn_better,
                        sig_cnn=(dm.p_hac < 0.05) & ~tcn_better,
                        sig_tcn_nonoverlap=(dm.p_nonoverlap < 0.05) & tcn_better,
                        sig_cnn_nonoverlap=(dm.p_nonoverlap < 0.05) & ~tcn_better)
              .groupby("horizon")[["tcn_better", "sig_tcn", "sig_cnn", "sig_tcn_nonoverlap", "sig_cnn_nonoverlap"]].sum()
              .assign(tests=dm.groupby("horizon").size()))
    skill.to_csv(out / "t6_tcn_skill.csv")
    skill_sd.to_csv(out / "t6_tcn_skill_by_horizon.csv")
    dm.to_csv(out / "t6_tcn_dm.csv", index=False)
    counts.to_csv(out / "t6_tcn_dm_counts.csv")
    log_runs([dict(fold="all", seed="0-1-2", stage=1, model="TCN vs CNN-LSTM", metric_main=f"dm_sig_{c}_{h}",
                   value=int(r[c])) for h, r in counts.iterrows() for c in ("sig_tcn", "sig_cnn")],
             "w3_t6_tcn_dm", "DM HAC lag H + HLN, |e|, healthy test windows, same seed paired")
    with pd.option_context("display.width", 200):
        print(skill_sd.to_string(), "\n\n", skill.to_string(), "\n\n", counts.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
