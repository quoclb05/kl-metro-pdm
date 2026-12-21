"""Đọc và kiểm tra dữ liệu MetroPT."""
from pathlib import Path
import pandas as pd

def load_metropt3(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")], errors="ignore")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df.set_index("timestamp").sort_index()

def data_report(df: pd.DataFrame) -> pd.DataFrame:
    """Từ điển biến: kiểu, min, max, % thiếu, số giá trị khác nhau."""
    return pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "min": df.min(numeric_only=True),
        "max": df.max(numeric_only=True),
        "pct_missing": df.isna().mean() * 100,
        "n_unique": df.nunique(),
    })

def find_gaps(df: pd.DataFrame, expected: str = "10s", factor: int = 6) -> pd.DataFrame:
    """Khoảng trống dữ liệu dài hơn factor * tần suất kỳ vọng."""
    dt = df.index.to_series().diff()
    gaps = dt[dt > pd.Timedelta(expected) * factor]
    return pd.DataFrame({"gap_end": gaps.index, "gap_length": gaps.values})

ANALOG = ["TP2", "TP3", "H1", "DV_pressure", "Reservoirs", "Oil_temperature", "Motor_current"]


def find_frozen(df, cols=ANALOG, min_len="30min"):
    """Spans where all analog signals repeat the last value for >= min_len."""
    same = df[cols].ne(df[cols].shift()).sum(axis=1).eq(0)
    t = df.index.to_series()
    seg = t.groupby((~same).cumsum()).agg(["min", "max"])
    seg = seg[seg["max"] - seg["min"] >= pd.Timedelta(min_len)]
    return list(zip(seg["min"], seg["max"]))
