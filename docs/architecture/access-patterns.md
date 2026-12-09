# TÀI LIỆU TRUY VẤN NGHIỆP VỤ (ACCESS PATTERNS)

> **Trạng thái tài liệu:** Bản thiết kế ban đầu — Tuần 1 (Week 01). Dùng để đối chiếu và kiểm chứng tính đúng đắn của mô hình Single-Table trong [database-architecture.md](database-architecture.md).

---

## 1. Bảng tổng hợp Access Patterns (E-Commerce)

Tất cả các truy vấn dưới đây đều được thiết kế để sử dụng `GetItem` hoặc `Query` trên DynamoDB, **không sử dụng `Scan`**.

| ID | Access Pattern | Input | PK | SK | Index | Mục đích |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **AP-01** | Lấy thông tin Customer theo `CustomerID` | `CustomerID` | `CUST#<CustomerID>` | `= PROFILE` | Base Table | Xem hồ sơ chi tiết của một khách hàng (`GetItem`). |
| **AP-02** | Lấy danh sách Order của Customer | `CustomerID` | `GSI1PK = CUST#<CustomerID>` | `begins_with("ORD#")` | `GSI1` | Hiển thị lịch sử đơn hàng của khách hàng, sắp xếp theo thời gian (`Query`). |
| **AP-03** | Lấy chi tiết Order | `OrderID` | `ORD#<OrderID>` | `= METADATA` | Base Table | Lấy thông tin tổng quan đơn hàng: trạng thái, tổng tiền, ngày tạo (`GetItem`). |
| **AP-04** | Lấy danh sách OrderItem | `OrderID` | `ORD#<OrderID>` | `begins_with("ITEM#")` | Base Table | Lấy danh sách sản phẩm thuộc đơn hàng. *(Có thể gộp với AP-03 bằng 1 lệnh `Query` không lọc `SK`)*. |
| **AP-05** | Lấy thông tin Product | `ProductID` | `PROD#<ProductID>` | `= METADATA` | Base Table | Xem trang chi tiết một sản phẩm (`GetItem`). |
| **AP-06** | Lấy Product theo Category | `CategoryID` | `GSI1PK = CAT#<CategoryID>` | `begins_with("PROD#")` | `GSI1` | Hiển thị danh sách sản phẩm thuộc một danh mục, có thể sắp xếp mới nhất (`Query`). |
| **AP-07** | Lấy Order theo Status | `OrderStatus` | `GSI2PK = STATUS#<OrderStatus>` | `begins_with("ORD#")` | `GSI2` | Quản trị viên lọc đơn hàng theo trạng thái (`PENDING`, `SHIPPED`, `CANCELLED`...). |
| **AP-08** | Tìm Customer theo Email | `Email` | `GSI1PK = EMAIL#<Email>` | `begins_with("CUST#")` | `GSI1` | Hỗ trợ đăng nhập hoặc tra cứu khách hàng nhanh bằng địa chỉ Email (`Query`). |
| **AP-09** | Lấy danh sách Product mới nhất | `Limit` *(ví dụ: 20)* | `GSI2PK = ENTITY#PRODUCT` *(hoặc Sharded PK)* | `ScanIndexForward = False` | `GSI2` | Hiển thị sản phẩm mới ra mắt trên trang chủ. **[Cần xác nhận]** |
| **AP-10** | Lấy Order theo khoảng thời gian | `StartDate`, `EndDate` *(+ Status hoặc Month)* | `GSI2PK = STATUS#<Status>` *(hoặc `GSI3PK = ORDER_MONTH#<YYYY-MM>`)* | `BETWEEN <Start> AND <End>` | `GSI2` / `GSI3` | Thống kê hoặc tra cứu đơn hàng phát sinh trong khoảng thời gian. **[Cần xác nhận / Cần Index bổ sung]** |

---

## 2. Các truy vấn cần xác nhận hoặc cần Index bổ sung

### 2.1. AP-09: Lấy danh sách Product mới nhất (Nguy cơ Hot Partition)
- **Vấn đề:** Nếu mọi `Product` đều dùng chung một giá trị `GSI2PK = "ENTITY#PRODUCT"`, toàn bộ dữ liệu sản phẩm sẽ dồn vào một phân vùng logic duy nhất. Với bộ dữ liệu thử nghiệm 10.000 items trong đề tài, điều này vẫn hoạt động ổn định; tuy nhiên ở quy mô production lớn, nó có thể gây **Hot Partition**.
- **Phương án cần xác nhận:**
  - *Phương án 1 (Đơn giản cho quy mô 10.000 items):* Giữ `GSI2PK = "ENTITY#PRODUCT"`, `GSI2SK = <CreatedAt>#<ProductID>`, truy vấn với `ScanIndexForward=False` và `Limit=20`.
  - *Phương án 2 (Write Sharding):* Chia thành `N` shard (ví dụ `PROD#SHARD#0` đến `PROD#SHARD#4`), Lambda thực hiện `Query` song song 5 shard rồi gộp và sắp xếp lại top `N` mới nhất.

### 2.2. AP-10: Lấy Order theo khoảng thời gian (Phạm vi lọc & `GSI3`)
- **Vấn đề:** Cần xác định rõ yêu cầu nghiệp vụ là:
  - *Trường hợp A:* Lọc đơn hàng theo khoảng thời gian **kèm theo Status** (ví dụ: các đơn `COMPLETED` trong tuần qua) → **Đã hỗ trợ sẵn** bởi `GSI2` (`GSI2PK = STATUS#<Status>`, `GSI2SK BETWEEN ORD#<StartDate> AND ORD#<EndDate>`).
  - *Trường hợp B:* Lọc **tất cả** đơn hàng theo khoảng thời gian không phân biệt Status → Cần bổ sung **`GSI3`** sử dụng kỹ thuật **Time-Bucketing** (`GSI3PK = ORDER_MONTH#<YYYY-MM>`, `GSI3SK = <CreatedAt>#<OrderID>`).

---

## 3. Ví dụ ánh xạ truy vấn bằng `boto3` (Minh họa thiết kế)

*(Lưu ý: Đây là mã giả minh họa cách ánh xạ Access Pattern vào `boto3`, chưa phải mã nguồn Lambda hoàn chỉnh của dự án.)*

### Ví dụ 1: AP-03 + AP-04 — Lấy chi tiết Order và toàn bộ OrderItem trong 1 lần Query
```python
from boto3.dynamodb.conditions import Key

response = table.query(
    KeyConditionExpression=Key("PK").eq(f"ORD#{order_id}")
)
# Kết quả trả về gồm 1 item SK="METADATA" (Order) và nhiều item SK="ITEM#..." (OrderItem)
```

### Ví dụ 2: AP-06 — Lấy danh sách Product theo Category trên `GSI1`
```python
from boto3.dynamodb.conditions import Key

response = table.query(
    IndexName="GSI1",
    KeyConditionExpression=(
        Key("GSI1PK").eq(f"CAT#{category_id}") &
        Key("GSI1SK").begins_with("PROD#")
    ),
    ScanIndexForward=False,  # Sắp xếp mới nhất trước nếu GSI1SK = PROD#<CreatedAt>#<ProductID>
    Limit=20
)
```

---

## 4. Tài liệu liên quan

- Thiết kế bảng và khóa chi tiết: [database-architecture.md](database-architecture.md)
- Luồng xử lý qua API Gateway và Lambda: [system-architecture.md](system-architecture.md)
