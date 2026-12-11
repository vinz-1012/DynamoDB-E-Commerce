# KẾ HOẠCH TỔNG QUAN TUẦN 1 (WEEK 01 PLAN - OVERVIEW)

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Chủ đề Tuần 1:** Research, Requirement Analysis, System Architecture and Initial AWS Foundation Setup
* **Thời gian thực hiện:** 09/12/2026 – 11/12/2026 (3 ngày làm việc tập trung)
* **Nhóm thực hiện:** 2 thành viên (Member 1 & Member 2)

---

## 1. Mục tiêu tuần

Tuần 1 tập trung xây dựng nền tảng lý thuyết, thiết kế kiến trúc hệ thống, mô hình dữ liệu Single-Table ban đầu và kiểm tra môi trường AWS Learner Lab:

1. Nghiên cứu các dịch vụ AWS cốt lõi: Amazon DynamoDB, AWS Lambda, Amazon API Gateway, Amazon CloudWatch, Amazon S3 (nếu cần).
2. Phân tích yêu cầu nghiệp vụ bài toán E-Commerce.
3. Xác định các thực thể dữ liệu (`Customer`, `Order`, `OrderItem`, `Product`, `Category`).
4. Xác định và chuẩn hóa 10 Access Patterns ban đầu.
5. Thiết kế kiến trúc hệ thống tổng thể (Serverless).
6. Thiết kế Single-Table Data Model ở mức ban đầu.
7. Đề xuất Partition Key (`PK`), Sort Key (`SK`) và Global Secondary Index (`GSI`), đồng thời phân tích tính phù hợp của `LSI`.
8. Vẽ các sơ đồ kiến trúc và luồng dữ liệu bằng Mermaid.
9. Chuẩn bị và kiểm tra môi trường AWS Learner Lab (`Region`, `LabRole`, quyền dịch vụ, quy tắc Tagging).
10. Thiết lập quy chuẩn GitHub, quy chuẩn lập trình Python/`boto3` và cấu trúc tài liệu dự án.

---

## 2. Phạm vi công việc

- **Trong phạm vi Week 01:** Chỉ thực hiện nghiên cứu, phân tích yêu cầu, thiết kế kiến trúc/database mức ban đầu, vẽ sơ đồ, kiểm tra môi trường AWS Learner Lab và hoàn thiện bộ tài liệu nền tảng.
- **Ngoài phạm vi Week 01 (chuyển sang Week 02–04):**
  - Chưa triển khai hoàn chỉnh các hàm AWS Lambda API.
  - Chưa cấu hình các endpoint Amazon API Gateway hoàn chỉnh.
  - Chưa sinh và nạp bộ dữ liệu tối thiểu 10.000 items.
  - Chưa thực hiện đo đạc, so sánh chi phí On-Demand và Provisioned Capacity.

---

## 3. Nội dung nghiên cứu

| Lĩnh vực nghiên cứu | Nội dung trọng tâm |
| :--- | :--- |
| **Amazon DynamoDB & Single-Table Design** | Khái niệm Partition Key, Sort Key, Item Collection, Key Overloading, Sparse Index, GSI vs LSI, giới hạn 10 GB của LSI, tránh Hot Partition. |
| **AWS Serverless Stack** | Cơ chế tích hợp API Gateway (Lambda Proxy) -> AWS Lambda (Python runtime) -> CloudWatch Logs. |
| **Python & `boto3`** | Cách khởi tạo `boto3.resource("dynamodb")`, sử dụng `Key`/`Attr` conditions, `get_item`, `query`, `put_item`, `transact_write_items`, xử lý `Decimal`. |
| **AWS Learner Lab** | Quyền hạn của `LabRole`, Region hỗ trợ (`us-east-1` / `us-west-2`), giới hạn không được tạo IAM User/Role mới. |

---

## 4. Các nhiệm vụ cần thực hiện (Theo 6 giai đoạn)

1. **Giai đoạn 1 — Research:** Tìm hiểu DynamoDB, Single-Table Design, PK/SK, GSI/LSI, Lambda, API Gateway, `boto3`.
2. **Giai đoạn 2 — Requirement Analysis:** Xác định chức năng E-Commerce, các thực thể (`Customer`, `Order`, `OrderItem`, `Product`) và 10 Access Patterns.
3. **Giai đoạn 3 — Database Design:** Đề xuất cấu trúc Single-Table, PK/SK, GSI1/GSI2, phân tích LSI và kiểm tra ánh xạ từng Access Pattern.
4. **Giai đoạn 4 — System Architecture:** Xây dựng kiến trúc tổng thể, vẽ sơ đồ Mermaid (luồng đọc/ghi), phân tích lý do không cần VPC.
5. **Giai đoạn 5 — AWS Foundation Setup:** Đăng nhập AWS Learner Lab, kiểm tra Region, kiểm tra `LabRole`, kiểm tra quyền truy cập DynamoDB, Lambda, API Gateway, CloudWatch, S3 (nếu cần), thống nhất Tag `Project` và `Owner`, kiểm tra giới hạn tài nguyên.
6. **Giai đoạn 6 — Documentation:** Hoàn thiện bộ tài liệu `architecture/`, `guidelines/`, `plans/week-01/`, mẫu `worklogs/week-01/` và kiểm tra tính nhất quán.

---

## 5. Phân chia công việc cho hai thành viên

> **Yêu cầu bắt buộc:** Mỗi thành viên phải làm **tối thiểu 8.0 giờ** trong tuần. Hai thành viên **phải phối hợp chặt chẽ**, không thiết kế Database và System Architecture tách rời nhau.

| Thành viên | Vai trò chính | Thời lượng dự kiến | Kế hoạch chi tiết | Nhật ký thực hiện |
| :--- | :--- | :---: | :---: | :---: |
| **Member 1** | Database Designer (DynamoDB Single-Table, Entities, PK/SK, Access Patterns, GSI/LSI) | **8.5 giờ** | [member-1.md](member-1.md) | [worklogs/week-01/member-1.md](../../worklogs/week-01/member-1.md) |
| **Member 2** | Cloud Architect & DevOps (Serverless Architecture, Mermaid, AWS Learner Lab, GitHub & Dev Guidelines) | **8.5 giờ** | [member-2.md](member-2.md) | [worklogs/week-01/member-2.md](../../worklogs/week-01/member-2.md) |
| **Cả nhóm** | Họp thống nhất Schema ↔ Architecture & Review chéo | **17.0 giờ** | [overview.md](overview.md) | [worklogs/week-01/overview.md](../../worklogs/week-01/overview.md) |

---

## 6. Tiến độ dự kiến & Kế hoạch Commit (09/12/2026 – 11/12/2026)

| Ngày | Giai đoạn | Phụ trách & File commit dự kiến | Thời lượng |
| :---: | :--- | :--- | :---: |
| **09/12/2026**<br>(Thứ 4) | **Research & Requirement Analysis** | - **Member 1:** Nghiên cứu DynamoDB Single-Table, phân tích 5 thực thể & 10 Access Patterns.<br>  *Commit:* `plans/week-01/member-1.md`, `architecture/access-patterns.md` (bản nháp).<br>- **Member 2:** Nghiên cứu Lambda/API GW/CloudWatch/`boto3`, dựng khung `docs/` & Guidelines.<br>  *Commit:* `README.md`, `plans/week-01/member-2.md`, `guidelines/development-guidelines.md`, `guidelines/github-guidelines.md`. | 3.0 giờ / người |
| **10/12/2026**<br>(Thứ 5) | **Database Design, System Architecture & AWS Lab** | - **Member 1:** Thiết kế `PK`/`SK`, `GSI1`/`GSI2`, phân tích `LSI`, hoàn thiện ánh xạ 10 Access Patterns + ví dụ `boto3`.<br>  *Commit:* `architecture/database-architecture.md`, `architecture/access-patterns.md` (hoàn thiện).<br>- **Member 2:** Viết System Architecture, vẽ 2 sơ đồ Mermaid, phân tích VPC, kiểm tra AWS Learner Lab (`Region`, `LabRole`, Tagging).<br>  *Commit:* `architecture/system-architecture.md`, `architecture/aws-architecture-diagram.md`, `guidelines/aws-guidelines.md`. | 3.0 giờ / người |
| **11/12/2026**<br>(Thứ 6) | **Phối hợp, Review chéo & Chốt Tuần 1** | - **Member 1:** Họp khớp nối DB ↔ API Flow, review PR của Member 2, cập nhật worklog.<br>  *Commit:* `plans/week-01/overview.md`, `worklogs/week-01/member-1.md`.<br>- **Member 2:** Họp khớp nối API Flow ↔ DB, review PR của Member 1, chốt worklog tổng hợp & khung `week-02..04`.<br>  *Commit:* `worklogs/week-01/member-2.md`, `worklogs/week-01/overview.md`. | 2.5 giờ / người |
| | **Tổng cộng** | | **8.5 giờ / người** |

---

## 7. Sản phẩm bàn giao (Deliverables)

- `docs/architecture/system-architecture.md`
- `docs/architecture/database-architecture.md`
- `docs/architecture/access-patterns.md`
- `docs/architecture/aws-architecture-diagram.md`
- `docs/guidelines/development-guidelines.md`
- `docs/guidelines/github-guidelines.md`
- `docs/guidelines/aws-guidelines.md`
- `docs/plans/week-01/` (`overview.md`, `member-1.md`, `member-2.md`)
- `docs/worklogs/week-01/` (`overview.md`, `member-1.md`, `member-2.md` — cập nhật theo thực tế thực hiện)
- Biên bản/kết quả kiểm tra môi trường AWS Learner Lab (Region, `LabRole`, quyền dịch vụ).

---

## 8. Tiêu chí hoàn thành Week 01

Week 01 chỉ được xem là hoàn thành khi đạt đủ **12 tiêu chí** sau:

- [ ] 1. Tài liệu nghiên cứu AWS Services.
- [ ] 2. Tài liệu phân tích nghiệp vụ E-Commerce.
- [ ] 3. Bảng Access Patterns (đầy đủ 10 truy vấn và ánh xạ khóa).
- [ ] 4. Bản thiết kế Single-Table ban đầu.
- [ ] 5. Thiết kế PK/SK cho từng thực thể.
- [ ] 6. Phân tích GSI và tính phù hợp của LSI.
- [ ] 7. Sơ đồ kiến trúc AWS (Mermaid).
- [ ] 8. Tài liệu luồng hoạt động hệ thống (Read/Write Flow).
- [ ] 9. Môi trường AWS Learner Lab đã được kiểm tra thực tế.
- [ ] 10. Kế hoạch phân công công việc hai thành viên (≥ 8 giờ/người).
- [ ] 11. Worklog sẵn sàng và được cập nhật đúng theo thực tế thực hiện.
- [ ] 12. Toàn bộ file Markdown được lưu trữ, review và commit trên GitHub.

---

## 9. Những vấn đề cần xác nhận

1. **AP-09 (Lấy danh sách Product mới nhất):** Chốt phương án dùng `GSI2PK = ENTITY#PRODUCT` (đơn giản cho dataset 10.000 items) hay áp dụng Write Sharding (`PROD#SHARD#0..N`).
2. **AP-10 (Lấy Order theo khoảng thời gian):** Xác nhận với giảng viên/nhóm xem truy vấn lọc theo `Status + Thời gian` (dùng `GSI2`) hay lọc `Toàn hệ thống theo tháng` (cần bổ sung `GSI3` với Time-Bucketing).
3. **Thực thể `Category`:** Chốt lưu thành item riêng (`CAT#<CategoryID>`) hay chỉ lưu thuộc tính `CategoryID` + `CategoryName` trong item `Product`.
4. **Quyền thực tế trên AWS Learner Lab:** Xác nhận trực tiếp khi đăng nhập Lab xem có bị hạn chế tạo `GSI` hay `CloudWatch Logs` không.
