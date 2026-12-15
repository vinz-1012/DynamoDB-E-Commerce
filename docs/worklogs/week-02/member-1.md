# NHẬT KÝ CÔNG VIỆC TUẦN 2 — MEMBER 1

* **Vai trò:** Database Implementation & Data Seeding (`scripts/`, DynamoDB)
* **Thời gian thực hiện:** 13/12/2026 – 15/12/2026 (3 ngày)
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-02/member-1.md](../../plans/week-02/member-1.md)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **13/12/2026**<br>(Chủ nhật) | Chốt phương án `AP-09` (`ENTITY#PRODUCT`) và `AP-10` (`STATUS#` + `BETWEEN` trên `GSI2`); cập nhật tài liệu kiến trúc và lập kế hoạch Tuần 2; viết bộ script Python (`schema_config.py`, `create_table.py`, `generate_data.py`, `seed_data.py`, `test_access_patterns.py`) và chạy kiểm tra sinh dữ liệu cục bộ. | Hoàn thiện toàn bộ `scripts/`; chạy thử cục bộ sinh thành công **10.952 items** (`500` Customer, `500` Product, `2.500` Order, `7.452` OrderItem), khóa `(PK, SK)` duy nhất 100%. | `3.0` | - [access-patterns.md](../../architecture/access-patterns.md)<br>- [plans/week-02/](../../plans/week-02/overview.md)<br>- `scripts/*.py`<br>- Commit: [`48ffbf4`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/48ffbf4) |
| **14/12/2026**<br>(Thứ 2) | Đăng nhập AWS Learner Lab (`Account ID: 7818-4236-9857`, Region `us-east-1`), chạy `create_table.py` tạo bảng `EcommerceSingleTable` + `GSI1`, `GSI2` (gắn Tag `Project`, `Owner`, `Environment`); chạy `seed_data.py` nạp thật **10.952 items** bằng `boto3` `batch_writer()`; chạy `test_access_patterns.py` kiểm thử `AP-01`..`AP-10` và chụp ảnh Console/CLI. | Bảng `EcommerceSingleTable` và 2 chỉ mục `GSI1`, `GSI2` hoạt động `Active`; nạp thành công **10.952 items** trong `151.85s`; kiểm thử **10/10 Access Patterns** đều `[PASS]` (không dùng `scan()`). | `3.0` | - Ảnh Console: [01-table](Picture/01-dynamodb-table-overview.png), [02-gsi](Picture/02-dynamodb-gsi-indexes.png), [03-tags](Picture/03-dynamodb-tags.png), [04-explore-10952](Picture/04-dynamodb-explore-10952-items.png)<br>- Ảnh CLI: [05-cli-test](Picture/05-cli-test-access-patterns-and-count.jpg)<br>- Commit: [`70bc0bb`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/70bc0bb) |
| **15/12/2026**<br>(Thứ 3) | Rà soát, chuẩn hóa tài liệu bàn giao schema bảng `EcommerceSingleTable` (tên bảng, khóa `PK`/`SK`, `GSI1`/`GSI2`, các prefix và kiểu `Decimal`) cho Member 2 triển khai `src/` (16–18/12); hoàn thiện và chốt nhật ký công việc Tuần 2. | Thống nhất hợp đồng dữ liệu giữa `scripts/` và `src/`; hoàn tất hồ sơ & minh chứng Tuần 2 của Member 1. | `2.5` | - `docs/worklogs/week-02/member-1.md` *(Commit ngày 15/12)* |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Hoàn thành toàn bộ phần việc Tuần 2 của Member 1 (tạo bảng DynamoDB, nạp **10.952 items** bằng `boto3` `batch_writer()`, kiểm chứng **10/10 Access Patterns** không dùng `scan()`, lưu đầy đủ 5 ảnh minh chứng và commit lên GitHub).
- **Bàn giao cho Member 2 (16–18/12):** Member 2 `git pull` nhánh `main` để lấy `scripts/` và dựng bảng test tương ứng trên tài khoản Lab cá nhân trước khi triển khai Lambda + API Gateway trong `src/`.
