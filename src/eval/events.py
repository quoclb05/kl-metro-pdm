"""Event-based evaluation (G1 Appendix B, updated by G2 section 7)."""
import numpy as np
import pandas as pd

OUTCOMES = ["pre_onset", "timely", "late", "missed", "not_evaluable"]


def to_intervals(df, start="start", end="end"):
    return list(zip(pd.to_datetime(df[start]), pd.to_datetime(df[end])))


def overlap(a, b, intervals):
    """Total length of `intervals` inside [a, b]."""
    tot = pd.Timedelta(0)
    for x, y in intervals:
        tot += max(pd.Timedelta(0), min(b, y) - max(a, x))
    return tot


def in_intervals(index, intervals):
    m = np.zeros(len(index), dtype=bool)
    for a, b in intervals:
        m |= (index >= a) & (index <= b)
    return m


def merge_intervals(*lists):
    """Union of interval lists."""
    out = []
    for a, b in sorted(x for iv in lists for x in iv):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def masked_intervals(gaps, stable="30min", extra=()):
    """Data gaps + stable zone after each gap + extra intervals (e.g. unofficial leaks)."""
    return [(a, b + pd.Timedelta(stable)) for a, b in gaps] + list(extra)


def alert_episodes(alerts, G="30min"):
    """Merge alert points closer than G into episodes."""
    t = alerts.index[alerts.to_numpy(dtype=bool)]
    if len(t) == 0:
        return pd.DataFrame({"start": pd.DatetimeIndex([]), "end": pd.DatetimeIndex([])})
    new = np.r_[True, np.diff(t.values) >= np.timedelta64(pd.Timedelta(G))]
    g = pd.DataFrame({"t": t, "g": new.cumsum()}).groupby("g")["t"]
    return pd.DataFrame({"start": g.min().values, "end": g.max().values})


def evaluate_events(alerts, events, gaps, test_start, test_end, masks=(),
                    W="6h", B="24h", G="30min", L_req="2h", stable="30min", min_cov=0.5,
                    long_alert="24h", return_episodes=False):
    """alerts: bool Series on a DatetimeIndex; events: DataFrame with start/end;
    gaps, masks: lists of (start, end). Returns (per-event table, summary[, episodes with is_fa]).
    Coverage is checked separately on [s - W, s) for L_onset and on [s, e] for L_func (G3 2.3)."""
    W, B, L_req, long_alert = map(pd.Timedelta, (W, B, L_req, long_alert))
    H = pd.Timedelta("1h")
    test_start, test_end = pd.Timestamp(test_start), pd.Timestamp(test_end)

    a = alerts[(alerts.index >= test_start) & (alerts.index <= test_end)].astype(bool)
    a = a & ~in_intervals(a.index, masked_intervals(gaps, stable, masks))
    ep = alert_episodes(a, G)

    ev = to_intervals(events)
    rows = []
    for i, (s, e) in zip(events.get("id", range(1, len(ev) + 1)), ev):
        if e < test_start or s > test_end:
            continue
        lo = s - W
        cov_pre = 1 - overlap(lo, s, gaps) / (s - lo)
        cov_in = 1 - overlap(s, e, gaps) / (e - s)
        hit = ep[(ep["end"] >= lo) & (ep["start"] <= e)]
        t_a, L_on, L_fn, long_pre = pd.NaT, np.nan, np.nan, False
        if hit.empty:
            out = "missed" if cov_in >= min_cov else "not_evaluable"
        else:
            first = hit["start"].min()
            t_a, long_pre = max(first, lo), bool(first < s - long_alert)
            if t_a < s or cov_pre >= min_cov:
                L_on = (s - t_a) / H
            if cov_in >= min_cov:
                L_fn = (e - t_a) / H
            if t_a < s:
                out = "pre_onset"
            elif cov_in < min_cov:
                out = "not_evaluable"
            else:
                out = "timely" if e - t_a >= L_req else "late"
        rows.append(dict(id=i, s=s, e=e, cov_pre=round(cov_pre, 3), cov_in=round(cov_in, 3), t_a=t_a,
                         L_onset_h=L_on, L_func_h=L_fn, timely=bool(L_fn >= L_req / H),
                         long_pre_alert=long_pre, outcome=out))

    zones = [(s - W, e + B) for s, e in ev]
    is_fa = [not any(r.end >= x and r.start <= y for x, y in zones) for r in ep.itertuples()]
    data_days = (test_end - test_start - overlap(test_start, test_end, gaps)) / pd.Timedelta("1D")
    n_fa = int(sum(is_fa))
    summary = dict(n_episodes=len(ep), n_fa=n_fa, data_days=data_days,
                   fa_per_30d=30 * n_fa / data_days if data_days > 0 else np.nan)
    if return_episodes:
        return pd.DataFrame(rows), summary, ep.assign(is_fa=is_fa)
    return pd.DataFrame(rows), summary


def pooled_fa_rate(summaries):
    """FA per 30 days pooled over folds (total FA / total data days)."""
    return 30 * sum(s["n_fa"] for s in summaries) / sum(s["data_days"] for s in summaries)


def labels_available(y, t, delay):
    """Labels an online model may use at time t under label delay d."""
    return y[y.index <= pd.Timestamp(t) - pd.Timedelta(delay)]
