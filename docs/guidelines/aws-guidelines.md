# QUY CHUẨN MÔI TRƯỜNG AWS LEARNER LAB (AWS GUIDELINES)

Tài liệu này quy định các nguyên tắc bắt buộc khi làm việc trên **AWS Academy Learner Lab** nhằm đảm bảo an toàn tài khoản, không vượt quyền và kiểm soát chi phí hiệu quả.

---

## 1. Quy chuẩn Region triển khai

- **Region chính thức:** **`us-east-1` (N. Virginia)** — khuyến nghị sử dụng làm Region mặc định cho toàn bộ dự án vì hỗ trợ đầy đủ dịch vụ và có mức giá thấp nhất.
- **Region dự phòng:** **`us-west-2` (Oregon)** — chỉ sử dụng nếu `us-east-1` gặp sự cố tạm thời và phải thống nhất cả nhóm trước khi chuyển.
- Mọi tài nguyên (DynamoDB Table, Lambda, API Gateway, S3 Bucket) phải nằm **cùng một Region** để tránh độ trễ và phí truyền dữ liệu liên vùng (Cross-Region Data Transfer).

---

## 2. Quy chuẩn IAM và Phân quyền (`LabRole`)

AWS Learner Lab giới hạn chặt chẽ quyền quản trị IAM. Do đó:

1. **KHÔNG tạo IAM User mới.**
2. **KHÔNG tạo IAM Role mới hoặc IAM Policy tùy chỉnh.**
3. **Sử dụng Role mặc định có sẵn:**
   - Dùng **`LabRole`** làm Execution Role cho **AWS Lambda** và các dịch vụ Serverless khác.
   - Dùng **`LabInstanceProfile`** nếu có nhu cầu chạy máy ảo EC2 phụ trợ (dự án này ưu tiên Serverless nên chủ yếu dùng `LabRole`).
4. Khi chạy script `boto3` từ máy cá nhân (local) ở các tuần sau, sử dụng thông tin phiên tạm thời (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`) lấy từ mục **AWS Details** của Learner Lab và **không lưu vào Git**.

---

## 3. Quy chuẩn gắn Tag (Tagging Standards)

Mọi tài nguyên AWS được khởi tạo (DynamoDB Table, Lambda Function, API Gateway, S3 Bucket) **bắt buộc phải gắn ít nhất 2 Tag cơ bản** sau:

| Tag Key | Giá trị quy định | Mục đích |
| :--- | :--- | :--- |
| `Project` | `DynamoDB-Ecommerce` | Nhận diện tài nguyên thuộc đề tài E-Commerce Single-Table. |
| `Owner` | `<Ten_hoac_MSSV_ThanhVien>` | Xác định thành viên chịu trách nhiệm khởi tạo và dọn dẹp tài nguyên. |
| `Environment` *(khuyến nghị)* | `Dev` hoặc `Test` | Phân biệt môi trường thử nghiệm và kiểm thử tải. |

---

## 4. Kiểm tra chi phí và Dọn dẹp tài nguyên

1. **Theo dõi ngân sách Learner Lab:** Kiểm tra số dư Credit trước và sau mỗi buổi thực hành tại giao diện Vocareum / AWS Learner Lab.
2. **Ưu tiên On-Demand / Free Tier trong giai đoạn phát triển:** Khi tạo bảng thử nghiệm ở các tuần sau, cân nhắc chế độ Capacity phù hợp và không để Provisioned RCU/WCU quá cao khi không chạy test.
3. **Không tạo tài nguyên thừa:** Không tạo VPC NAT Gateway, RDS, hay EC2 chạy ngầm không cần thiết.
4. **Dọn dẹp cuối buổi / cuối giai đoạn:** Xóa các bảng thử nghiệm dư thừa, xóa file dữ liệu tạm trên S3 hoặc CloudWatch Log Group quá cũ nếu không còn phục vụ đánh giá.
5. **Lưu ý tắt phiên Lab:** Learner Lab tự động dừng phiên sau mỗi 4 giờ; các tài nguyên lưu trữ bền vững (DynamoDB, S3) vẫn tồn tại và có thể tính phí lưu trữ nhỏ nếu giữ lâu dài.
