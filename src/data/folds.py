"""Fold boundaries from configs/folds.yaml."""
from pathlib import Path

import pandas as pd
import yaml

FOLDS_YAML = Path(__file__).resolve().parents[2] / "configs/folds.yaml"


def load_folds(path=FOLDS_YAML):
    df = pd.DataFrame(yaml.safe_load(Path(path).read_text(encoding="utf-8"))["folds"])
    for c in df.columns.drop("fold"):
        df[c] = pd.to_datetime(df[c])
    return df.set_index("fold")
