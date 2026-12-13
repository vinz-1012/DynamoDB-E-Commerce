# KẾ HOẠCH CHI TIẾT TUẦN 2 — MEMBER 2

* **Vai trò:** Core Lambda API, API Gateway & Component Testing (`src/`, `tests/`)
* **Thời gian thực hiện:** 16/12/2026 – 18/12/2026 (3 ngày)
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch tổng quan:** [overview.md](overview.md)
* **Nhật ký thực hiện:** [worklogs/week-02/member-2.md](../../worklogs/week-02/member-2.md)

---

## Bảng phân rã công việc & Lịch Commit (16/12 – 18/12/2026)

| Ngày | Nội dung công việc chi tiết | Thời lượng | Sản phẩm & File Commit |
| :---: | :--- | :---: | :--- |
| **16/12/2026**<br>(Thứ 4) | - `git pull` `scripts/` từ Member 1; dựng bản sao bảng `EcommerceSingleTable` + 10.952 items trên tài khoản Lab của TV2 bằng `create_table.py` & `seed_data.py`.<br>- Dựng khung `src/utils/` (`DecimalEncoder`, `response.py`) và `src/services/` cho `Customer`, `Product`, `Order` (chỉ dùng `get_item`, `query`, `put_item`, `transact_write_items`). | 3.0 giờ | - `src/utils/*`<br>- `src/services/*` |
| **17/12/2026**<br>(Thứ 5) | - Viết các Lambda handlers (`src/handlers/*`) và `tests/lambda_test_events.json`.<br>- Tạo các hàm AWS Lambda trên Console (`us-east-1`, Role `LabRole`, Tag `Project`, `Owner`, env `TABLE_NAME=EcommerceSingleTable`).<br>- Chạy **Test** từng hàm Lambda trên Console bằng JSON mẫu và chụp ảnh minh chứng. | 3.0 giờ | - `src/handlers/*`<br>- `tests/lambda_test_events.json`<br>- Ảnh Lambda Console & Test Event `200/201` |
| **18/12/2026**<br>(Thứ 6) | - Tạo `HTTP API` trên Amazon API Gateway, nối các route (`GET/POST /customers`, `/products`, `/orders`) tới Lambda.<br>- Test API bằng Postman/cURL, chụp ảnh minh chứng (Account ID, Region, Time).<br>- Review chéo với Member 1 và chốt worklog cá nhân + worklog tổng hợp Tuần 2. | 2.5 giờ | - Ảnh API Gateway & Postman/cURL<br>- `docs/worklogs/week-02/member-2.md`<br>- `docs/worklogs/week-02/overview.md` |
| | **TỔNG CỘNG** | **8.5 giờ** | |
