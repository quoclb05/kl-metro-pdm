"""A1-A2: variable dictionary for MetroPT-3 and MetroPT-2, and variable mapping.

Outputs (results/w1/): mt3_dictionary.csv, mt2_dictionary.csv, var_mapping.csv
Meaning sources: UCI = Data Description_Metro.pdf (MetroPT-3);
                 SD22 = Veloso et al. (2022), Scientific Data 9:764 (MetroPT 2022).
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "w1"
OUT.mkdir(parents=True, exist_ok=True)
FILES = {"MT3": ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv",
         "MT2": ROOT / "data/raw/metropt2/MetroPT2.csv"}
STEP = {"MT3": 10, "MT2": 1}  # expected sampling step (s)

# variable: (type, unit, meaning in UCI, meaning in SD22)
META = {
    "TP2": ("analog", "bar", "Compressor pressure", "Compressor outlet pressure"),
    "TP3": ("analog", "bar", "Pneumatic panel pressure", "Pneumatic panel pressure"),
    "H1": ("analog", "bar", "Pressure drop when the cyclonic separator filter discharges",
           "Valve active when pressure exceeds 10.2 bar"),
    "DV_pressure": ("analog", "bar", "Pressure drop when towers discharge air dryers; 0 = under load",
                    "Pressure from dryer tower discharge; 0 = under load"),
    "Reservoirs": ("analog", "bar", "Downstream reservoir pressure, close to TP3", "Air tank pressure"),
    "Oil_temperature": ("analog", "degC", "Compressor oil temperature", "Compressor oil temperature"),
    "Flowmeter": ("analog", "m3/h", "", "Airflow at pneumatic control panel"),
    "Motor_current": ("analog", "A", "Motor current: ~0 off, ~4 offloaded, ~7 loaded, ~9 starting",
                      "Motor current: ~0 off, ~4 offloaded, ~7 loaded"),
    "COMP": ("digital", "0/1", "Air intake valve; 1 = no intake (off or offloaded)",
             "Air intake valve; 1 = off or offloaded"),
    "DV_eletric": ("digital", "0/1", "Compressor outlet valve; 1 = under load", "Outlet valve; 1 = under load"),
    "Towers": ("digital", "0/1", "Active dryer tower; 0 = tower 1, 1 = tower 2", "Active dryer tower"),
    "MPG": ("digital", "0/1", "Starts loaded compressor when APU pressure < 8.2 bar; drives COMP",
            "Starts loaded compressor when pressure < 8.2 bar"),
    "LPS": ("digital", "0/1", "Pressure < 7 bar", "Pressure < 7 bar"),
    "Pressure_switch": ("digital", "0/1", "Discharge detected in air-drying towers",
                        "Pressure detected on pilot control valve"),
    "Oil_level": ("digital", "0/1", "Oil below expected level", "Oil below expected level"),
    "Caudal_impulses": ("digital", "0/1", "Pulses from air flow APU -> reservoirs", "Flowmeter pulses"),
    "gpsLat": ("gps", "deg", "", "Latitude; 0 = no signal"),
    "gpsLong": ("gps", "deg", "", "Longitude; 0 = no signal"),
    "gpsSpeed": ("gps", "km/h", "", "Speed; 0 = no signal"),
    "gpsQuality": ("gps", "-", "", "Signal quality"),
}
DEFINED_DIFFERENTLY = {"H1", "Pressure_switch"}  # UCI and SD22 definitions disagree


def scan(path, chunksize=1_000_000):
    agg, n, t_min, t_max, diffs, last = {}, 0, None, None, [], None
    for ch in pd.read_csv(path, chunksize=chunksize):
        ch = ch.loc[:, ~ch.columns.str.startswith("Unnamed")]
        ts = pd.to_datetime(ch.pop("timestamp"))
        if last is not None:
            diffs.append(np.array([(ts.iloc[0] - last).total_seconds()]))
        diffs.append(ts.diff().dt.total_seconds().to_numpy()[1:])
        last = ts.iloc[-1]
        t_min = ts.min() if t_min is None else min(t_min, ts.min())
        t_max = ts.max() if t_max is None else max(t_max, ts.max())
        n += len(ch)
        for c in ch.columns:
            x = pd.to_numeric(ch[c], errors="coerce").dropna().to_numpy(dtype="float64")
            a = agg.setdefault(c, dict(min=np.inf, max=-np.inf, s=0.0, s2=0.0, cnt=0, ones=0, zeros=0))
            if x.size:
                a["min"], a["max"] = min(a["min"], x.min()), max(a["max"], x.max())
                a["s"] += x.sum(); a["s2"] += (x ** 2).sum(); a["cnt"] += x.size
                a["ones"] += int((x == 1).sum()); a["zeros"] += int((x == 0).sum())
    return agg, n, t_min, t_max, np.concatenate(diffs)


def dictionary(name, agg, n):
    rows = []
    for c, a in agg.items():
        typ, unit, m3, m2 = META.get(c, ("?", "?", "", ""))
        mean = a["s"] / a["cnt"]
        rows.append(dict(variable=c, type=typ, unit=unit,
                         meaning=m3 if name == "MT3" else m2, source="UCI" if name == "MT3" else "SD22",
                         min=a["min"], max=a["max"], mean=mean,
                         sd=np.sqrt(max(a["s2"] / a["cnt"] - mean ** 2, 0)),
                         pct_missing=100 * (n - a["cnt"]) / n,
                         pct_ones=100 * a["ones"] / a["cnt"] if typ == "digital" else np.nan,
                         pct_zeros=100 * a["zeros"] / a["cnt"]))
    return pd.DataFrame(rows)


def main():
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    pd.set_option("display.max_colwidth", 70)
    d = {}
    for name, path in FILES.items():
        agg, n, t0, t1, dt = scan(path)
        s = STEP[name]
        print(f"=== {name}: {n:,} rows | {t0} -> {t1}")
        print(f"    step: median {np.median(dt):.2f}s | ~{s}s: {100 * np.mean(np.abs(dt - s) < .5 * s):.1f}% "
              f"| <=0: {(dt <= 0).sum()} | >60s: {(dt > 60).sum()}")
        d[name] = dictionary(name, agg, n)
        d[name].to_csv(OUT / f"{name.lower()}_dictionary.csv", index=False, encoding="utf-8-sig")
        print(d[name].round(3).to_string(index=False), "\n")

    m = d["MT3"].merge(d["MT2"], on="variable", how="outer", suffixes=("_MT3", "_MT2"))
    m["group"] = np.select([m.type_MT3.notna() & m.type_MT2.notna(), m.type_MT3.notna()],
                           ["common", "MT3 only"], "MT2 only")
    m["type"] = m.type_MT3.fillna(m.type_MT2)
    m["unit"] = m.unit_MT3.fillna(m.unit_MT2)
    m["meaning_differs"] = m.variable.isin(DEFINED_DIFFERENTLY)
    m = m.sort_values(["group", "type", "variable"])
    cols = ["variable", "group", "type", "unit", "mean_MT3", "mean_MT2", "min_MT3", "max_MT3",
            "min_MT2", "max_MT2", "pct_ones_MT3", "pct_ones_MT2", "meaning_differs"]
    m[cols].to_csv(OUT / "var_mapping.csv", index=False, encoding="utf-8-sig")

    for g in ["common", "MT3 only", "MT2 only"]:
        v = m.loc[m.group == g, "variable"].tolist()
        print(f"{g} ({len(v)}): {v}")
    print("common, described differently:", m.loc[m.meaning_differs, "variable"].tolist())
    print("\n" + m[cols].round(3).to_string(index=False))
    print("\nSaved ->", OUT)


if __name__ == "__main__":
    main()
