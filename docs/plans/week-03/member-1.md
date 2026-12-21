# KẾ HOẠCH CHI TIẾT TUẦN 3 — MEMBER 1

* **Vai trò:** Automation / IaC (`template.yaml`), Repo Hygiene & End-to-End Integration Testing
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch tổng quan:** [overview.md](overview.md)

---

## Bảng phân rã công việc & Lịch Commit

| Ngày | Nội dung công việc chi tiết | Thời lượng | Sản phẩm & File Commit |
| :---: | :--- | :---: | :--- |
| **21/12/2026**<br>(Thứ 2) | - Tạo `.gitignore` chặn `__pycache__/`, `*.pyc`, `.env`, `data/`, `.aws-sam/` và gỡ `scripts/__pycache__` khỏi Git tracking.<br>- Bổ sung giải trình lý do seed trực tiếp vào DynamoDB thay vì qua S3 trong `system-architecture.md`.<br>- Lập kế hoạch Tuần 3 (`docs/plans/week-03/*`). | 2.5 giờ | - `.gitignore`<br>- `docs/architecture/system-architecture.md`<br>- `docs/plans/week-03/*` |
| **23/12/2026**<br>(Thứ 4) | - Viết AWS SAM template (`template.yaml` + `samconfig.toml`) chuẩn hóa toàn bộ tài nguyên (DynamoDB `EcommerceSingleTable` + GSI1/GSI2, 3 Lambda dùng `LabRole`, HTTP API, Tags `Project`/`Owner`) phục vụ tự động hóa Tuần 4.<br>- Viết `scripts/setup_cloudwatch.py` tạo Log Retention 7 ngày, CloudWatch Dashboard & Alarms tự động. | 3.5 giờ | - `template.yaml`, `samconfig.toml`<br>- `scripts/setup_cloudwatch.py` |
| **25/12/2026**<br>(Thứ 6) | - Viết và chạy `scripts/test_e2e_api.py` phối hợp với Member 2 kiểm thử tích hợp end-to-end trên tài khoản chính `0582-6413-3670` (đủ 10 Access Patterns + test case lỗi `400`/`404`/`409`).<br>- Chụp ảnh kết quả chạy chung và chốt `worklogs/week-03/member-1.md`. | 2.5 giờ | - `scripts/test_e2e_api.py`<br>- Ảnh test chung + `docs/worklogs/week-03/member-1.md` |
| | **TỔNG CỘNG** | **8.5 giờ** | |
