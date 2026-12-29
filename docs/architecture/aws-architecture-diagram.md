# SƠ ĐỒ KIẾN TRÚC AWS (AWS ARCHITECTURE DIAGRAM)

> **Trạng thái tài liệu:** Đã hoàn thiện và triển khai thực tế trên AWS Learner Lab (`us-east-1`).

---

## 1. Sơ đồ kiến trúc chi tiết và Luồng Đọc / Ghi (Mermaid)

Sơ đồ dưới đây thể hiện đầy đủ các thành phần AWS dự kiến sử dụng trong phạm vi đề tài, phân tách rõ **Luồng đọc dữ liệu (Read Flow)**, **Luồng ghi dữ liệu (Write Flow)** và **Giám sát (CloudWatch)**.

```mermaid
flowchart TB
    User(["User / Client<br/>(Postman / Web / Test Script)"])

    subgraph AWS ["AWS Cloud (Region: us-east-1 | IAM: LabRole)"]
        APIGW["Amazon API Gateway<br/>(REST / HTTP API)"]

        subgraph Compute ["Compute Layer"]
            LambdaRead["AWS Lambda - Read Handlers<br/>(Python + boto3)<br/>GetItem / Query"]
            LambdaWrite["AWS Lambda - Write Handlers<br/>(Python + boto3)<br/>PutItem / UpdateItem / TransactWrite"]
        end

        subgraph Data ["Database Layer - Amazon DynamoDB"]
            BaseTable[("EcommerceSingleTable<br/>Base Table<br/>PK + SK")]
            GSI1[("GSI1<br/>GSI1PK + GSI1SK<br/>Customer Orders / Category / Email")]
            GSI2[("GSI2<br/>GSI2PK + GSI2SK<br/>Order Status / Latest Products")]
        end

        CW["Amazon CloudWatch<br/>(Lambda Logs, API Logs, Metrics)"]
    end

    %% Read Flow
    User -- "1a. GET /customers, /orders, /products" --> APIGW
    APIGW -- "2a. Invoke Read" --> LambdaRead
    LambdaRead -- "3a. GetItem / Query (AP-01,03,04,05)" --> BaseTable
    LambdaRead -- "3b. Query (AP-02,06,08)" --> GSI1
    LambdaRead -- "3c. Query (AP-07,09,10)" --> GSI2
    BaseTable -. "4a. Return Items" .-> LambdaRead
    GSI1 -. "4b. Return Items" .-> LambdaRead
    GSI2 -. "4c. Return Items" .-> LambdaRead

    %% Write Flow
    User -- "1b. POST / PUT (Create/Update)" --> APIGW
    APIGW -- "2b. Invoke Write" --> LambdaWrite
    LambdaWrite -- "3d. PutItem / TransactWriteItems" --> BaseTable
    BaseTable == "Async Replication" ==> GSI1
    BaseTable == "Async Replication" ==> GSI2

    %% Observability
    LambdaRead -. "Execution Logs" .-> CW
    LambdaWrite -. "Execution Logs" .-> CW
    APIGW -. "API Metrics" .-> CW
```

---

## 2. Chú thích các thành phần trong sơ đồ

| Thành phần | Chức năng & Ghi chú kỹ thuật |
| :--- | :--- |
| **User / Client** | Tác nhân gửi yêu cầu HTTP/HTTPS (trong giai đoạn phát triển và kiểm thử sẽ là Postman, cURL hoặc script Python). |
| **Amazon API Gateway** | Tiếp nhận HTTP Request, định tuyến theo phương thức (`GET`, `POST`, `PUT`) và đường dẫn tới Lambda tương ứng. |
| **AWS Lambda (Read / Write)** | Chạy mã Python sử dụng `boto3`, thực thi dưới quyền của **`LabRole`**. Các hàm đọc chỉ gọi `GetItem`/`Query`; các hàm ghi xử lý validation và đồng bộ các khóa `PK`/`SK`/`GSI`. |
| **Base Table (`EcommerceSingleTable`)** | Lưu trữ dữ liệu gốc của tất cả thực thể. Mọi thao tác ghi (`PutItem`, `UpdateItem`, `DeleteItem`) đều đi trực tiếp vào Base Table. |
| **GSI1 & GSI2** | Chỉ mục phụ toàn cục, được DynamoDB tự động đồng bộ bất đồng bộ từ Base Table để phục vụ các truy vấn không dùng khóa chính. |
| **Amazon CloudWatch** | Lưu trữ log lỗi, thời gian thực thi (Duration) và số lượng request nhằm phục vụ debug và đánh giá hiệu năng. |

---

## 3. Phân tích: Có thực sự cần VPC cho kiến trúc này không?

**Kết luận:** **KHÔNG CẦN VPC** cho kiến trúc Serverless E-Commerce sử dụng API Gateway + AWS Lambda + Amazon DynamoDB trong bài toán này.

### Lý do phân tích:
1. **Bản chất dịch vụ Managed Public Endpoints:** Cả Amazon API Gateway, AWS Lambda (khi chạy ngoài VPC mặc định) và Amazon DynamoDB đều là các dịch vụ quản lý hoàn toàn (fully-managed) của AWS. Kết nối từ Lambda tới DynamoDB thông qua `boto3` đi qua mạng nội bộ/backbone bảo mật của AWS bằng giao thức HTTPS (TLS) và được xác thực chặt chẽ bằng chữ ký IAM (`LabRole`).
2. **Tránh phát sinh chi phí và giới hạn Learner Lab:** Nếu đặt Lambda vào bên trong một Private Subnet của VPC, Lambda sẽ mất kết nối internet mặc định và **không thể gọi DynamoDB** trừ khi cấu hình thêm **VPC Gateway Endpoint** hoặc **NAT Gateway** (NAT Gateway tính phí theo giờ và lưu lượng).
3. **Tránh tăng độ trễ (Cold Start) và độ phức tạp không cần thiết:** Đặt Lambda vào VPC làm tăng độ phức tạp quản lý Subnet, Route Table, Security Group mà không mang lại giá trị bảo mật thực sự vượt trội so với việc kiểm soát quyền bằng IAM + TLS trong phạm vi bài toán hiện tại.

> **Quyết định kiến trúc:** Giữ Lambda chạy ở chế độ mặc định (không gắn vào VPC tùy chỉnh) để đảm bảo gọn nhẹ, miễn phí hạ tầng mạng và tối ưu cho AWS Learner Lab.

---

## 4. Tài liệu liên quan

- Tổng quan kiến trúc hệ thống: [system-architecture.md](system-architecture.md)
- Thiết kế bảng DynamoDB & GSI: [database-architecture.md](database-architecture.md)
- Quy chuẩn triển khai AWS Learner Lab: [aws-guidelines.md](../guidelines/aws-guidelines.md)
