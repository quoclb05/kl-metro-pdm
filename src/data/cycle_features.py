"""Compressor cycle-level features per minute (G2 2.5, G3 2.5). All causal."""
import pandas as pd

CYCLE = ["duty30", "duty60", "cycles_h", "load_run_min", "fill_min", "idle_min", "idle_drop", "oil_trend"]


def _at_end(seg, col, index, win="60min"):
    """Rolling median of a per-segment value, known once the segment ends."""
    s = pd.Series(seg[col].to_numpy(), index=seg["end"].dt.ceil("1min")).sort_index()
    r = s.rolling(win).median()
    return r[~r.index.duplicated(keep="last")].reindex(index)


def cycle_features(m, seg):
    """m: minute_features() output; seg: cycles() output."""
    load = seg[seg["on"] == 1]
    idle = seg[(seg["on"] == 0) & (seg["min"] >= 1)]
    f = m[["duty30", "duty60", "cycles_h"]].copy()
    on = m["comp_on"] > 0.5
    f["load_run_min"] = on.astype(int).groupby((~on).cumsum()).cumsum().where(m["comp_on"].notna())
    f["fill_min"] = _at_end(load, "min", m.index)
    f["idle_min"] = _at_end(idle, "min", m.index)
    f["idle_drop"] = _at_end(idle, "drop_bar_min", m.index)
    oil = m["Oil_temperature"].rolling(15, min_periods=10).mean()
    f["oil_trend"] = oil - oil.shift(60)

    has = m["comp_on"].notna()
    block = (has != has.shift()).cumsum()
    cols = ["fill_min", "idle_min", "idle_drop"]
    f[cols] = f[cols].groupby(block).ffill()
    return f.where(has)
