# KẾ HOẠCH CHI TIẾT TUẦN 1 — MEMBER 1

* **Vai trò:** Database Designer (DynamoDB Single-Table, Entities, Access Patterns, GSI/LSI)
* **Thời gian thực hiện:** 09/12/2026 – 11/12/2026 (3 ngày)
* **Tổng thời lượng dự kiến:** **8.5 giờ** *(Đáp ứng yêu cầu tối thiểu ≥ 8.0 giờ/tuần)*
* **Kế hoạch tổng quan:** [overview.md](overview.md)
* **Nhật ký thực hiện thực tế:** [worklogs/week-01/member-1.md](../../worklogs/week-01/member-1.md)

---

## 1. Mục tiêu cá nhân trong Tuần 1

- Nắm vững nguyên lý thiết kế **Single-Table Design** trên Amazon DynamoDB.
- Phân tích đầy đủ các thực thể dữ liệu E-Commerce và xây dựng bảng **10 Access Patterns**.
- Đề xuất thiết kế khóa `PK`, `SK`, `GSI` và đánh giá tính phù hợp của `LSI`.
- Phối hợp chặt chẽ với **Member 2** để đảm bảo thiết kế cơ sở dữ liệu tương thích hoàn toàn với luồng xử lý AWS Lambda và API Gateway.

---

## 2. Bảng phân rã công việc & Lịch Commit chi tiết

| Ngày | Giai đoạn | Nội dung công việc chi tiết | Thời lượng | File chịu trách nhiệm & Commit |
| :---: | :--- | :--- | :---: | :--- |
| **09/12/2026**<br>(Thứ 4) | **Research & Requirement Analysis** | - Nghiên cứu Amazon DynamoDB, Single-Table Design, Item Collection, Key Overloading, tránh Hot Partition.<br>- Phân tích nghiệp vụ E-Commerce: xác định 5 thực thể (`Customer`, `Order`, `OrderItem`, `Product`, `Category`) và đặc tả 10 Access Patterns (`AP-01`..`AP-10`). | 3.0 giờ | - `docs/plans/week-01/member-1.md`<br>- `docs/architecture/access-patterns.md` *(Bản nháp 10 AP & Input/Mục đích)* |
| **10/12/2026**<br>(Thứ 5) | **Database Design & Documentation** | - Thiết kế `PK`/`SK` cho bảng `EcommerceSingleTable`, thiết kế `GSI1`, `GSI2` (đề xuất xem xét `GSI3`).<br>- Phân tích giới hạn 10 GB và tính phù hợp của `LSI`.<br>- Hoàn thiện bảng ánh xạ 10 Access Patterns, đánh dấu `AP-09`, `AP-10` cần xác nhận và viết ví dụ `boto3`. | 3.0 giờ | - `docs/architecture/database-architecture.md`<br>- `docs/architecture/access-patterns.md` *(Hoàn thiện PK/SK/Index & ví dụ boto3)* |
| **11/12/2026**<br>(Thứ 6) | **Phối hợp, Review & Chốt Worklog** | - Họp đồng bộ với Member 2 khớp nối luồng Read/Write Lambda ↔ DynamoDB.<br>- Review chéo PR của Member 2 (`system-architecture.md`, `aws-architecture-diagram.md`).<br>- Hoàn thiện `overview.md` (phần DB) và cập nhật worklog cá nhân. | 2.5 giờ | - `docs/plans/week-01/overview.md` *(Phần DB & AP)*<br>- `docs/worklogs/week-01/member-1.md` |
| | | **TỔNG CỘNG** | **8.5 giờ** | |

---

## 3. Điểm phối hợp bắt buộc với Member 2

1. **Thống nhất kiểu dữ liệu & cấu trúc khóa:** Đảm bảo các hàm `LambdaRead` và `LambdaWrite` trong sơ đồ của Member 2 gọi đúng tên `PK`, `SK`, `GSI1`, `GSI2` đã định nghĩa.
2. **Thống nhất quy chuẩn `boto3`:** Cung cấp ví dụ truy vấn `Key(...).eq(...)` cho Member 2 đưa vào [development-guidelines.md](../../guidelines/development-guidelines.md).
3. **Thống nhất vấn đề mở:** Cùng Member 2 rà soát phương án cho **AP-09** (Hot Partition) và **AP-10** (Time-range query) để chuẩn bị cho Tuần 2.
