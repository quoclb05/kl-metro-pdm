"""W4 T6b: is there a learnable precursor before each incident? Exploratory, run after T6 (test set already seen).

Trains three networks on 180-min sequences of 18 cycle and sensor variables, per fold (2-4) and seed:
  lstm_ae, tcn_ae  autoencoders on healthy train data; score = reconstruction error of the last hour
  gru_clf          classifier of the 6 h before earlier leaks (official and unofficial)
Then compares each score, and single cycle features, in [s - 6 h, s - 30 min] with healthy windows of equal length.
  higher_pct  share of healthy windows (from the second half of validation on) that reach the pre-incident maximum
  min_fa      fewest false alarms in the test fold for an alert >= 30 min early, threshold chosen with hindsight
Finished runs are saved and skipped, so the script can be stopped and started again.
Run from repo root (W3_RESULTS=results/w3_e8h):  python scripts/w4_t6b_precursor.py [--models lstm_ae] [--seeds 0]
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from src.data.cycle_features import cycle_features  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL, healthy_mask  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import evaluate_events, in_intervals, masked_intervals, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.paths import W3  # noqa: E402

OUT = ROOT / "results/w4/t6b_precursor"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
WIN, BIN, STRIDE = 180, 5, 5        # minutes: input window, averaging bin, train stride
EPOCHS, PATIENCE, CLF_STEPS = 40, 6, 500
W, B, EARLY = pd.Timedelta("6h"), pd.Timedelta("24h"), pd.Timedelta("30min")
CYCLE_SIGNS = {"duty60": 1, "cycles_h": 1, "fill_min": 1, "idle_min": -1, "idle_drop": -1}  # leak direction
SENSORS = ["TP2", "TP3", "H1", "DV_pressure", "Motor_current", "Oil_temperature"]


class LSTMAE(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.enc, self.code = nn.LSTM(d, 64, batch_first=True), nn.Linear(64, 16)
        self.dec, self.out = nn.LSTM(16, 64, batch_first=True), nn.Linear(64, d)

    def forward(self, x):
        z = self.code(self.enc(x)[1][0][-1])
        return self.out(self.dec(z.unsqueeze(1).repeat(1, x.shape[1], 1))[0])


class TCNAE(nn.Module):
    def __init__(self, d):
        super().__init__()
        layers, c = [], d
        for q in (1, 2, 4, 8):
            layers += [nn.Conv1d(c, 48, 3, padding=q, dilation=q), nn.GELU(), nn.Dropout(0.1)]
            c = 48
        self.net = nn.Sequential(*layers, nn.Conv1d(48, 4, 1), nn.Conv1d(4, 48, 3, padding=1), nn.GELU(),
                                 nn.Conv1d(48, 64, 3, padding=2, dilation=2), nn.GELU(), nn.Conv1d(64, d, 1))

    def forward(self, x):
        return self.net(x.transpose(1, 2)).transpose(1, 2)


class GRUClf(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.gru, self.out = nn.GRU(d, 48, batch_first=True), nn.Sequential(nn.Dropout(0.3), nn.Linear(48, 1))

    def forward(self, x):
        return self.out(self.gru(x)[1][-1])[:, 0]


MODELS = {"lstm_ae": LSTMAE, "tcn_ae": TCNAE, "gru_clf": GRUClf}


def load_table():
    """Minute table: 8 cycle features, 6 sensors, 3 within-minute spreads, compressor state."""
    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    raw = raw[~in_intervals(raw.index, frozen)]
    seg = cycles(raw)
    m = minute_features(raw, seg)
    spread = raw[["TP2", "TP3", "Motor_current"]].resample("1min").std().add_suffix("_sd")
    x = pd.concat([cycle_features(m, seg), raw[SENSORS].resample("1min").mean(), spread, m[["comp_on"]]], axis=1)
    return x.asfreq("1min"), frozen


class Windows:
    """Scaled input windows; a window is identified by its end position (exclusive)."""

    def __init__(self, x, fit):
        lo, med, hi = (x[fit].quantile(q) for q in (0.05, 0.5, 0.95))
        z = ((x - med) / (hi - lo).clip(lower=1e-3)).clip(-6, 6).to_numpy("float32")
        bad = np.r_[0, np.cumsum(np.isnan(z).any(1))]
        ends = np.arange(WIN, len(z) + 1)
        self.z, self.ends = z, ends[bad[ends] == bad[ends - WIN]]

    def batch(self, ends):
        w = self.z[np.asarray(ends)[:, None] + np.arange(-WIN, 0)]
        return torch.from_numpy(w.reshape(len(ends), WIN // BIN, BIN, -1).mean(2)).to(DEVICE)


def train_ae(net, win, tr, va):
    opt = torch.optim.AdamW(net.parameters(), 2e-3)
    best, wait, state = np.inf, 0, None
    for epoch in range(EPOCHS):
        net.train()
        for b in np.array_split(np.random.permutation(tr), len(tr) // 256 + 1):
            x = win.batch(b)
            loss = (net(x) - x).abs().mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            vx = win.batch(va)
            val = (net(vx) - vx).abs().mean().item()
        if val < best - 1e-4:
            best, wait, state = val, 0, {k: v.clone() for k, v in net.state_dict().items()}
        else:
            wait += 1
        if wait >= PATIENCE:
            break
    net.load_state_dict(state)
    return f"{epoch + 1} epochs, val {best:.4f}"


def train_clf(net, win, pos, neg):
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-2)
    y = torch.cat([torch.ones(64), torch.zeros(192)]).to(DEVICE)
    for _ in range(CLF_STEPS):
        x = win.batch(np.r_[np.random.choice(pos, 64), np.random.choice(neg, 192)])
        loss = nn.functional.binary_cross_entropy_with_logits(net(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return f"{len(pos)} positive minutes, loss {loss.item():.3f}"


def run(name, seed, r, x, healthy):
    """Train on data before validation (AE) or before the test fold (classifier); score from mid-validation on."""
    torch.manual_seed(seed)
    np.random.seed(seed)
    idx, mid = x.index, r.val_start + (r.train_end - r.val_start) / 2
    win = Windows(x, (idx < r.val_start) & healthy)
    t = idx[win.ends - 1]
    h = np.r_[0, np.cumsum(~healthy)]
    ok = h[win.ends] == h[win.ends - WIN]
    net = MODELS[name](x.shape[1]).to(DEVICE)
    if name == "gru_clf":
        leaks = to_intervals(OFFICIAL) + to_intervals(UNOFFICIAL)
        before = in_intervals(t, [(s - W, s) for s, _ in leaks]) & ~in_intervals(t, [(s, e + B) for s, e in leaks])
        past = t < r.test_start
        info = train_clf(net, win, win.ends[past & before], win.ends[past & ok & ~before][::STRIDE])
    else:
        info = train_ae(net, win, win.ends[(t < r.val_start) & ok][::STRIDE],
                        win.ends[(t >= r.val_start) & (t < mid) & ok][::STRIDE])
    net.eval()
    ends, out = win.ends[t >= mid][::2], []
    with torch.no_grad():
        for b in np.array_split(ends, len(ends) // 2048 + 1):
            xb = win.batch(b)
            s = torch.sigmoid(net(xb)) if name == "gru_clf" else (net(xb) - xb)[:, -60 // BIN:].abs().mean((1, 2))
            out.append(s.cpu().numpy())
    return pd.Series(np.concatenate(out), index=idx[ends - 1]).asfreq("1min").ffill(limit=1), info


def compare(s, k, r, gaps, masks):
    """Pre-incident maximum of a score against healthy windows, and the hindsight false-alarm bound."""
    s = s.loc[r.val_start + (r.train_end - r.val_start) / 2:].rolling(10, min_periods=5).median()
    start = OFFICIAL.set_index("id").start[k]
    pre = s.loc[start - W:start - EARLY].dropna()
    zones = masked_intervals(gaps, extra=masks) + [(a - W, b + B) for a, b in to_intervals(OFFICIAL)]
    n = int((W - EARLY) / pd.Timedelta("1min"))
    ref = s.where(~in_intervals(s.index, zones)).rolling(n, min_periods=int(0.9 * n)).max().iloc[::n].dropna()
    best = np.inf
    for thr in np.unique(np.quantile(pre, np.linspace(0.3, 1, 20))):
        ev, summ = evaluate_events(s >= thr, OFFICIAL, gaps, r.test_start, r.test_end, masks=masks)
        if ev.set_index("id").L_onset_h.get(k, np.nan) >= EARLY / pd.Timedelta("1h"):
            best = min(best, summ["n_fa"])
    return dict(higher_pct=100 * (ref >= pre.max()).mean(), n_healthy_windows=len(ref), min_fa=best)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", choices=list(MODELS), default=list(MODELS))
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    args = ap.parse_args()
    (OUT / "scores").mkdir(parents=True, exist_ok=True)

    x, frozen = load_table()
    healthy = healthy_mask(x.index)
    folds = load_folds().loc[2:]
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    print(f"device {DEVICE}, table {x.shape}")

    for name in args.models:
        for seed in args.seeds:
            for k, r in folds.iterrows():
                f = OUT / f"scores/{name}_s{seed}_fold{k}.parquet"
                if f.exists():
                    continue
                t0 = time.time()
                s, info = run(name, seed, r, x, healthy)
                s.to_frame("score").to_parquet(f)
                res = compare(s, k, r, gaps, masks)
                log_runs([dict(fold=k, seed=seed, stage="precursor", model=name, metric_main=m, value=round(v, 2))
                          for m, v in res.items()], "w4_t6b_precursor", f"exploratory;win={WIN};{info}")
                print(f"{name} seed {seed} fold {k}: {time.time() - t0:.0f} s, {info}, "
                      f"higher_pct {res['higher_pct']:.0f}, min_fa {res['min_fa']}", flush=True)

    rows = [dict(signal=c, seed=0, event=k, **compare(sign * x[c], k, r, gaps, masks))
            for c, sign in CYCLE_SIGNS.items() for k, r in folds.iterrows()]
    for f in sorted((OUT / "scores").glob("*.parquet")):
        name, seed, k = f.stem.rsplit("_", 2)
        k = int(k[4:])
        rows.append(dict(signal=name, seed=int(seed[1:]), event=k,
                         **compare(pd.read_parquet(f).score.asfreq("1min"), k, folds.loc[k], gaps, masks)))
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "precursor.csv", index=False)
    show = t.groupby(["signal", "event"], sort=False)[["higher_pct", "min_fa"]].agg(["min", "max"]).round(1)
    show = show.unstack("event")
    with pd.option_context("display.width", 220, "display.max_columns", 30):
        print("\n", show.to_string())
    print(f"Saved -> {OUT}")


if __name__ == "__main__":
    main()
