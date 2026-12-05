# Đưa repo lên GitHub (chạy trên máy Windows, trong thư mục kl-metro-pdm)

1. Chép code bài dự thi vào `olp_2026/` (giữ nguyên, không sửa).

2. Khởi tạo và commit đầu tiên:
```
git init -b main
git add .
git commit -m "Initial commit: code bai du thi OLP 2026 + khung repo khoa luan"
git tag olp-2026
```

3. Tạo repo riêng tư trên GitHub và đẩy lên.
   - Cách 1 (có GitHub CLI):  `gh repo create kl-metro-pdm --private --source . --push`  rồi `git push origin olp-2026`
   - Cách 2 (web): github.com > New repository > tên `kl-metro-pdm`, chọn Private, KHÔNG tạo README. Sau đó:
```
git remote add origin https://github.com/<username>/kl-metro-pdm.git
git push -u origin main
git push origin olp-2026
```

4. Mời thầy: Settings > Collaborators > Add people > nhập email thầy ghi trong G1 (mục 5.2).

5. Gửi thầy link repo, tiêu đề email bắt đầu bằng [KL-LeBaoQuoc].
