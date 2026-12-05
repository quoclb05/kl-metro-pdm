# Bảo trì dự đoán nhạy chi phí cho hệ thống metro

Khóa luận tốt nghiệp – Lê Bảo Quốc (K234161851), Khoa Hệ thống thông tin, Trường Đại học Kinh tế – Luật.

Cost-Sensitive Predictive Maintenance for Metro Systems: A Two-Stage Early-Warning Framework and Benefit Transfer from Porto to Ho Chi Minh City.

## Cấu trúc

```
data/        dữ liệu (không đưa lên git) – tải bằng scripts/download_data.py
src/         code chính: data/, models/, eval/, econ/
configs/     file cấu hình cho mỗi lần chạy
notebooks/   chỉ để khám phá; kết quả chính chạy bằng script
results/     bảng, hình sinh ra từ code
reports/     báo cáo tuần R<n>-dd.mm.yy.docx
olp_2026/    code bài dự thi (điểm xuất phát, tag olp-2026)
experiment_log.csv   nhật ký thí nghiệm: mỗi lần chạy một dòng
```

## Cài đặt

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py
```

## Dữ liệu

| Bộ | Nguồn | Ghi chú |
|---|---|---|
| MetroPT-3 | Davari et al. (2023), UCI, doi:10.24432/C5VW3R | 02–08/2020, 1.516.948 điểm, 15 biến, 4 sự cố chính thức |
| MetroPT-2 | Zenodo, record 7766691 | 28/04–28/07/2022, 16 tín hiệu, 1 Hz |

## Quy tắc

- Mọi bảng, hình trong khóa luận sinh được từ code trong repo; ghi script tạo ra bảng/hình nào.
- Trước khi chốt kết quả: kiểm tra chống rò rỉ thông tin (chia theo thời gian, fit trên tập huấn luyện, có embargo).
- Mỗi lần chạy ghi một dòng vào `experiment_log.csv`.
