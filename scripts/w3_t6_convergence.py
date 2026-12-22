"""W3 T6: stage-1 convergence per fold and seed from the saved Keras histories (G3 2.5).

Run from repo root:  python scripts/w3_t6_convergence.py
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from src.viz import style as st  # noqa: E402



def load(t6, patience):
    rows = []
    for p in sorted(t6.glob("fold*_seed*_history.json")):
        fold, seed = (int(x) for x in p.stem.replace("fold", "").replace("_history", "").split("_seed"))
        h = json.loads(p.read_text(encoding="utf-8"))
        best = int(np.argmin(h["val_loss"]))
        rows.append(dict(fold=fold, seed=seed, epochs=len(h["loss"]), best_epoch=best + 1,
                         best_val_loss=round(h["val_loss"][best], 4),
                         converged=len(h["loss"]) - (best + 1) >= patience, hist=h))
    return pd.DataFrame(rows)


def plot(df, out, patience):
    folds = sorted(df.fold.unique())
    fig, ax = plt.subplots(1, len(folds), figsize=(st.WIDTH, 2.3), sharey=True)
    ax = np.atleast_1d(ax)
    for a, f in zip(ax, folds):
        for r in df[df.fold == f].itertuples():
            c = st.SERIES[r.seed % len(st.SERIES)]
            x = np.arange(1, r.epochs + 1)
            a.plot(x, r.hist["loss"], color=c, lw=0.8, ls="--", alpha=0.6)
            a.plot(x, r.hist["val_loss"], color=c, lw=1.0)
            a.plot(r.best_epoch, r.best_val_loss, "o", color=c, ms=3.5)
        a.set_title(f"Fold {f}", fontsize=8, loc="left")
        a.set_xlabel("Epoch")
        a.grid(axis="x", visible=False)
    ax[0].set_ylabel("Loss (MAE, thang chuẩn hóa)")
    seeds = sorted(df.seed.unique())
    handles = [Line2D([], [], color=st.SERIES[s % len(st.SERIES)], lw=1.2, label=f"Seed {s}") for s in seeds]
    handles += [Line2D([], [], color=st.INK2, lw=1.0, label="Validation"),
                Line2D([], [], color=st.INK2, lw=0.8, ls="--", label="Huấn luyện"),
                Line2D([], [], color=st.INK2, marker="o", ls="", ms=3.5, label="Val tốt nhất")]
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), bbox_to_anchor=(0.5, 1.06))
    fig.tight_layout()
    st.save(fig, out / "t6_convergence.png",
            "Hình. Đường cong loss của giai đoạn 1 (CNN-LSTM, cửa sổ 120 phút, lr 1e-3) theo fold và seed. "
            f"Nét liền: validation; nét đứt: huấn luyện; chấm: epoch có val_loss nhỏ nhất. Dừng sớm sau {patience} "
            "epoch không cải thiện; chưa dừng sớm = chưa hội tụ trong giới hạn epoch.",
            "scripts/w3_t6_convergence.py")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t6", default=str(W3 / "t6"))
    ap.add_argument("--patience", type=int, default=30, help="EarlyStopping patience of that run")
    args = ap.parse_args()
    t6 = Path(args.t6)
    st.use()
    df = load(t6, args.patience)
    plot(df, t6, args.patience)
    tab = df.drop(columns="hist")
    tab.to_csv(t6 / "t6_convergence.csv", index=False)
    print(tab.to_string(index=False))
    print(f"Saved -> {t6}")


if __name__ == "__main__":
    main()
