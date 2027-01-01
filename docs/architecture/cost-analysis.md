# PHÂN TÍCH VÀ SO SÁNH CHI PHÍ DYNAMODB: ON-DEMAND VS PROVISIONED CAPACITY

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Bảng áp dụng:** `EcommerceSingleTable` (kèm `GSI1` và `GSI2`, Projection `ALL`)
* **Region tham chiếu:** `us-east-1` (N. Virginia)

---

## 1. Bảng đơn giá tham chiếu tại Region `us-east-1`

| Hạng mục | On-Demand (`PAY_PER_REQUEST`) | Provisioned (`PROVISIONED`) |
| :--- | :--- | :--- |
| **Ghi dữ liệu (Write)** | `$1.25` / 1.000.000 WRU *(hệ số 1x)* | `$0.00065` / WCU / giờ (~`$0.4745` / WCU / tháng 730h) |
| **Đọc dữ liệu (Read)** | `$0.25` / 1.000.000 RRU *(hệ số 1x)* | `$0.00013` / RCU / giờ (~`$0.0949` / RCU / tháng 730h) |
| **Lưu trữ (Storage)** | `$0.25` / GB / tháng | `$0.25` / GB / tháng |
| **AWS Free Tier** *(nếu tài khoản còn)* | Không áp dụng miễn phí RRU/WRU cố định | Miễn phí **25 WCU + 25 RCU + 25 GB** lưu trữ/tháng |

> **Lưu ý tác động của Single-Table + 2 GSI (`GSI1`, `GSI2`):**
> Mỗi thao tác ghi (`PutItem` / `UpdateItem`) một item có chứa đầy đủ `GSI1PK` và `GSI2PK` (như `Order` hoặc `Product`) sẽ tiêu tốn **1 WCU/WRU trên Base Table + 1 WCU/WRU trên `GSI1` + 1 WCU/WRU trên `GSI2` = 3 đơn vị ghi**. Do đó, chi phí ghi thực tế tỷ lệ thuận với số lượng GSI được chiếu.

---

## 2. Kết quả so sánh theo 3 kịch bản lưu lượng

*(Số liệu được tính bằng script [scripts/cost_comparison.py](../../scripts/cost_comparison.py) cho quy mô dữ liệu ~10.952 items ≈ `0.02 GB`, bao gồm cả Base Table + `GSI1` + `GSI2`).*

| Kịch bản | Lưu lượng giả định / tháng | On-Demand | Provisioned (không Free Tier) | Khuyến nghị |
| :--- | :--- | :---: | :---: | :--- |
| **1. Môi trường Phát triển / Đồ án** *(Lưu lượng thấp, chạy theo buổi)* | `50.000` lượt đọc<br>`15.000` lượt ghi (x3 với GSI) | **`~$0.07 / tháng`** | `~$1.71 / tháng` *(nếu đặt tối thiểu 3 RCU + 3 WCU cho Table + 2 GSI)* | **Chọn On-Demand** — Không phát sinh phí khi không gọi API, phù hợp AWS Learner Lab. |
| **2. Lưu lượng biến động thất thường** *(Flash Sale theo khung giờ)* | `1.500.000` lượt đọc<br>`300.000` lượt ghi (x3 = `900.000` WRU) | **`~$1.50 / tháng`** | `~$14.24 / tháng` *(nếu phải cấp sẵn 25 RCU + 25 WCU để gánh đỉnh tải)* | **Chọn On-Demand** — Tránh lãng phí tài nguyên dư thừa ngoài giờ cao điểm và tránh lỗi `Throttling`. |
| **3. Lưu lượng cao và ổn định 24/7** *(Production lớn)* | `30.000.000` lượt đọc<br>`5.000.000` lượt ghi (x3 = `15.000.000` WRU) | `$26.25 / tháng` | **`~$10.92 / tháng`** *(cấp đều 15 RCU + 20 WCU, tận dụng Auto Scaling)* | **Chọn Provisioned + Auto Scaling** — Tiết kiệm ~58% chi phí khi tải đều liên tục. |

---

## 3. Kết luận tối ưu chi phí cho dự án

1. **Trong phạm vi đồ án trên AWS Learner Lab:** Chế độ **On-Demand (`PAY_PER_REQUEST`)** là lựa chọn tối ưu nhất vì lưu lượng chỉ phát sinh lúc kiểm thử và quay demo; khi bấm `End Lab` giữa các buổi thì chi phí đọc/ghi bằng **$0**.
2. **Chi phí thực tế cuối đợt trên AWS Learner Lab:** Tài khoản chính `0582-6413-3670` ghi nhận **`Used $0.6 of $50`** (chỉ tiêu tốn **\$0.60** trong suốt quá trình triển khai và kiểm thử, xem minh chứng tại [05-learner-lab-cost-used.jpg](../worklogs/week-04/Picture/05-learner-lab-cost-used.jpg)).
