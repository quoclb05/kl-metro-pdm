"""Sự cố của MetroPT-3.

OFFICIAL: 4 sự cố trong báo cáo của công ty vận hành, theo trang UCI
(Davari et al., 2023, doi:10.24432/C5VW3R). Kiểm tra lại với trang UCI trước khi dùng.
UNOFFICIAL: các khoảng rò khí bổ sung (Davari et al., 2021) -> che (mask) khi đánh giá.
Điền từ bảng 16 khoảng của bài dự thi, bỏ 4 khoảng trùng với OFFICIAL.
"""
import pandas as pd

OFFICIAL = pd.DataFrame(
    [
        (1, "2020-04-18 00:00", "2020-04-18 23:59", "Air leak"),
        (2, "2020-05-29 23:30", "2020-05-30 06:00", "Air leak"),
        (3, "2020-06-05 10:00", "2020-06-07 14:30", "Air leak"),
        (4, "2020-07-15 14:30", "2020-07-15 19:00", "Air leak"),
    ],
    columns=["id", "start", "end", "type"],
).assign(start=lambda d: pd.to_datetime(d.start), end=lambda d: pd.to_datetime(d.end))

# TODO(tuần 1): điền 12 khoảng không chính thức từ bảng 16 khoảng của bài dự thi
UNOFFICIAL = pd.DataFrame(columns=["id", "start", "end", "type"])

# MetroPT-2 (Zenodo V2): 2 sự cố trong báo cáo của công ty vận hành
OFFICIAL_MT2 = pd.DataFrame(
    [
        (1, "2022-06-04 10:19:24", "2022-06-04 14:22:39", "Air leak"),
        (2, "2022-07-11 10:10:18", "2022-07-14 10:22:08", "Oil leak"),
    ],
    columns=["id", "start", "end", "type"],
).assign(start=lambda d: pd.to_datetime(d.start), end=lambda d: pd.to_datetime(d.end))
