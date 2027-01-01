# KẾ HOẠCH CHI TIẾT TUẦN 4 — MEMBER 1

* **Vai trò:** Performance Benchmark, DynamoDB Cost Comparison, Cleanup Script & Final Report
* **Thời gian thực hiện:** 28/12/2026 – 01/01/2027
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch tổng quan:** [overview.md](overview.md)

---

## Bảng phân rã công việc & Lịch Commit (Chốt trước giờ nộp)

| Ngày | Nội dung công việc chi tiết | Thời lượng | Sản phẩm & File Commit |
| :---: | :--- | :---: | :--- |
| **28/12/2026**<br>(Thứ 2) | - Lập kế hoạch Tuần 4 (`docs/plans/week-04/*`).<br>- Viết `scripts/benchmark_api.py` và chạy kiểm thử hiệu năng thực tế qua API Gateway (đo `min`, `avg`, `p50`, `p95`, `max` latency cho đọc/ghi & chạy tải đồng thời).<br>- Chụp ảnh kết quả benchmark terminal. | 3.0 giờ | - `docs/plans/week-04/*`<br>- `scripts/benchmark_api.py`<br>- Ảnh kết quả benchmark |
| **29–30/12/2026**<br>(Thứ 3 – Thứ 4) | - Viết `scripts/cost_comparison.py`, `scripts/cleanup_resources.py` và tài liệu phân tích chi phí `docs/architecture/cost-analysis.md` (On-Demand vs Provisioned Capacity trên `us-east-1`).<br>- Phối hợp với Member 2 quay **Video Demo (≤ 10 phút)**. | 3.5 giờ | - `scripts/cost_comparison.py`<br>- `scripts/cleanup_resources.py`<br>- `docs/architecture/cost-analysis.md` |
| **01/01/2027**<br>(Thứ 6) | - Dọn dẹp bảng DynamoDB thử nghiệm cũ trên tài khoản `7818-4236-9857` và chụp ảnh xác nhận.<br>- Hoàn thiện **Báo cáo tổng kết cuối kỳ** (đầy đủ 4 tuần + **Mục khai báo AI**).<br>- Chốt `docs/worklogs/week-04/member-1.md` **trước giờ nộp**. | 2.0 giờ | - Báo cáo cuối kỳ + Ảnh dọn tài nguyên<br>- `docs/worklogs/week-04/member-1.md` |
| | **TỔNG CỘNG** | **8.5 giờ** | |
