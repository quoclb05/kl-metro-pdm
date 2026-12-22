"""Append run results to experiment_log.csv (G1 5.4)."""
import datetime
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "experiment_log.csv"
COLS = ["date", "commit", "config", "fold", "seed", "stage", "model", "metric_main", "value", "notes"]


def commit():
    """Short hash; '-dirty' if tracked files other than the log itself changed since that commit."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    h = git("rev-parse", "--short", "HEAD")
    changed = git("status", "--porcelain", "--untracked-files=no", "--", ".", f":!{LOG.name}")
    return h + ("-dirty" if changed else "")


def log_runs(rows, config, notes=""):
    """rows: dicts with fold, seed, stage, model, metric_main, value."""
    df = pd.DataFrame(rows).assign(date=datetime.date.today().isoformat(), commit=commit(),
                                   config=config, notes=notes)
    df[COLS].to_csv(LOG, mode="a", header=False, index=False)
