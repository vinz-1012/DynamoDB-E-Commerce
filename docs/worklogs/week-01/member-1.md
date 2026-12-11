# NHẬT KÝ CÔNG VIỆC TUẦN 1 — MEMBER 1

* **Vai trò:** Database Designer (DynamoDB Single-Table, Entities, Access Patterns, GSI/LSI)
* **Thời gian thực hiện:** 09/12/2026 – 11/12/2026 (3 ngày)
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-01/member-1.md](../../plans/week-01/member-1.md)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **09/12/2026**<br>(Thứ 4) | Nghiên cứu Amazon DynamoDB (Single-Table Design, Item Collection, Key Overloading, tránh Hot Partition); phân tích 5 thực thể (`Customer`, `Order`, `OrderItem`, `Product`, `Category`) và đặc tả 10 Access Patterns. | Hoàn thiện kế hoạch cá nhân và đặc tả 10 Access Patterns (`AP-01`..`AP-10`). | `3.0` | - `docs/plans/week-01/member-1.md`<br>- `docs/architecture/access-patterns.md`<br>- Commit: [`82399dc`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/82399dc) |
| **10/12/2026**<br>(Thứ 5) | Thiết kế `PK`/`SK` cho bảng `EcommerceSingleTable`, thiết kế `GSI1`/`GSI2` (đề xuất xem xét `GSI3`), phân tích giới hạn 10 GB và tính phù hợp của `LSI`; hoàn thiện bảng ánh xạ 10 Access Patterns + ví dụ `boto3`. | Hoàn chỉnh [database-architecture.md](../../architecture/database-architecture.md) và [access-patterns.md](../../architecture/access-patterns.md); đánh dấu `AP-09`, `AP-10` cần xác nhận. | `3.0` | - `docs/architecture/database-architecture.md`<br>- Commit: [`f7ec612`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/f7ec612) |
| **11/12/2026**<br>(Thứ 6) | Họp đồng bộ với Member 2 đối chiếu luồng Read/Write Lambda ↔ DynamoDB; review chéo tài liệu kiến trúc ([`b6907a6`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/b6907a6)); cập nhật kế hoạch tổng quan và chốt worklog cá nhân. | Thống nhất tên bảng và Index (`GSI1`, `GSI2`) giữa tài liệu Database và System Architecture. | `2.5` | - `docs/plans/week-01/overview.md`<br>- `docs/worklogs/week-01/member-1.md` |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu 8–9 giờ/tuần)*
- **Trạng thái:** Hoàn thành các hạng mục thiết kế & tài liệu Week 01 (đã gắn đầy đủ link commit GitHub).
- **Vấn đề lưu ý cho Tuần 2:** Chốt phương án Write Sharding cho `AP-09` và Time-Bucketing (`GSI3`) cho `AP-10` trước khi tạo bảng DynamoDB.
