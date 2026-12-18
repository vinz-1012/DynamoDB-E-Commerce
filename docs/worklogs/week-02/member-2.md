# NHẬT KÝ CÔNG VIỆC TUẦN 2 — MEMBER 2

* **Vai trò:** Core Lambda API, API Gateway & Component Testing (`src/`, `tests/`)
* **Thời gian thực hiện:** 16/12/2026 – 18/12/2026 (3 ngày)
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-02/member-2.md](../../plans/week-02/member-2.md)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **16/12/2026**<br>(Thứ 4) | - Đồng bộ `scripts/` từ Member 1, đối chiếu 100% schema `EcommerceSingleTable` (`PK`, `SK`, `GSI1PK`/`GSI1SK`, `GSI2PK`/`GSI2SK`, các prefix `CUST#`, `ORD#`, `ITEM#`, `PROD#`, `EMAIL#`, `CAT#`, `STATUS#`, `ENTITY#PRODUCT`).<br>- Dựng bảng bản sao `EcommerceSingleTable` trên tài khoản Lab TV2 (`Account ID: 0582-6413-3670`, `us-east-1`) bằng `create_table.py`, `seed_data.py` và kiểm chứng `test_access_patterns.py`.<br>- Xây dựng `src/utils/` (`constants.py`, `decimal_encoder.py`, `request.py`, `response.py`) và `src/services/` (`customer_service.py`, `product_service.py`, `order_service.py`) dùng `get_item`, `query`, `put_item`, `update_item`, `transact_write_items` (không dùng `table.scan()`). | Nạp thành công **10.952 items** trong `117.49s` và **10/10 Access Patterns** `[PASS]`; hoàn thiện tầng `utils/` và `services/` hỗ trợ phân trang `next_token`, `DecimalEncoder` và giao dịch tạo đơn hàng nguyên tử trừ tồn kho. | `3.0` | - `src/utils/*.py`<br>- `src/services/*.py`<br>- Ảnh CLI seed & test 10 AP (phần đầu): [15-apigw-curl-get-200.jpg](Picture/15-apigw-curl-get-200.jpg)<br>- Commit: [`30e2b49`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/30e2b49) |
| **17/12/2026**<br>(Thứ 5) | - Viết 3 Lambda handlers (`src/handlers/customer_handler.py`, `product_handler.py`, `order_handler.py`) hỗ trợ API Gateway HTTP API v2.0 & REST API v1.0; đóng gói deployment package và hoàn thiện `tests/lambda_test_events.json`, `tests/test_api_handlers.py`.<br>- Triển khai 3 Event Functions (`ecommerce-customer-api`, `ecommerce-product-api`, `ecommerce-order-api`) trên AWS Lambda (`us-east-1`, `Python 3.12`, Role `LabRole`, `TABLE_NAME=EcommerceSingleTable`, Tags `Project=DynamoDB-Ecommerce`, `Owner=24110302`, `Environment=Dev`).<br>- Chạy Test Event trực tiếp trên Lambda Console (`create_customer`, `get_latest_products`, `order_detail_and_items`, `create_order_transact`). | **6/6 unit tests** cục bộ `[PASS]`; cả 3 hàm Lambda chạy thành công trên AWS Console trả về `statusCode: 200` / `201` (bao gồm `TransactWriteItems` tạo đơn `O99001`). | `3.0` | - `src/handlers/*.py`<br>- `tests/lambda_test_events.json`<br>- `tests/test_api_handlers.py`<br>- Ảnh Lambda & Config: [06-lambda-functions](Picture/06-lambda-functions-list.jpg), [07-role](Picture/07-lambda-config-role.jpg), [08-env](Picture/08-lambda-config-env.jpg), [09-tags](Picture/09-lambda-config-tags.jpg)<br>- Ảnh Test Console: [10-customer-201](Picture/10-lambda-test-customer-201.jpg), [11-product-200](Picture/11-lambda-test-product-200.jpg), [12-order-detail-200](Picture/12-lambda-test-order-detail-200.jpg), [13-order-create-201](Picture/13-lambda-test-order-create-201.jpg)<br>- Commit: [`30e2b49`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/30e2b49) |
| **18/12/2026**<br>(Thứ 6) | - Tạo `HTTP API` trên Amazon API Gateway (`ecommerce-api`, ID: `qny9v9r1vj`, stage `$default`), cấu hình 14 routes cho `/customers`, `/products`, `/orders` nối tới 3 hàm Lambda.<br>- Kiểm thử end-to-end các endpoint (`GET`, `POST`, `PATCH`) qua `curl.exe` trên PowerShell.<br>- Review chéo với Member 1 và hoàn thiện nhật ký Tuần 2. | Toàn bộ API Gateway routes hoạt động ổn định, trả về `HTTP/1.1 200 OK` và `HTTP/1.1 201 Created` (không dùng `scan()`). | `2.5` | - `docs/worklogs/week-02/member-2.md` *(Commit ngày 18/12)*<br>- Ảnh API Gateway Routes: [14-apigw-http-routes.jpg](Picture/14-apigw-http-routes.jpg)<br>- Ảnh test `curl.exe`: [15-curl-get-200](Picture/15-apigw-curl-get-200.jpg), [16-curl-post-patch-201](Picture/16-apigw-curl-post-patch-201.jpg)<br>- Commit ảnh minh chứng: [`30e2b49`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/30e2b49) |

---

## Bảng ánh xạ Route API Gateway ↔ Lambda ↔ Access Pattern

| Lambda Function (`Handler`) | Method & Route | Access Pattern / Nghiệp vụ | DynamoDB API |
| :--- | :--- | :--- | :--- |
| `handlers.customer_handler.lambda_handler` | `POST /customers` | Tạo Customer mới (kiểm tra trùng email trên `GSI1`) | `query` (`GSI1`) + `put_item` |
| `handlers.customer_handler.lambda_handler` | `GET /customers/{customer_id}` | **AP-01:** Lấy thông tin Customer theo `CustomerID` | `get_item` |
| `handlers.customer_handler.lambda_handler` | `GET /customers?email=...` | **AP-08:** Tìm Customer theo `Email` | `query` (`GSI1`) |
| `handlers.customer_handler.lambda_handler` | `GET /customers/{customer_id}/orders` | **AP-02:** Lấy danh sách Order của Customer | `query` (`GSI1`) |
| `handlers.customer_handler.lambda_handler` | `PATCH /customers/{customer_id}` | Cập nhật thông tin Customer | `get_item` + `update_item` |
| `handlers.product_handler.lambda_handler` | `POST /products` | Tạo Product mới (tự gắn `GSI1`, `GSI2`) | `put_item` |
| `handlers.product_handler.lambda_handler` | `GET /products/{product_id}` | **AP-05:** Lấy chi tiết Product theo `ProductID` | `get_item` |
| `handlers.product_handler.lambda_handler` | `GET /products?category_id=CAT01&limit=20` | **AP-06:** Lấy Product theo `CategoryID` | `query` (`GSI1`) |
| `handlers.product_handler.lambda_handler` | `GET /products?limit=20` | **AP-09:** Lấy danh sách Product mới nhất | `query` (`GSI2`) |
| `handlers.product_handler.lambda_handler` | `PATCH /products/{product_id}` | Cập nhật giá / tồn kho / danh mục Product | `get_item` + `update_item` |
| `handlers.order_handler.lambda_handler` | `POST /orders` | Tạo Order + OrderItems + trừ tồn kho nguyên tử | `get_item` + `transact_write_items` |
| `handlers.order_handler.lambda_handler` | `GET /orders/{order_id}` | **AP-03 + AP-04:** Lấy Order + toàn bộ OrderItem trong 1 lần Query | `query` (Base Table) |
| `handlers.order_handler.lambda_handler` | `GET /orders/{order_id}/items` | **AP-04:** Lấy danh sách OrderItem của Order | `query` (Base Table) |
| `handlers.order_handler.lambda_handler` | `GET /orders?status=PENDING&limit=20` | **AP-07:** Lấy Order theo `OrderStatus` | `query` (`GSI2`) |
| `handlers.order_handler.lambda_handler` | `GET /orders?status=COMPLETED&start_date=...&end_date=...` | **AP-10:** Lấy Order theo `OrderStatus` + khoảng thời gian (`BETWEEN`) | `query` (`GSI2`) |
| `handlers.order_handler.lambda_handler` | `GET /orders?customer_id=C0001&limit=20` | **AP-02:** Lấy Order theo `CustomerID` | `query` (`GSI1`) |
| `handlers.order_handler.lambda_handler` | `PATCH /orders/{order_id}/status` | Cập nhật `OrderStatus` & đồng bộ `GSI2PK` | `get_item` + `update_item` |

---

## Lệnh `curl` kiểm thử API Gateway

Thay `API_URL` bằng Invoke URL của HTTP API trên AWS API Gateway (Invoke URL đã triển khai thực tế: `https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com`):

```bash
export API_URL="https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com"

# 1. AP-01: Lấy Customer theo CustomerID
curl -s "$API_URL/customers/C0001"

# 2. AP-08: Tìm Customer theo Email
curl -s "$API_URL/customers?email=customer0001@example.com"

# 3. AP-02: Lấy danh sách Order của Customer
curl -s "$API_URL/customers/C0001/orders?limit=10"

# 4. Tạo Customer mới
curl -s -X POST "$API_URL/customers" \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"C9901","full_name":"Nguyen Hoang Minh","email":"minh.c9901@example.com","phone":"0909123456","address":"123 Le Loi, Quan 1, TP.HCM"}'

# 5. Cập nhật Customer
curl -s -X PATCH "$API_URL/customers/C9901" \
  -H "Content-Type: application/json" \
  -d '{"phone":"0912345678","address":"456 Nguyen Hue, Quan 1, TP.HCM"}'

# 6. AP-05: Lấy Product theo ProductID
curl -s "$API_URL/products/P0001"

# 7. AP-06: Lấy Product theo CategoryID
curl -s "$API_URL/products?category_id=CAT01&limit=10"

# 8. AP-09: Lấy Product mới nhất
curl -s "$API_URL/products?limit=20"

# 9. Tạo Product mới
curl -s -X POST "$API_URL/products" \
  -H "Content-Type: application/json" \
  -d '{"product_id":"P9901","category_id":"CAT02","product_name":"Keychron K2 Pro Mechanical","description":"Ban phim co khong day","price":"2450000","stock_quantity":50}'

# 10. Cập nhật Product
curl -s -X PATCH "$API_URL/products/P9901" \
  -H "Content-Type: application/json" \
  -d '{"price":"2390000","stock_quantity":45}'

# 11. AP-03 + AP-04: Lấy chi tiết Order + toàn bộ OrderItem
curl -s "$API_URL/orders/O00001"

# 12. AP-04: Chỉ lấy danh sách OrderItem của Order
curl -s "$API_URL/orders/O00001/items"

# 13. AP-07: Lấy Order theo trạng thái
curl -s "$API_URL/orders?status=PENDING&limit=10"

# 14. AP-10: Lấy Order theo trạng thái + khoảng thời gian
curl -s "$API_URL/orders?status=COMPLETED&start_date=2026-10-01T00:00:00Z&end_date=2026-10-31T23:59:59Z&limit=10"

# 15. Tạo Order mới (TransactWriteItems)
curl -s -X POST "$API_URL/orders" \
  -H "Content-Type: application/json" \
  -d '{"order_id":"O99001","customer_id":"C0001","shipping_address":"123 Le Loi, Quan 1, TP.HCM","items":[{"product_id":"P0001","quantity":1},{"product_id":"P0002","quantity":2}]}'

# 16. Cập nhật trạng thái Order
curl -s -X PATCH "$API_URL/orders/O99001/status" \
  -H "Content-Type: application/json" \
  -d '{"order_status":"PROCESSING"}'
```

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Hoàn thành toàn bộ phần việc Tuần 2 của Member 2 (dựng bản sao bảng `EcommerceSingleTable` với **10.952 items** trên tài khoản Lab `0582-6413-3670`, triển khai `src/` & `tests/`, chạy **6/6 unit tests** `PASS`, deploy 3 hàm AWS Lambda dùng `LabRole`, cấu hình `HTTP API` trên API Gateway với 14 routes, kiểm thử thành công bằng Lambda Test Event + `curl.exe` và lưu đầy đủ 11 ảnh minh chứng `06`..`16` vào `docs/worklogs/week-02/Picture/`).

