"""Sự cố trong MetroPT-3 và MetroPT-2."""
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

# MetroPT-2: báo cáo của công ty vận hành (Veloso et al., 2022)
OFFICIAL_MT2 = _frame([
    (1, "2022-06-04 10:19:24", "2022-06-04 14:22:39", "Air leak"),
    (2, "2022-07-11 10:10:18", "2022-07-14 10:22:08", "Oil leak"),
])
