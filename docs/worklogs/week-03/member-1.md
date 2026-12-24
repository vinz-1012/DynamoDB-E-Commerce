# NHẬT KÝ CÔNG VIỆC TUẦN 3 — MEMBER 1

* **Vai trò:** Automation / IaC (`template.yaml`), Repo Hygiene & End-to-End Integration Testing
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-03/member-1.md](../../plans/week-03/member-1.md)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **21/12/2026**<br>(Thứ 2) | Tạo `.gitignore` chặn `__pycache__/`, `*.pyc`, `.env`, `data/`, `.aws-sam/`; chạy `git rm -r --cached scripts/__pycache__` dọn Git tracking; bổ sung giải trình lý do Tuần 2 seed trực tiếp vào DynamoDB thay vì qua S3 trong `system-architecture.md`; lập kế hoạch Tuần 3. | Repository sạch sẽ, không còn file cache; tài liệu kiến trúc nêu rõ lý do dùng `batch_writer()` trực tiếp và vai trò dự phòng của S3 Bucket. | `2.5` | - [.gitignore](../../../.gitignore)<br>- [system-architecture.md](../../architecture/system-architecture.md)<br>- [plans/week-03/](../../plans/week-03/overview.md)<br>- Commit: [`785176f`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/785176f) |
| **23/12/2026**<br>(Thứ 4) | Viết AWS SAM template (`template.yaml`, `samconfig.toml`) khai báo `EcommerceSingleTable` + `GSI1`/`GSI2`, 3 Lambda functions dùng `LabRole`, HTTP API 14 routes, 3 Log Groups (Retention 7 ngày) và 3 CloudWatch Error Alarms; viết `scripts/setup_cloudwatch.py` hỗ trợ thiết lập CloudWatch tự động. | Hoàn thiện bộ IaC chuẩn bị cho Tuần 4 và script cấu hình CloudWatch Dashboard + 6 Alarms cho 3 hàm Lambda. | `3.5` | - [template.yaml](../../../template.yaml)<br>- [samconfig.toml](../../../samconfig.toml)<br>- [scripts/setup_cloudwatch.py](../../../scripts/setup_cloudwatch.py)<br>- Commit: [`0efab87`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/0efab87) |
| **24–25/12/2026**<br>(Thứ 5 – Thứ 6) | Viết `scripts/test_e2e_api.py` và phối hợp Member 2 kiểm thử tích hợp End-to-End trên tài khoản Lab chính (`0582-6413-3670`, Invoke URL `https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com`) gồm 10 Access Patterns (`AP-01`..`AP-10`) và 2 case bắt lỗi (`ERR-404`, `ERR-400`); kiểm tra phản hồi trên CloudWatch Logs, Alarms & Dashboard; chốt worklog Tuần 3. | Đạt **12/12 checks passed**; CloudWatch ghi nhận đầy đủ JSON log (`INFO` 200 & `WARNING` 404), 6/6 Alarms giữ trạng thái `OK` và Dashboard hiển thị số liệu Invocations/Duration/DynamoDB thực tế. | `2.5` | - [scripts/test_e2e_api.py](../../../scripts/test_e2e_api.py)<br>- Ảnh CloudWatch sau test E2E: [05-json-logs](Picture/05-e2e-cloudwatch-json-logs.jpg), [06-alarms](Picture/06-e2e-cloudwatch-alarms.jpg), [07-dashboard](Picture/07-e2e-cloudwatch-dashboard.jpg)<br>- `docs/worklogs/week-03/member-1.md` |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Hoàn thành toàn bộ phần việc Tuần 3 của Member 1 (dọn `.gitignore`, giải trình S3, hoàn thiện AWS SAM `template.yaml`, chạy test tích hợp chung **12/12 PASS** trên 1 tài khoản chính `0582-6413-3670` và lưu đầy đủ minh chứng lên GitHub).
