# NHẬT KÝ CÔNG VIỆC TUẦN 3 — MEMBER 2

* **Vai trò:** Input Validation, Error Handling, Security & CloudWatch Monitoring (`src/`, `tests/`, AWS Console)
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-03/member-2.md](../../plans/week-03/member-2.md)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **21–22/12/2026**<br>(Thứ 2 – Thứ 3) | - Siết chặt Input Validation trong `src/utils/request.py` và các service (`customer_service.py`, `product_service.py`, `order_service.py`): regex `Email`, `validate_id` (`^[A-Za-z0-9_-]{2,32}$`, chặn `#`), `validate_phone`, `price > 0`, `stock_quantity >= 0`, `quantity > 0`, `OrderStatus` hợp lệ, `validate_iso_date` cho `AP-10`.<br>- Chuẩn hóa Error Handling trong `src/utils/response.py` (`400`/`404`/`409`/`500`/`503`, ẩn `CancellationReasons` thô và không lộ stack trace).<br>- Tạo `src/utils/logger.py` và tích hợp Structured JSON Logging (không log PII/secrets) vào 3 Lambda handlers.<br>- Mở rộng `tests/test_api_handlers.py` kiểm thử các case lỗi mới và log JSON. | Hoàn thiện tầng validation, error handling và JSON logging; chạy `py -m unittest` đạt **9/9 tests** `[PASS]`; đóng gói sẵn bản deploy mới (`lambda_bundle.zip`). | `3.0` | - `src/utils/logger.py`, `src/utils/request.py`, `src/utils/response.py`<br>- `src/services/*.py`, `src/handlers/*.py`<br>- [tests/test_api_handlers.py](../../../tests/test_api_handlers.py)<br>- Commit: [`2cb9177`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/2cb9177) |
| **23–24/12/2026**<br>(Thứ 4 – Thứ 5) | - Upload bản cập nhật mới lên 3 hàm AWS Lambda (`ecommerce-customer-api`, `ecommerce-product-api`, `ecommerce-order-api`) trên tài khoản chính `0582-6413-3670` (`us-east-1`, `LabRole`, `TABLE_NAME=EcommerceSingleTable`, Tags `Project`, `Owner`).<br>- Chạy `py scripts/setup_cloudwatch.py --region us-east-1 --retention-days 7` thiết lập Log Retention 7 ngày cho 3 Log Groups, tạo Dashboard `Ecommerce-Serverless-Monitor` và 6 CloudWatch Alarms (`Errors >= 1`, `Duration > 3000ms`).<br>- Test sinh log JSON mới trên Lambda Console và chụp ảnh minh chứng CloudWatch. | 3 Log Groups đặt Retention `1 week`; Dashboard hiển thị 3 widget metrics; 6/6 Alarms hoạt động ở trạng thái `OK`; Log Stream ghi nhận log JSON chuẩn. | `3.0` | - Ảnh Log Groups: [01-log-groups.png](Picture/01-log-groups.png)<br>- Ảnh Log JSON: [02-log-json.png](Picture/02-log-json.png)<br>- Ảnh Dashboard: [03-widget-lambda.png](Picture/03-widget-lambda.png)<br>- Ảnh Alarms: [04-alarms.png](Picture/04-alarms.png)<br>- Commit: [`7f92d6f`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/7f92d6f) |
| **25/12/2026**<br>(Thứ 6) | - Phối hợp Member 1 kiểm thử tích hợp End-to-End trên tài khoản chính (`https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com`) qua `scripts/test_e2e_api.py` (10 Access Patterns + các case lỗi `400`/`404`).<br>- Kiểm tra CloudWatch Logs, Alarms & Dashboard sau đợt test chung.<br>- Rà soát bảo mật (`LabRole`, CORS, không lộ stack trace hay credentials) và chốt worklog cá nhân + tổng hợp Tuần 3. | Hệ thống vượt qua **12/12 checks**; CloudWatch ghi nhận đầy đủ JSON log `INFO` (`200`) & `WARNING` (`404`), 6/6 Alarms giữ trạng thái `OK`; hoàn tất hồ sơ Tuần 3. | `2.5` | - Ảnh E2E CloudWatch: [05-e2e-logs](Picture/05-e2e-cloudwatch-json-logs.jpg), [06-e2e-alarms](Picture/06-e2e-cloudwatch-alarms.jpg), [07-e2e-dashboard](Picture/07-e2e-cloudwatch-dashboard.jpg)<br>- `docs/worklogs/week-03/member-2.md`<br>- `docs/worklogs/week-03/overview.md` |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Hoàn thành toàn bộ phần việc Tuần 3 của Member 2 (siết chặt Input Validation & Error Handling, bổ sung Structured JSON Logging, đạt **9/9 unit tests** `PASS`, deploy lên tài khoản Lab chính `0582-6413-3670`, cấu hình CloudWatch Log Retention 7 ngày + Dashboard + 6 Alarms, phối hợp Member 1 test tích hợp E2E đạt **12/12 PASS** và lưu đầy đủ minh chứng lên GitHub).

