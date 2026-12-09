# KẾ HOẠCH CHI TIẾT TUẦN 1 — MEMBER 2

* **Vai trò:** Cloud Architect & DevOps (Serverless Architecture, Mermaid Diagrams, AWS Learner Lab, GitHub & Dev Guidelines)
* **Thời gian thực hiện:** 09/12/2026 – 11/12/2026 (3 ngày)
* **Tổng thời lượng dự kiến:** **8.5 giờ** *(Đáp ứng yêu cầu tối thiểu ≥ 8.0 giờ/tuần)*
* **Kế hoạch tổng quan:** [overview.md](overview.md)
* **Nhật ký thực hiện thực tế:** [worklogs/week-01/member-2.md](../../worklogs/week-01/member-2.md)

---

## 1. Mục tiêu cá nhân trong Tuần 1

- Nghiên cứu các dịch vụ AWS Serverless (`API Gateway`, `Lambda`, `CloudWatch`, `S3`) và cách kết nối DynamoDB bằng Python `boto3`.
- Thiết kế kiến trúc hệ thống tổng thể, vẽ sơ đồ Mermaid (luồng đọc/ghi) và phân tích việc không sử dụng VPC.
- Kiểm tra thực tế môi trường **AWS Learner Lab** (`Region`, `LabRole`, quyền dịch vụ, giới hạn tài khoản).
- Thiết lập quy chuẩn GitHub, quy chuẩn lập trình và quy chuẩn AWS cho cả nhóm.

---

## 2. Bảng phân rã công việc & Lịch Commit chi tiết

| Ngày | Giai đoạn | Nội dung công việc chi tiết | Thời lượng | File chịu trách nhiệm & Commit |
| :---: | :--- | :--- | :---: | :--- |
| **09/12/2026**<br>(Thứ 4) | **Research & Guidelines Setup** | - Nghiên cứu AWS Lambda (Python), API Gateway (REST/HTTP), CloudWatch Logs, S3 và `boto3`.<br>- Khởi tạo `README.md`, cấu trúc `docs/` (kèm khung `week-02..04`).<br>- Soạn thảo quy chuẩn lập trình Python/`boto3` và quy chuẩn GitHub/Commit/PR/Mermaid. | 3.0 giờ | - `README.md`<br>- `docs/plans/week-01/member-2.md`<br>- `docs/guidelines/development-guidelines.md`<br>- `docs/guidelines/github-guidelines.md` |
| **10/12/2026**<br>(Thứ 5) | **System Architecture, Diagrams & AWS Lab** | - Viết kiến trúc tổng thể & luồng Read/Write (`system-architecture.md`).<br>- Vẽ 2 sơ đồ Mermaid & phân tích lý do không cần VPC (`aws-architecture-diagram.md`).<br>- Đăng nhập AWS Learner Lab kiểm tra `Region` (`us-east-1`/`us-west-2`), `LabRole`, quyền DynamoDB/Lambda/API GW/CloudWatch/S3 và viết quy chuẩn Tagging `Project`/`Owner`. | 3.0 giờ | - `docs/architecture/system-architecture.md`<br>- `docs/architecture/aws-architecture-diagram.md`<br>- `docs/guidelines/aws-guidelines.md` |
| **11/12/2026**<br>(Thứ 6) | **Phối hợp, Review & Chốt Worklog** | - Họp đồng bộ với Member 1 khớp nối API Flow với 10 Access Patterns.<br>- Review chéo PR của Member 1 (`database-architecture.md`, `access-patterns.md`).<br>- Cập nhật worklog cá nhân và worklog tổng hợp Tuần 1. | 2.5 giờ | - `docs/worklogs/week-01/member-2.md`<br>- `docs/worklogs/week-01/overview.md` |
| | | **TỔNG CỘNG** | **8.5 giờ** | |

---

## 3. Điểm phối hợp bắt buộc với Member 1

1. **Đồng bộ luồng dữ liệu Read/Write:** Sơ đồ trong [aws-architecture-diagram.md](../../architecture/aws-architecture-diagram.md) phải phản ánh đúng các bảng/index (`Base Table`, `GSI1`, `GSI2`) và mã Access Pattern (`AP-01`..`AP-10`) do Member 1 thiết kế.
2. **Kiểm tra giới hạn Learner Lab cho Database:** Xác nhận giúp Member 1 xem `LabRole` có giới hạn số lượng `GSI` hay chế độ `On-Demand` khi tạo bảng DynamoDB ở Tuần 2 hay không.
3. **Thống nhất quy chuẩn đặt tên:** Đảm bảo tên biến, tên file và tên thuộc tính JSON thống nhất giữa tài liệu Database và Development Guidelines.
