# KIẾN TRÚC CƠ SỞ DỮ LIỆU (DATABASE ARCHITECTURE)

> **Trạng thái tài liệu:** Đã hoàn thiện và triển khai bảng `EcommerceSingleTable` (10.952 items) trên AWS DynamoDB (`us-east-1`).

---

## 1. Phân tích Single-Table Design

### 1.1. Single-Table Design là gì?
**Single-Table Design** là phương pháp thiết kế cơ sở dữ liệu NoSQL trên Amazon DynamoDB, trong đó **tất cả các loại thực thể nghiệp vụ** (Customer, Order, OrderItem, Product...) được lưu trữ chung trong **một bảng DynamoDB duy nhất** thay vì tách thành nhiều bảng riêng biệt như trong RDBMS.

### 1.2. Lý do áp dụng cho bài toán E-Commerce
- **Giảm số lượng network round-trip:** Có thể gom các thực thể liên quan chặt chẽ vào cùng một **Item Collection** (cùng `PK`) để lấy toàn bộ dữ liệu chỉ bằng 1 lệnh `Query` (ví dụ: lấy thông tin `Order` và toàn bộ `OrderItem` trong 1 lần truy vấn).
- **Tối ưu chi phí & quản trị:** Chỉ cần quản lý, theo dõi RCU/WCU (hoặc On-Demand) và cấu hình backup cho một bảng duy nhất.
- **Đáp ứng đúng mục tiêu đề tài:** Thực hành kỹ thuật khóa phức hợp (`PK`/`SK`), overloading key và `GSI` theo đúng chuẩn DynamoDB.

### 1.3. Lưu ý & Đánh đổi (Trade-offs)
- Đòi hỏi phải xác định rõ **Access Patterns** trước khi thiết kế bảng (tham khảo [access-patterns.md](access-patterns.md)).
- Khó thực hiện các truy vấn tùy ý (ad-hoc queries) nếu chưa thiết kế sẵn `GSI` tương ứng.

---

## 2. Phân tích các thực thể dữ liệu (Entities)

Hệ thống E-Commerce dự kiến gồm 4 thực thể cốt lõi và 1 thực thể/thuộc tính danh mục:

| Thực thể | Mô tả nghiệp vụ | Thuộc tính chính dự kiến |
| :--- | :--- | :--- |
| **Customer** | Khách hàng mua sắm trên hệ thống. | `CustomerID`, `FullName`, `Email`, `Phone`, `Address`, `CreatedAt` |
| **Order** | Đơn đặt hàng của khách hàng. | `OrderID`, `CustomerID`, `OrderStatus`, `TotalAmount`, `ShippingAddress`, `CreatedAt`, `UpdatedAt` |
| **OrderItem** | Chi tiết từng sản phẩm nằm trong một đơn hàng. | `OrderID`, `ProductID`, `ProductName` (denormalized), `Quantity`, `UnitPrice`, `Subtotal` |
| **Product** | Sản phẩm đang kinh doanh. | `ProductID`, `CategoryID`, `ProductName`, `Description`, `Price`, `StockQuantity`, `CreatedAt` |
| **Category** *(cân nhắc)* | Danh mục phân loại sản phẩm. | `CategoryID`, `CategoryName`, `Description` *(Có thể lưu dạng item `CAT#<CategoryID>` hoặc nhúng `CategoryID`/`CategoryName` trực tiếp vào `Product` để tránh truy vấn dư thừa).* |

> **Ghi chú thiết kế:** Trong `OrderItem`, thuộc tính `ProductName` và `UnitPrice` được **denormalize** (lưu bản sao tại thời điểm đặt hàng) để giữ đúng lịch sử giá đơn hàng ngay cả khi giá sản phẩm thay đổi về sau.

---

## 3. Cách lưu nhiều thực thể trong cùng một DynamoDB Table

Để lưu nhiều loại thực thể trong cùng bảng `EcommerceSingleTable` (tên bảng dự kiến) mà không bị xung đột khóa:
1. **Dùng Prefix phân biệt cho `PK` và `SK`:**
   - `CUST#<CustomerID>` cho Khách hàng.
   - `ORD#<OrderID>` cho Đơn hàng.
   - `ITEM#<ProductID>` cho Chi tiết đơn hàng.
   - `PROD#<ProductID>` cho Sản phẩm.
   - `CAT#<CategoryID>` cho Danh mục (nếu lưu thành item riêng).
2. **Dùng thuộc tính `EntityType`:** Mỗi item đều có thuộc tính `EntityType` (`"Customer"`, `"Order"`, `"OrderItem"`, `"Product"`, `"Category"`) giúp code Lambda dễ dàng phân loại và parse dữ liệu.
3. **Key Overloading trên GSI:** Các thuộc tính như `GSI1PK`, `GSI1SK`, `GSI2PK`, `GSI2SK` mang ý nghĩa khác nhau tùy thuộc vào loại thực thể, giúp tái sử dụng ít index nhất cho nhiều Access Patterns.

---

## 4. Đề xuất thiết kế Base Table (`PK` và `SK`)

- **Tên bảng dự kiến:** `EcommerceSingleTable`
- **Partition Key (`PK`):** String
- **Sort Key (`SK`):** String

| Thực thể | `PK` (Partition Key) | `SK` (Sort Key) | Giải thích cấu trúc Item Collection |
| :--- | :--- | :--- | :--- |
| **Customer** | `CUST#<CustomerID>` | `PROFILE` | Mỗi khách hàng là 1 item định danh duy nhất theo `CustomerID`. |
| **Order** | `ORD#<OrderID>` | `METADATA` | Đặt `Order` và `OrderItem` chung `PK = ORD#<OrderID>` để lấy thông tin đơn hàng + danh sách sản phẩm trong **1 lần Query**. |
| **OrderItem** | `ORD#<OrderID>` | `ITEM#<ProductID>` | Nằm chung Item Collection với `Order` tương ứng. |
| **Product** | `PROD#<ProductID>` | `METADATA` | Mỗi sản phẩm có thể truy xuất trực tiếp O(1) bằng `GetItem`. |
| **Category** *(tùy chọn)* | `CAT#<CategoryID>` | `METADATA` | Lưu thông tin mô tả danh mục nếu cần quản lý danh mục độc lập. |

### Ví dụ dữ liệu minh họa trong Base Table

| PK | SK | EntityType | Các thuộc tính dữ liệu tiêu biểu |
| :--- | :--- | :--- | :--- |
| `CUST#C001` | `PROFILE` | `Customer` | `FullName: "Nguyen Van A"`, `Email: "a@example.com"` |
| `PROD#P101` | `METADATA` | `Product` | `ProductName: "Ban phim co"`, `CategoryID: "CAT01"`, `Price: 1200000`, `CreatedAt: "2026-12-01T10:00:00Z"` |
| `ORD#O9001` | `METADATA` | `Order` | `CustomerID: "C001"`, `OrderStatus: "PENDING"`, `TotalAmount: 2400000`, `CreatedAt: "2026-12-05T08:30:00Z"` |
| `ORD#O9001` | `ITEM#P101` | `OrderItem` | `ProductName: "Ban phim co"`, `Quantity: 2`, `UnitPrice: 1200000` |

---

## 5. Đề xuất Global Secondary Index (GSI)

Vì Base Table chỉ truy vấn trực tiếp được theo `CustomerID`, `OrderID` và `ProductID`, ta cần bổ sung các **GSI** (sử dụng kỹ thuật **Sparse Index** — chỉ những item có chứa thuộc tính khóa GSI mới được chiếu vào index) để phục vụ các truy vấn còn lại:

### 5.1. `GSI1` — Truy vấn theo Customer-Orders, Category-Products và Email
- **Key Schema:** `GSI1PK` (String - Partition Key), `GSI1SK` (String - Sort Key)
- **Projection:** `ALL` (áp dụng thực tế trên `EcommerceSingleTable` để trả về đầy đủ thuộc tính trong 1 lần `Query`).
- **Ánh xạ thực thể:**
  - **Order** (tìm đơn hàng của 1 khách hàng): `GSI1PK = CUST#<CustomerID>`, `GSI1SK = ORD#<CreatedAt>#<OrderID>`
  - **Product** (tìm sản phẩm theo danh mục): `GSI1PK = CAT#<CategoryID>`, `GSI1SK = PROD#<CreatedAt>#<ProductID>`
  - **Customer** (tìm khách hàng theo Email): `GSI1PK = EMAIL#<Email>`, `GSI1SK = CUST#<CustomerID>`

### 5.2. `GSI2` — Truy vấn theo Order Status & Sản phẩm mới nhất
- **Key Schema:** `GSI2PK` (String - Partition Key), `GSI2SK` (String - Sort Key)
- **Projection:** `ALL`
- **Ánh xạ thực thể:**
  - **Order** (lấy đơn hàng theo trạng thái & thời gian): `GSI2PK = STATUS#<OrderStatus>`, `GSI2SK = ORD#<CreatedAt>#<OrderID>`
  - **Product** (lấy sản phẩm mới nhất): `GSI2PK = ENTITY#PRODUCT`, `GSI2SK = <CreatedAt>#<ProductID>` *(đã chốt sử dụng cho quy mô 10.952 items, truy vấn `ScanIndexForward=False`, `Limit=20` không cần chia shard)*.

### 5.3. Phương án `GSI3` *(Đã cân nhắc và không sử dụng)*
- Ở Tuần 1 nhóm có cân nhắc bổ sung `GSI3` (`GSI3PK = ORDER_MONTH#<YYYY-MM>`) nếu cần lọc đơn hàng theo khoảng thời gian không kèm trạng thái. Từ Tuần 2, nhóm chốt chuẩn hóa `AP-10` lọc theo cặp **`OrderStatus` + khoảng thời gian (`BETWEEN`)** trực tiếp trên **`GSI2`**, nên không cần tạo `GSI3` (giúp tiết kiệm chi phí ghi/lưu trữ trên Learner Lab).

---

## 6. Phân tích Local Secondary Index (LSI) và tính phù hợp

### 6.1. Đặc điểm của LSI trong DynamoDB
- **Phải khai báo ngay khi tạo bảng** (không thể thêm hoặc xóa sau khi bảng đã tồn tại).
- **Dùng chung Partition Key (`PK`)** với Base Table, chỉ thay đổi Sort Key (`SK`).
- **Giới hạn 10 GB cho mỗi Item Collection** (tất cả item có cùng `PK` ở Base Table + LSI không được vượt quá 10 GB).
- Hỗ trợ Strongly Consistent Read.

### 6.2. Đánh giá tính phù hợp cho bài toán E-Commerce
- **Không khuyến nghị dùng LSI** cho thiết kế hiện tại vì:
  1. Phần lớn các truy vấn phụ (`Email`, `Category`, `OrderStatus`, `Customer -> Orders`) đều cần **Partition Key khác** với Base Table, nên bắt buộc phải dùng **GSI**, LSI không giải quyết được.
  2. Giới hạn cứng **10 GB/Partition** của LSI có thể gây rủi ro nếu một thực thể tăng trưởng lớn hoặc cần mở rộng schema sau này.
  3. Việc không thể chỉnh sửa LSI sau khi tạo bảng làm giảm tính linh hoạt trong giai đoạn phát triển.
- **Kết luận:** Sử dụng **GSI** kết hợp thiết kế **Composite Sort Key** (`<Prefix>#<Timestamp>#<ID>`) trên Base Table là phương án phù hợp và linh hoạt hơn LSI.

---

## 7. Tài liệu liên quan

- Danh sách 10 Access Patterns chi tiết: [access-patterns.md](access-patterns.md)
- Kiến trúc tổng quan hệ thống: [system-architecture.md](system-architecture.md)
- Sơ đồ triển khai AWS: [aws-architecture-diagram.md](aws-architecture-diagram.md)
