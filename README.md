# Designing a Single-Table Data Model for DynamoDB (E-Commerce)

* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Trạng thái hiện tại:** **Week 04** — *Overall Testing, Cost Optimization, Resource Cleanup, Final Report & Demo Video*
* **Video Demo (≤ 10 phút):** [Google Drive Demo Video Folder](https://drive.google.com/drive/folders/1Wiq-8dQlDbInInEHUh3BHezA4mENU_OJ?usp=sharing)

---

## Cấu trúc dự án

- **Mã nguồn & Hạ tầng (`src/`, `scripts/`, `tests/`):**
  - `src/` — AWS Lambda handlers (`customer_handler.py`, `product_handler.py`, `order_handler.py`), services và utils (`DecimalEncoder`, `logger.py`, `request.py`, `response.py`).
  - `scripts/` — Script tạo bảng (`create_table.py`), sinh & nạp 10.952 items (`generate_data.py`, `seed_data.py`), kiểm thử 10 AP (`test_access_patterns.py`), cấu hình CloudWatch (`setup_cloudwatch.py`), test E2E (`test_e2e_api.py`), benchmark hiệu năng (`benchmark_api.py`), so sánh chi phí (`cost_comparison.py`) và dọn tài nguyên (`cleanup_resources.py`).
  - `tests/` — Unit tests (`test_api_handlers.py`, `9/9 OK`) và payload mẫu (`lambda_test_events.json`).
  - [template.yaml](template.yaml) & [samconfig.toml](samconfig.toml) — AWS SAM template chuẩn hóa hạ tầng Serverless dùng `LabRole`.
- **Kiến trúc hệ thống & Cơ sở dữ liệu (`docs/architecture/`):**
  - [system-architecture.md](docs/architecture/system-architecture.md) — Tổng quan hệ thống, vai trò dịch vụ AWS, giải trình S3 và luồng dữ liệu.
  - [database-architecture.md](docs/architecture/database-architecture.md) — Thiết kế Single-Table Design (`EcommerceSingleTable`), thực thể, `PK`/`SK`, `GSI1`/`GSI2` và phân tích `LSI`.
  - [access-patterns.md](docs/architecture/access-patterns.md) — Bảng ánh xạ 10 Access Patterns (`AP-01`..`AP-10`) đã kiểm chứng thực tế.
  - [aws-architecture-diagram.md](docs/architecture/aws-architecture-diagram.md) — Sơ đồ kiến trúc Mermaid (Read/Write Flow) và phân tích không dùng VPC.
  - [cost-analysis.md](docs/architecture/cost-analysis.md) — Phân tích & so sánh chi phí DynamoDB On-Demand vs Provisioned Capacity (`us-east-1`).
- **Quy chuẩn dự án (`docs/guidelines/`):**
  - [development-guidelines.md](docs/guidelines/development-guidelines.md) — Quy chuẩn Python, `boto3`, xử lý lỗi và bảo mật.
  - [github-guidelines.md](docs/guidelines/github-guidelines.md) — Quy tắc Branch, Commit, PR, Markdown và Mermaid.
  - [aws-guidelines.md](docs/guidelines/aws-guidelines.md) — Quy chuẩn AWS Learner Lab (`us-east-1`/`us-west-2`, `LabRole`, Tagging, dọn dẹp tài nguyên).
- **Kế hoạch & Nhật ký theo tuần (`docs/plans/`, `docs/worklogs/`):**
  - **Week 01:** [Plans](docs/plans/week-01/overview.md) | [Worklogs](docs/worklogs/week-01/overview.md)
  - **Week 02:** [Plans](docs/plans/week-02/overview.md) | [Worklogs](docs/worklogs/week-02/overview.md)
  - **Week 03:** [Plans](docs/plans/week-03/overview.md) | [Worklogs](docs/worklogs/week-03/overview.md)
  - **Week 04:** [Plans](docs/plans/week-04/overview.md) | [Worklogs](docs/worklogs/week-04/overview.md)
