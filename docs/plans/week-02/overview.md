# KẾ HOẠCH TỔNG QUAN TUẦN 2 (WEEK 02 PLAN - OVERVIEW)

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Chủ đề Tuần 2:** Implement Core Features on AWS and Component Testing
* **Thời gian thực hiện:** 13/12/2026 – 18/12/2026 *(Member 1: 13–15/12; Member 2: 16–18/12)*
* **Nhóm thực hiện:** 2 thành viên (Member 1 & Member 2)

---

## 1. Mục tiêu tuần

1. Chốt cấu trúc `EcommerceSingleTable` (`AP-09` dùng `GSI2PK = ENTITY#PRODUCT`, `AP-10` lọc `Status + Thời gian` trên `GSI2`, nhúng `CategoryID`/`CategoryName` trong `Product`).
2. Tạo bảng `EcommerceSingleTable` kèm `GSI1`, `GSI2` trên AWS Region `us-east-1`, gắn Tag `Project` và `Owner`.
3. Viết script Python sinh **≥ 10.000 items** và nạp lên DynamoDB bằng `boto3` `batch_writer()` (`BatchWriteItem`).
4. Kiểm thử cả **10 Access Patterns (`AP-01`..`AP-10`)** bằng `get_item()`/`query()`, đảm bảo không sử dụng `scan()`.
5. Triển khai các hàm **AWS Lambda** cốt lõi (sử dụng `LabRole`) và **Amazon API Gateway** (`HTTP API`) cho `Customer`, `Product`, `Order`.
6. Kiểm thử từng thành phần (Lambda Test Event, Postman/cURL) và lưu ảnh chụp minh chứng (Account ID, Region, Time).

---

## 2. Phân chia công việc giữa 2 máy (Chống lệch Schema)

- **Thư mục code:** Thành viên 1 phụ trách `scripts/`; Thành viên 2 phụ trách `src/` và `tests/`.
- **Quy ước AWS:** Do hai thành viên dùng 2 tài khoản AWS Learner Lab riêng trong Tuần 2, Thành viên 1 tạo bảng và nạp 10.000 items trước rồi push `scripts/` lên GitHub; Thành viên 2 `git pull` về và chạy lại `scripts/create_table.py` + `scripts/seed_data.py` để dựng bản sao dữ liệu test độc lập trên tài khoản mình.

| Thành viên | Vai trò Tuần 2 | Thời lượng dự kiến | Kế hoạch chi tiết | Nhật ký thực hiện |
| :--- | :--- | :---: | :---: | :---: |
| **Member 1** | Tạo bảng DynamoDB, sinh & nạp ≥ 10.000 items bằng `boto3`, test 10 Access Patterns | **8.5 giờ** | [member-1.md](member-1.md) | [worklogs/week-02/member-1.md](../../worklogs/week-02/member-1.md) |
| **Member 2** | Code các Lambda cốt lõi, cấu hình API Gateway & test từng thành phần | **8.5 giờ** | [member-2.md](member-2.md) | [worklogs/week-02/member-2.md](../../worklogs/week-02/member-2.md) |
| **Cả nhóm** | Khớp nối schema ↔ API & review chéo code | **17.0 giờ** | [overview.md](overview.md) | [worklogs/week-02/overview.md](../../worklogs/week-02/overview.md) |

---

## 3. Tiến độ dự kiến & Lịch Commit (Tuần 2: 13/12/2026 – 18/12/2026)

| Thành viên | Ngày | Nội dung công việc & File Commit dự kiến | Thời lượng |
| :--- | :---: | :--- | :---: |
| **Member 1**<br>*(13/12 – 15/12)* | **13/12/2026**<br>(Chủ nhật) | Chốt `AP-09`/`AP-10`, viết `schema_config.py`, `create_table.py`, `generate_data.py`, `seed_data.py`, `test_access_patterns.py` và chạy thử sinh 10.952 items cục bộ.<br>*Commit:* `docs/architecture/access-patterns.md`, `docs/plans/week-02/*`, `scripts/*`. | 3.0 giờ |
| **Member 1** | **14/12/2026**<br>(Thứ 2) | Chạy `create_table.py`, `seed_data.py` (nạp thật 10.952 items lên AWS `us-east-1`), chạy `test_access_patterns.py` kiểm chứng `AP-01`..`AP-10` và chụp ảnh Console/CLI.<br>*Commit:* Ảnh minh chứng DynamoDB & kết quả CLI. | 3.0 giờ |
| **Member 1** | **15/12/2026**<br>(Thứ 3) | Chuẩn bị tài liệu bàn giao schema cho TV2, chốt phần DB trong `plans/week-02/overview.md` và hoàn thiện nhật ký công việc.<br>*Commit:* `docs/worklogs/week-02/member-1.md` *(commit ngày cuối)*. | 2.5 giờ |
| **Member 2**<br>*(16/12 – 18/12)* | **16/12/2026**<br>(Thứ 4) | `git pull` `scripts/` từ TV1; dựng bảng test 10.952 items trên tài khoản Lab TV2; thiết kế khung `src/utils/` và các service đọc/ghi.<br>*Commit:* `src/utils/*`, `src/services/*`. | 3.0 giờ |
| **Member 2** | **17/12/2026**<br>(Thứ 5) | Hoàn thiện Lambda handlers (`src/handlers/*`) và `tests/lambda_test_events.json`; deploy Lambda (`LabRole`, `us-east-1`, Tag `Project`/`Owner`) & test trên Lambda Console.<br>*Commit:* `src/handlers/*`, `tests/lambda_test_events.json`. | 3.0 giờ |
| **Member 2** | **18/12/2026**<br>(Thứ 6) | Tạo HTTP API trên API Gateway nối tới Lambda, test bằng Postman/cURL, chụp ảnh minh chứng, review chéo cùng TV1 và chốt `worklogs/week-02/member-2.md` & `overview.md`.<br>*Commit:* Ảnh API GW + `worklogs/week-02/member-2.md`, `overview.md`. | 2.5 giờ |
| | | **Tổng cộng** | **8.5 giờ / người** |
