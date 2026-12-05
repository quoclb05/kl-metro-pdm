"""Đọc MetroPT-3 và MetroPT-2 về cùng định dạng."""
from pathlib import Path
import pandas as pd

def load_metropt3(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")], errors="ignore")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df.set_index("timestamp").sort_index()

def data_report(df: pd.DataFrame) -> pd.DataFrame:
    """Từ điển biến nhanh: kiểu, min, max, % thiếu, số giá trị khác nhau."""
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
