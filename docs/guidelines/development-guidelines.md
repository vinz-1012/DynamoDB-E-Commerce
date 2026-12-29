# QUY CHUẨN PHÁT TRIỂN (DEVELOPMENT GUIDELINES)

Tài liệu này quy định các tiêu chuẩn lập trình Python, sử dụng `boto3` và tổ chức mã nguồn cho dự án **DynamoDB E-Commerce Single-Table Design** (áp dụng xuyên suốt từ Tuần 1 đến Tuần 4).

---

## 1. Quy chuẩn đặt tên file

- **Mã nguồn Python:** Dùng `snake_case`, chữ thường, phân tách từ bằng dấu gạch dưới `_` (ví dụ: `customer_handler.py`, `order_service.py`, `seed_data.py`).
- **Tài liệu Markdown:** Dùng `kebab-case`, chữ thường, phân tách từ bằng dấu gạch ngang `-` (ví dụ: `system-architecture.md`, `access-patterns.md`).
- **Tệp cấu hình / dữ liệu:** Dùng `snake_case` hoặc `kebab-case` nhất quán (ví dụ: `requirements.txt`, `sample_orders.json`).

---

## 2. Quy chuẩn đặt tên biến và hàm Python (PEP 8)

| Thành phần | Quy chuẩn | Ví dụ đúng | Ví dụ sai |
| :--- | :--- | :--- | :--- |
| Biến, tham số, hàm | `snake_case` | `customer_id`, `get_order_by_id()` | `CustomerID`, `GetOrderById()` |
| Hằng số (Constants) | `UPPER_SNAKE_CASE` | `TABLE_NAME`, `DEFAULT_REGION` | `tableName`, `default_region` |
| Lớp (Class) | `PascalCase` | `OrderRepository`, `DynamoClient` | `order_repository` |
| Biến môi trường | `UPPER_SNAKE_CASE` | `DYNAMODB_TABLE_NAME` | `dynamodbTable` |

- Mọi hàm nên có **Type Hints** và **Docstring** ngắn gọn mô tả đầu vào, đầu ra.

---

## 3. Quy chuẩn viết `boto3` cho DynamoDB

1. **Khởi tạo client/resource bên ngoài `lambda_handler`:**
   Tái sử dụng kết nối giữa các lần gọi Lambda (warm start) để giảm độ trễ.
   ```python
   import os
   import boto3

   TABLE_NAME = os.environ.get("TABLE_NAME", "EcommerceSingleTable")
   dynamodb = boto3.resource("dynamodb")
   table = dynamodb.Table(TABLE_NAME)
   ```
2. **Dùng `Key` và `Attr` từ `boto3.dynamodb.conditions`:** Không viết chuỗi biểu thức thô dễ gây lỗi cú pháp.
3. **Dùng `Decimal` cho dữ liệu số tiền / giá cả:** `boto3` DynamoDB Resource không chấp nhận kiểu `float` của Python; luôn chuyển giá trị tiền tệ sang `Decimal(str(value))`.
4. **Tuyệt đối tránh `table.scan()` trong API nghiệp vụ:** Mọi truy vấn phải dùng `get_item()` hoặc `query()` theo đúng bảng [access-patterns.md](../architecture/access-patterns.md).
5. **Xử lý phân trang (Pagination):** Với `query()`, luôn kiểm tra `LastEvaluatedKey` nếu dữ liệu trả về có thể vượt quá 1 MB hoặc cần phân trang.

---

## 4. Cách tổ chức Source Code thực tế của dự án

```text
├── docs/                  # Toàn bộ tài liệu kiến trúc, quy chuẩn, kế hoạch, worklog (Tuần 1–4)
├── src/                   # Mã nguồn Lambda handlers & business logic
│   ├── handlers/          # Các Lambda entrypoints (customer_handler, order_handler, product_handler)
│   ├── services/          # Logic nghiệp vụ & ánh xạ Single-Table
│   └── utils/             # Helpers (constants, decimal_encoder, logger, request, response)
├── scripts/               # Scripts hỗ trợ (tạo bảng, seed 10.952 items, test E2E, benchmark, chi phí, cleanup)
├── tests/                 # Unit tests (test_api_handlers.py) & payload mẫu (lambda_test_events.json)
├── template.yaml          # AWS SAM template chuẩn hóa hạ tầng Serverless
└── samconfig.toml         # Cấu hình deploy SAM mặc định
```

---

## 5. Quy tắc xử lý lỗi (Error Handling)

- Bắt ngoại lệ `botocore.exceptions.ClientError` khi gọi AWS SDK và ghi log chi tiết `e.response["Error"]["Code"]`.
- Trả về mã HTTP chuẩn qua API Gateway:
  - `200` / `201`: Thành công.
  - `400 Bad Request`: Thiếu tham số hoặc dữ liệu đầu vào không hợp lệ.
  - `404 Not Found`: Không tìm thấy `Customer`, `Order` hoặc `Product`.
  - `409 Conflict`: Vi phạm điều kiện ghi (`ConditionalCheckFailedException`).
  - `500 Internal Server Error`: Lỗi hệ thống không mong muốn (không trả stack trace chi tiết ra Client).

---

## 6. Quy tắc bảo mật thông tin

- **KHÔNG** hardcode `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` hoặc `AWS_SESSION_TOKEN` trong mã nguồn hay commit lên GitHub.
- **KHÔNG** ghi log thông tin nhạy cảm của khách hàng (PII như mật khẩu, token) lên CloudWatch.
- Sử dụng tệp `.gitignore` để loại trừ `.env`, `__pycache__/`, `.venv/`, và các file credential tạm thời.
- Trong AWS Lambda, luôn sử dụng quyền thực thi từ IAM Role (`LabRole`) thay vì nhúng khóa truy cập.
