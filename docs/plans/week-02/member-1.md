# KẾ HOẠCH CHI TIẾT TUẦN 2 — MEMBER 1

* **Vai trò:** Database Implementation & Data Seeding (`scripts/`, DynamoDB)
* **Thời gian thực hiện:** 13/12/2026 – 15/12/2026 (3 ngày)
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch tổng quan:** [overview.md](overview.md)
* **Nhật ký thực hiện:** [worklogs/week-02/member-1.md](../../worklogs/week-02/member-1.md)

---

## Bảng phân rã công việc & Lịch Commit (13/12 – 15/12/2026)

| Ngày | Nội dung công việc chi tiết | Thời lượng | Sản phẩm & File Commit |
| :---: | :--- | :---: | :--- |
| **13/12/2026**<br>(Chủ nhật) | - Chốt `AP-09` (`GSI2PK = ENTITY#PRODUCT`), `AP-10` (`STATUS#` + `BETWEEN` trên `GSI2`), cập nhật `access-patterns.md` và lập kế hoạch Tuần 2.<br>- Viết `scripts/schema_config.py`, `create_table.py`, `generate_data.py`, `seed_data.py`, `test_access_patterns.py`.<br>- Chạy kiểm tra cú pháp và sinh thử dữ liệu cục bộ (10.952 items duy nhất). | 3.0 giờ | - `docs/architecture/access-patterns.md`<br>- `docs/plans/week-02/*`<br>- `scripts/schema_config.py`, `create_table.py`, `generate_data.py`, `seed_data.py`, `test_access_patterns.py` |
| **14/12/2026**<br>(Thứ 2) | - Đăng nhập AWS Learner Lab (`us-east-1`), lấy temporary credentials.<br>- Chạy `create_table.py` tạo bảng `EcommerceSingleTable` + `GSI1`, `GSI2` gắn Tag `Project`, `Owner`.<br>- Chạy `seed_data.py` nạp thật **10.952 items** bằng `boto3` `batch_writer()`.<br>- Chạy `test_access_patterns.py` kiểm chứng `AP-01`..`AP-10` (không dùng `scan`) và chụp ảnh Console/CLI (Account ID, Region, Time). | 3.0 giờ | - Ảnh minh chứng DynamoDB Console, Tags, 10.952 items & CLI output |
| **15/12/2026**<br>(Thứ 3) | - Phối hợp với Member 2 review chéo mã nguồn Lambda hoặc đối chiếu thiết kế chuẩn bị cho giai đoạn tiếp theo.<br>- Tổng hợp mã hash commit các ngày 13–15/12, gắn link ảnh minh chứng và commit worklog ngày cuối. | 2.5 giờ | - `docs/worklogs/week-02/member-1.md` *(commit vào ngày cuối 15/12)* |
| | **TỔNG CỘNG** | **8.5 giờ** | |
