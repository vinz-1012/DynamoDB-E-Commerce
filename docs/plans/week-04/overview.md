# KẾ HOẠCH TỔNG QUAN TUẦN 4 (WEEK 04 PLAN - OVERVIEW)

* **Đề tài:** Designing a Single-Table Data Model for DynamoDB (E-Commerce)
* **Nhóm đề tài:** Databases
* **Môn học:** Cloud Computing đợt 2 – HK1 2026-2027
* **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng
* **Chủ đề Tuần 4:** Overall Testing, Cost Optimization, Resource Cleanup, Final Report & Demo Video
* **Thời gian thực hiện:** 28/12/2026 – 01/01/2027 *(Chốt & commit worklog **trước giờ nộp**)*
* **Nhóm thực hiện:** 2 thành viên (Member 1 & Member 2)

---

## 1. Mục tiêu tuần (Đủ 5 đầu việc bắt buộc)

1. **Kiểm thử tổng thể & Hiệu năng:** Chạy `scripts/benchmark_api.py` đo độ trễ (`min`, `avg`, `p50`, `p95`, `max`) và thông lượng qua HTTP API Gateway trên bộ dữ liệu 10.952 items; đối chiếu biểu đồ CloudWatch & DynamoDB Monitor.
2. **So sánh chi phí On-Demand và Provisioned Capacity:** Chạy `scripts/cost_comparison.py` và hoàn thiện `docs/architecture/cost-analysis.md` cho 3 kịch bản lưu lượng (thấp/thử nghiệm, biến động thất thường, ổn định cao), kèm báo cáo chi phí thực tế cuối đợt trên Learner Lab (`$Used / $50`).
3. **Video trình diễn (≤ 10 phút):** Quay và dựng video demo đầy đủ luồng từ DynamoDB → Lambda → API Gateway → CloudWatch → Benchmark & Chi phí *(thực hiện **TRƯỚC** khi dọn tài nguyên)*.
4. **Rà soát & Dọn dẹp tài nguyên:** Sau khi quay xong video demo và chụp ảnh chi phí, xóa toàn bộ tài nguyên phát sinh trên cả 2 tài khoản Lab (`7818-4236-9857` và `0582-6413-3670`) và chụp ảnh xác nhận Console trống.
5. **Báo cáo tổng kết cuối kỳ & Khai báo AI:** Hoàn thiện báo cáo tổng kết có đầy đủ **Mục khai báo sử dụng AI** cho cả 4 tuần và chốt worklog đúng hạn.

---

## 2. Tiến độ & Lịch Commit (28/12/2026 – 01/01/2027)

| Đợt / Ngày | Thành viên 1 (`vinz-1012` — 8.5h) | Thành viên 2 (`huynhphong1208` — 8.5h) |
| :--- | :--- | :--- |
| **Đợt 1**<br>**28–29/12** | **3.0h (28/12):** Lập kế hoạch Tuần 4 (`docs/plans/week-04/*`), viết & chạy `scripts/benchmark_api.py` đo hiệu năng qua API Gateway, chụp ảnh kết quả.<br>*Commit ngày 28/12.* | **3.0h (28–29/12):** Bật Lab tài khoản chính `0582-6413-3670` hỗ trợ chạy benchmark, chụp ảnh CloudWatch Dashboard, DynamoDB Monitor & số dư `$Used / $50`.<br>*Commit ngày 28–29/12.* |
| **Đợt 2**<br>**29–30/12** | **3.5h (29–30/12):** Viết `scripts/cost_comparison.py`, `scripts/cleanup_resources.py` và `docs/architecture/cost-analysis.md`; phối hợp TV2 quay Demo.<br>*Commit ngày 29–30/12.* | **3.5h (30/12):** Quay & dựng **Video Demo (≤ 10 phút)**; sau đó dọn dẹp sạch tài nguyên trên tài khoản chính `0582-6413-3670` và chụp ảnh xác nhận.<br>*Commit ngày 30/12.* |
| **Đợt 3**<br>**01/01/2027** | **2.0h (01/01/2027):** Xóa bảng thử nghiệm cũ trên tài khoản `7818-4236-9857`, hoàn thiện Báo cáo cuối kỳ (kèm **Mục khai báo AI 4 tuần**) và chốt `worklogs/week-04/member-1.md` **trước giờ nộp**.<br>*Commit trước giờ nộp.* | **2.0h (01/01/2027):** Rà soát link video, link ảnh, báo cáo cuối kỳ trên GitHub và chốt `worklogs/week-04/member-2.md` & `overview.md` **trước giờ nộp**.<br>*Commit trước giờ nộp.* |
| **Tổng cộng** | **8.5 giờ** | **8.5 giờ** |
