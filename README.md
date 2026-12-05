# Bảo trì dự đoán nhạy chi phí cho hệ thống metro

Khóa luận tốt nghiệp – Lê Bảo Quốc (K234161851), Khoa Hệ thống thông tin, Trường Đại học Kinh tế – Luật.

Cost-Sensitive Predictive Maintenance for Metro Systems: A Two-Stage Early-Warning Framework and Benefit Transfer from Porto to Ho Chi Minh City.

## Cấu trúc

```
data/        dữ liệu – tải bằng scripts/download_data.py
src/         code chính: data/, models/, eval/, econ/
configs/     file cấu hình cho mỗi lần chạy
notebooks/   chỉ để khám phá; kết quả chính chạy bằng script
results/     bảng, hình sinh ra từ code
reports/     báo cáo tuần R<n>-dd.mm.yy.docx
olp_2026/    code bài dự thi (tag olp-2026)
experiment_log.csv   nhật ký thí nghiệm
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
| MetroPT-3 | Davari et al. (2023), UCI, doi:10.24432/C5VW3R | 01/02–01/09/2020, 1.516.948 điểm, ~0,1 Hz, 15 biến, 4 sự cố chính thức |
| MetroPT-2 | Veloso et al. (2022), Zenodo, doi:10.5281/zenodo.7766691 | 28/04–28/07/2022, 7.116.940 điểm, 1 Hz, 16 tín hiệu + 4 cột GPS, 2 sự cố chính thức |


