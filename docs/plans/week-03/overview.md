# KẾ HOẠCH TỔNG QUAN TUẦN 3 (WEEK 03 PLAN - OVERVIEW)

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Chủ đề Tuần 3:** Integration, Security, Monitoring (CloudWatch), and Automation/IaC
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Nhóm thực hiện:** 2 thành viên (Member 1 & Member 2)

---

## 1. Mục tiêu tuần

1. **Tích hợp một tài khoản Lab chính (`0582-6413-3670`):** Hợp nhất toàn bộ hệ thống (DynamoDB 10.952 items + 3 Lambda functions + HTTP API Gateway `qny9v9r1vj` + CloudWatch) trên 1 tài khoản chính để chạy thống nhất.
2. **Bảo mật & Validation (`src/`):** Siết chặt kiểm tra dữ liệu đầu vào (`CustomerID`, `Email`, `price > 0`, `quantity > 0`, `OrderStatus` hợp lệ), bắt lỗi `ClientError`/`TransactionCanceledException` trả mã HTTP chuẩn (`400`/`404`/`409`/`500`) không lộ stack trace.
3. **Giám sát (Amazon CloudWatch):** Ghi log JSON có cấu trúc, đặt Log Retention = 7 ngày cho 3 Log Groups Lambda, tạo CloudWatch Dashboard và CloudWatch Alarms (`Errors >= 1`, `Duration > 3000ms`).
4. **Tự động hóa / IaC (Chuẩn bị cho Tuần 4):** Hoàn thiện `template.yaml` (AWS SAM), `samconfig.toml`, `scripts/setup_cloudwatch.py` và `scripts/test_e2e_api.py`.
5. **Dọn dẹp Git & Giải trình S3:** Thêm `.gitignore` loại bỏ `scripts/__pycache__/`, ghi rõ lý do Tuần 2 seed trực tiếp vào DynamoDB thay vì qua S3, và **commit rải đều trong tuần** (không dồn ngày cuối).

---

## 2. Tiến độ & Lịch Commit rải đều (21/12/2026 – 25/12/2026)

| Đợt / Ngày | Thành viên 1 (`vinz-1012` — 8.5h) | Thành viên 2 (`huynhphong1208` — 8.5h) |
| :--- | :--- | :--- |
| **Đợt 1**<br>**21–22/12** | **2.5h (21/12):** Tạo `.gitignore`, gỡ `scripts/__pycache__`, cập nhật giải trình S3 trong `system-architecture.md`, lập `docs/plans/week-03/*`.<br>*Commit ngay 21/12.* | **3.0h (21–22/12):** Siết Input Validation, Error Handling và Structured JSON Logging trong `src/`; bổ sung unit test các case lỗi `400`/`404`/`409` trong `tests/`.<br>*Commit ngay 21–22/12.* |
| **Đợt 2**<br>**23–24/12** | **3.5h (23/12):** Viết `template.yaml` (AWS SAM), `samconfig.toml`, `scripts/setup_cloudwatch.py`; kiểm tra cú pháp template cục bộ.<br>*Commit ngay 23/12.* | **3.0h (23–24/12):** Deploy 3 Lambda mới lên tài khoản chính `0582-6413-3670`, cấu hình CloudWatch Logs Retention (7 ngày), Dashboard & Alarms; chụp ảnh minh chứng.<br>*Commit ngay 23–24/12.* |
| **Đợt 3**<br>**25/12** | **2.5h (25/12):** Phối hợp TV2 chạy `scripts/test_e2e_api.py` kiểm thử tích hợp trên tài khoản chính, chụp ảnh kết quả chung và chốt `worklogs/week-03/member-1.md`.<br>*Commit 25/12.* | **2.5h (25/12):** Chạy test chung với TV1 (kích hoạt thử case lỗi để kiểm chứng CloudWatch Alarm/Log), rà soát bảo mật (`LabRole`, CORS) và chốt `worklogs/week-03/member-2.md` & `overview.md`.<br>*Commit 25/12.* |
| **Tổng cộng** | **8.5 giờ** | **8.5 giờ** |
