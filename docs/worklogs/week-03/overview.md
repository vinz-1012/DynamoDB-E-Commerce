# NHẬT KÝ CÔNG VIỆC TUẦN 3 (WEEK 03 WORKLOG - OVERVIEW)

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Chủ đề Tuần 3:** Integration, Security, Monitoring (CloudWatch), and Automation/IaC
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Kế hoạch tham chiếu:** [plans/week-03/overview.md](../../plans/week-03/overview.md)

---

## Bảng tổng hợp công việc Tuần 3

| Thành viên | Tổng số giờ | Công việc | Kết quả |
| :--- | :---: | :--- | :--- |
| **Member 1** *(Chi tiết: [member-1.md](member-1.md))* | **8.5 giờ** | Tạo `.gitignore` & gỡ `scripts/__pycache__`, bổ sung giải trình S3 trong `system-architecture.md`, viết AWS SAM (`template.yaml`, `samconfig.toml`) & `scripts/setup_cloudwatch.py`, viết & chạy `scripts/test_e2e_api.py` kiểm thử tích hợp trên tài khoản chính `0582-6413-3670`. | Repo sạch cache; bộ IaC SAM hoàn chỉnh cho Tuần 4; test tích hợp End-to-End đạt **12/12 checks PASS** (`AP-01`..`AP-10` + `ERR-404`/`ERR-400`) trên HTTP API `qny9v9r1vj` (Commits: [`785176f`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/785176f), [`0efab87`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/0efab87), [`8d953df`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/8d953df)). |
| **Member 2** *(Chi tiết: [member-2.md](member-2.md))* | **8.5 giờ** | Siết chặt Input Validation (regex Email/ID/Phone/ISO date, `price > 0`, `quantity > 0`), chuẩn hóa Error Handling (`400`/`404`/`409`/`500` không lộ stack trace), bổ sung Structured JSON Logging (`src/utils/logger.py`), mở rộng unit tests, deploy 3 Lambda mới & cấu hình CloudWatch (Retention 7 ngày, Dashboard, 6 Alarms). | **9/9 unit tests** `[PASS]`; 3 Lambda cập nhật hoạt động ổn định với `LabRole`; CloudWatch Dashboard `Ecommerce-Serverless-Monitor`, 3 Log Groups (`1 week`) và 6 Alarms (`OK`) ghi nhận đầy đủ JSON logs & metrics (Commits: [`2cb9177`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/2cb9177), [`7f92d6f`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/7f92d6f)). |
| **Tổng cả nhóm** | **17.0 giờ** | *(Đạt chỉ tiêu ≥ 8.0 giờ/thành viên; commit rải đều trong tuần)* | Hợp nhất thành công toàn bộ hệ thống trên tài khoản chính `0582-6413-3670` (`us-east-1`), sẵn sàng cho Tuần 4 (Benchmark & Báo cáo tổng kết). |

