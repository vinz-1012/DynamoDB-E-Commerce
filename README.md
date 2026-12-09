# Designing a Single-Table Data Model for DynamoDB (E-Commerce)

* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Trạng thái hiện tại:** **Week 01** — *Research, Requirement Analysis, System Architecture and Initial AWS Foundation Setup*

---

## Cấu trúc tài liệu (`docs/`)

- **Kiến trúc hệ thống & Cơ sở dữ liệu (`docs/architecture/`):**
  - [system-architecture.md](docs/architecture/system-architecture.md) — Tổng quan hệ thống, vai trò dịch vụ AWS, luồng dữ liệu.
  - [database-architecture.md](docs/architecture/database-architecture.md) — Thiết kế Single-Table Design, thực thể, PK/SK, GSI và phân tích LSI.
  - [access-patterns.md](docs/architecture/access-patterns.md) — Bảng ánh xạ 10 Access Patterns nghiệp vụ E-Commerce.
  - [aws-architecture-diagram.md](docs/architecture/aws-architecture-diagram.md) — Sơ đồ kiến trúc Mermaid (Read/Write Flow) và phân tích VPC.
- **Quy chuẩn dự án (`docs/guidelines/`):**
  - [development-guidelines.md](docs/guidelines/development-guidelines.md) — Quy chuẩn Python, `boto3`, xử lý lỗi và bảo mật.
  - [github-guidelines.md](docs/guidelines/github-guidelines.md) — Quy tắc Branch, Commit, PR, Markdown và Mermaid.
  - [aws-guidelines.md](docs/guidelines/aws-guidelines.md) — Quy chuẩn AWS Learner Lab (`us-east-1`/`us-west-2`, `LabRole`, Tagging, dọn dẹp tài nguyên).
- **Kế hoạch & Nhật ký Tuần 1:**
  - Kế hoạch Tuần 1: [docs/plans/week-01/overview.md](docs/plans/week-01/overview.md) | [member-1.md](docs/plans/week-01/member-1.md) | [member-2.md](docs/plans/week-01/member-2.md)
  - Worklog Tuần 1: [docs/worklogs/week-01/overview.md](docs/worklogs/week-01/overview.md) | [member-1.md](docs/worklogs/week-01/member-1.md) | [member-2.md](docs/worklogs/week-01/member-2.md)
