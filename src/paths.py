"""Week-3 results folder: results/w3, or the folder in env W3_RESULTS (relative to the repo root)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W3 = ROOT / os.environ.get("W3_RESULTS", "results/w3")
