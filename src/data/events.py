"""Sự cố trong MetroPT-3 và MetroPT-2."""
import numpy as np
import pandas as pd

def _frame(rows):
    df = pd.DataFrame(rows, columns=["id", "start", "end", "type"])
    df["start"] = pd.to_datetime(df["start"])
    df["end"] = pd.to_datetime(df["end"])
    return df

# MetroPT-3: báo cáo của công ty vận hành (Davari et al., 2023)
OFFICIAL = _frame([
    (1, "2020-04-18 00:00", "2020-04-18 23:59", "Air leak"),
    (2, "2020-05-29 23:30", "2020-05-30 06:00", "Air leak"),
    (3, "2020-06-05 10:00", "2020-06-07 14:30", "Air leak"),
    (4, "2020-07-15 14:30", "2020-07-15 19:00", "Air leak"),
])

# MetroPT-3: effective s, e = continuous compressor run (W2 T3), only for day/overnight records #1, #2 (G3 Q1)
EFFECTIVE = OFFICIAL.copy()
EFFECTIVE.loc[0, ["start", "end"]] = pd.to_datetime(["2020-04-18 00:23:59", "2020-04-19 01:55:36"])
EFFECTIVE.loc[1, ["start", "end"]] = pd.to_datetime(["2020-05-29 23:14:56", "2020-05-30 05:56:46"])

# MetroPT-3: khoảng rò khí không có trong báo cáo chính thức (Davari et al., 2021); che khi đánh giá
UNOFFICIAL = _frame([
    (1, "2020-04-12 11:50", "2020-04-12 23:30", "Air leak"),
    (2, "2020-04-29 03:20", "2020-04-29 04:00", "Air leak"),
    (3, "2020-04-29 22:00", "2020-04-29 22:20", "Air leak"),
    (4, "2020-05-13 14:00", "2020-05-13 23:59", "Air leak"),
    (5, "2020-05-18 05:00", "2020-05-18 05:30", "Air leak"),
    (6, "2020-05-19 10:10", "2020-05-19 11:00", "Air leak"),
    (7, "2020-05-19 22:10", "2020-05-20 20:00", "Air leak"),
    (8, "2020-05-23 09:50", "2020-05-23 10:10", "Air leak"),
    (9, "2020-06-01 15:00", "2020-06-01 15:40", "Air leak"),
    (10, "2020-06-03 10:00", "2020-06-03 11:00", "Air leak"),
    (11, "2020-07-08 17:30", "2020-07-08 19:00", "Air leak"),
    (12, "2020-07-17 04:30", "2020-07-17 05:30", "Air leak"),
])

# Sensitivity (G1 2.4): all 16 intervals as events, nothing masked (label set used by Toribio et al., 2026)
ALL16 = (pd.concat([OFFICIAL.assign(id=OFFICIAL.id.astype(str)),
                    UNOFFICIAL.assign(id="U" + UNOFFICIAL.id.astype(str))], ignore_index=True)
         .sort_values("start", ignore_index=True))

# MetroPT-2: báo cáo của công ty vận hành (Veloso et al., 2022)
OFFICIAL_MT2 = _frame([
    (1, "2022-06-04 10:19:24", "2022-06-04 14:22:39", "Air leak"),
    (2, "2022-07-11 10:10:18", "2022-07-14 10:22:08", "Oil leak"),
])


def healthy_mask(index, pre="6h", post="24h"):
    """False inside official and unofficial intervals widened by a buffer."""
    ok = np.ones(len(index), dtype=bool)
    for df in (OFFICIAL, UNOFFICIAL):
        for s, e in zip(df.start, df.end):
            ok &= ~((index >= s - pd.Timedelta(pre)) & (index <= e + pd.Timedelta(post)))
    return ok
