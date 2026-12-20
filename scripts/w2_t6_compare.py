"""W2 T6: compare input configurations on validation (choice) and test (report)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results/w2"
CONFIGS = {"60 min, 1-min step": R / "t1", "30 min, 1-min step": R / "t6/win30",
           "120 min, 1-min step": R / "t6/win120", "60 min, 5-min step": R / "t6/step5"}


def main():
    rows = []
    for name, d in CONFIGS.items():
        f = d / "t1_metrics.csv"
        if not f.exists():
            print("missing:", f)
            continue
        m = pd.read_csv(f)
        for sub in ("val", "healthy"):
            med = m[m.subset == sub].groupby(["fold", "variable"]).skill_mae.mean().groupby("fold").median()
            rows.append(dict(config=name, subset=sub, **{f"fold{k}": round(v, 3) for k, v in med.items()},
                             mean=round(med.mean(), 3)))
    tab = pd.DataFrame(rows)
    out = R / "t6"
    out.mkdir(parents=True, exist_ok=True)
    tab.to_csv(out / "t6_summary.csv", index=False)
    print("median skill over 8 targets (choose on val):")
    print(tab.to_string(index=False))


if __name__ == "__main__":
    main()
