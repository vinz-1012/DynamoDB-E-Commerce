# KIẾN TRÚC HỆ THỐNG (SYSTEM ARCHITECTURE)

> **Trạng thái tài liệu:** Đã hoàn thiện thiết kế và triển khai kiểm chứng thực tế trên AWS Learner Lab (`us-east-1`).

---

## 1. Tổng quan hệ thống E-Commerce

Hệ thống **E-Commerce Single-Table Design** được xây dựng nhằm giải quyết bài toán lưu trữ và truy vấn dữ liệu thương mại điện tử (khách hàng, đơn hàng, chi tiết đơn hàng, sản phẩm và danh mục) trên nền tảng **Serverless** của Amazon Web Services (AWS).

Thay vì sử dụng cơ sở dữ liệu quan hệ (RDBMS) truyền thống với nhiều bảng và phép `JOIN`, hệ thống áp dụng kỹ thuật **Single-Table Design** trên **Amazon DynamoDB** để đạt được độ trễ truy vấn ổn định ở mức mili-giây, khả năng mở rộng tự động và chi phí vận hành tối ưu trong môi trường **AWS Learner Lab**.

---

## 2. Mục tiêu kiến trúc

1. **Hiệu năng cao & ổn định:** Tối ưu hóa các truy vấn nghiệp vụ thông qua cơ chế `GetItem` và `Query` trên Partition Key (`PK`), Sort Key (`SK`) và Global Secondary Index (`GSI`), tuyệt đối hạn chế phép `Scan` toàn bảng.
2. **Kiến trúc Serverless thuần túy:** Không quản lý máy chủ (EC2), tự động mở rộng theo lưu lượng thực tế thông qua API Gateway và AWS Lambda.
3. **Chi phí tối ưu (Cost-Effective):** Phù hợp với hạn mức tín dụng của AWS Learner Lab, hỗ trợ đánh giá và so sánh mô hình **On-Demand** và **Provisioned Capacity** trong các tuần tiếp theo.
4. **Tính quan sát (Observability):** Mọi hoạt động thực thi của API và Lambda được ghi log tập trung về Amazon CloudWatch để phục vụ kiểm thử và giám sát.
5. **Tuân thủ giới hạn môi trường:** Sử dụng `LabRole` có sẵn, triển khai tại Region chuẩn (`us-east-1` hoặc `us-west-2`), không sử dụng các dịch vụ bị hạn chế quyền trong Learner Lab.

---

## 3. Các thành phần AWS và vai trò từng dịch vụ

| STT | Dịch vụ AWS | Vai trò trong hệ thống | Trạng thái triển khai thực tế |
| :---: | :--- | :--- | :--- |
| 1 | **Amazon API Gateway** (HTTP API) | Điểm tiếp nhận request HTTP/HTTPS từ Client, định tuyến (routing) yêu cầu tới đúng AWS Lambda function và trả về HTTP response chuẩn JSON. | Đã triển khai `ecommerce-api` (`qny9v9r1vj`, 14 routes). |
| 2 | **AWS Lambda** (Python 3.12 + `boto3`) | Lớp xử lý logic nghiệp vụ (Business Logic): xác thực dữ liệu đầu vào, ánh xạ truy vấn vào cấu trúc Single-Table và gọi DynamoDB API thông qua thư viện `boto3`. | Đã triển khai 3 hàm (`customer`, `product`, `order`) dùng `LabRole`. |
| 3 | **Amazon DynamoDB** | Cơ sở dữ liệu NoSQL lưu trữ toàn bộ thực thể (`Customer`, `Order`, `OrderItem`, `Product`) trong một bảng duy nhất kèm các `GSI` phục vụ truy vấn phụ. | Đã tạo bảng `EcommerceSingleTable` + `GSI1`, `GSI2` và nạp 10.952 items. |
| 4 | **Amazon CloudWatch** | Thu thập logs thực thi (`CloudWatch Logs`) từ Lambda và API Gateway, theo dõi các chỉ số (metrics) như số lần gọi, lỗi, thời gian phản hồi. | Đã bật JSON logging, Retention 7 ngày, Dashboard & 6 Alarms. |
| 5 | **Amazon S3** *(tùy chọn)* | Lưu trữ tệp dữ liệu mẫu (dataset ≥ 10.000 items dạng JSON/CSV) hoặc bản sao lưu dự phòng. | Đã tạo bucket `ecommerce-seed-data-24110302` gắn đủ Tag. |

> **Giải trình triển khai thực tế (Tuần 2 – Tuần 3):** Ở Tuần 1, nhóm dự kiến S3 là tùy chọn chứa bộ dữ liệu mẫu. Tuy nhiên khi triển khai Tuần 2, script `scripts/generate_data.py` và `scripts/seed_data.py` sinh trực tiếp **10.952 items** trong bộ nhớ và dùng `boto3` `table.batch_writer()` nạp thẳng lên DynamoDB chỉ trong ~2 phút. Việc nạp trực tiếp giúp bỏ qua bước trung gian đẩy file lên S3 rồi đọc xuống lại, tránh phát sinh thêm chi phí PUT/GET S3 và đơn giản hóa luồng chạy; còn S3 Bucket `ecommerce-seed-data-24110302` vẫn được giữ sẵn làm nơi lưu bản sao dự phòng/export khi cần ở Tuần 3–4.

---

## 4. Luồng dữ liệu giữa Client, API Gateway, Lambda và DynamoDB

### 4.1. Luồng đọc dữ liệu (Read Flow)
1. **Client** gửi HTTP `GET` request (kèm tham số như `customerId`, `orderId`, `categoryId`, `email`...) tới **Amazon API Gateway**.
2. **API Gateway** kiểm tra cấu hình route và chuyển tiếp payload sự kiện (event) sang **AWS Lambda** tương ứng.
3. **AWS Lambda** phân tích tham số đầu vào, xác định **Access Pattern** cần thực hiện (tham khảo [access-patterns.md](access-patterns.md)), sau đó dùng `boto3` gọi `get_item()` hoặc `query()` trên bảng chính hoặc `GSI` của **Amazon DynamoDB**.
4. **Amazon DynamoDB** truy xuất trực tiếp phân vùng dữ liệu theo `PK`/`SK` và trả về tập item phù hợp.
5. **AWS Lambda** định dạng lại dữ liệu JSON (loại bỏ các key nội bộ nếu cần), ghi log thực thi vào **Amazon CloudWatch** và trả kết quả qua **API Gateway** về **Client**.

### 4.2. Luồng ghi dữ liệu (Write Flow)
1. **Client** gửi HTTP `POST` / `PUT` request chứa thông tin tạo mới hoặc cập nhật (`Customer`, `Product`, `Order`) tới **Amazon API Gateway**.
2. **API Gateway** chuyển tiếp dữ liệu tới **AWS Lambda**.
3. **AWS Lambda** kiểm tra tính hợp lệ của dữ liệu (validation), sinh mã định danh (`UUID` hoặc ID theo quy ước), gắn các khóa `PK`, `SK`, `GSI1PK`, `GSI1SK`, `GSI2PK`, `GSI2SK` và thuộc tính `EntityType`.
4. **AWS Lambda** gọi `put_item()`, `update_item()` hoặc `transact_write_items()` (khi tạo đơn hàng kèm `OrderItem`) tới **Amazon DynamoDB**.
5. **Amazon DynamoDB** ghi item vào Base Table và tự động đồng bộ bất đồng bộ sang các **GSI** liên quan, sau đó trả mã xác nhận về Lambda -> API Gateway -> Client.

---

## 5. Sơ đồ kiến trúc tổng quan (Mermaid)

```mermaid
flowchart LR
    Client["Client / Postman / Web App"]
    APIGW["Amazon API Gateway<br/>(REST / HTTP API)"]
    Lambda["AWS Lambda<br/>(Python + boto3)"]
    DDB[("Amazon DynamoDB<br/>Single-Table + GSI")]
    CW["Amazon CloudWatch<br/>(Logs & Metrics)"]
    S3[("Amazon S3<br/>(Optional: Seed Dataset)")]

    Client -- "1. HTTPS Request (JSON)" --> APIGW
    APIGW -- "2. Proxy Event" --> Lambda
    Lambda -- "3. GetItem / Query / PutItem" --> DDB
    DDB -- "4. Items / Status" --> Lambda
    Lambda -. "Logs & Metrics" .-> CW
    APIGW -. "Access Logs" .-> CW
    S3 -. "Batch Seed (Phase sau)" .-> Lambda
    Lambda -- "5. JSON Response" --> APIGW
    APIGW -- "6. HTTPS Response" --> Client
```

---

## 6. Tài liệu liên quan

- Thiết kế cơ sở dữ liệu chi tiết: [database-architecture.md](database-architecture.md)
- Bảng ánh xạ truy vấn nghiệp vụ: [access-patterns.md](access-patterns.md)
- Sơ đồ kiến trúc AWS & phân tích VPC: [aws-architecture-diagram.md](aws-architecture-diagram.md)
- Phân tích & so sánh chi phí DynamoDB: [cost-analysis.md](cost-analysis.md)
- Kế hoạch thực hiện Tuần 1–4: [week-01](../plans/week-01/overview.md) | [week-04](../plans/week-04/overview.md)
