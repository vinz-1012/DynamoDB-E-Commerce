# NHẬT KÝ CÔNG VIỆC TUẦN 4 — MEMBER 1

* **Vai trò:** Performance Benchmark, DynamoDB Cost Comparison, Cleanup Script & Final Report
* **Thời gian thực hiện:** 28/12/2026 – 01/01/2027
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-04/member-1.md](../../plans/week-04/member-1.md)
* **Folder Video Demo (≤ 10 phút):** [Google Drive Demo Video](https://drive.google.com/drive/folders/1Wiq-8dQlDbInInEHUh3BHezA4mENU_OJ?usp=sharing)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **28/12/2026**<br>(Thứ 2) | Lập kế hoạch Tuần 4 (`docs/plans/week-04/*`), viết `scripts/benchmark_api.py` và chạy kiểm thử hiệu năng thực tế qua HTTP API Gateway (`5` rounds/endpoint, `10` luồng đồng thời). | Đạt **45/45 requests thành công (`0` lỗi)**, thông lượng **10.58 req/s**, độ trễ `p50 = 782.3 ms`, `p95 = 1086.1 ms`; DynamoDB độ trễ nội bộ `1.0–3.5 ms`. | `3.0` | - [plans/week-04/](../../plans/week-04/overview.md)<br>- [scripts/benchmark_api.py](../../../scripts/benchmark_api.py)<br>- Ảnh Terminal: [01-benchmark-api-terminal.png](Picture/01-benchmark-api-terminal.png)<br>- Commit: [`722133e`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/722133e) |
| **29/12/2026**<br>(Thứ 3) | Viết `scripts/cost_comparison.py`, `scripts/cleanup_resources.py` và tài liệu phân tích chi phí `docs/architecture/cost-analysis.md`; rà soát đồng bộ toàn bộ `docs/architecture/`, `docs/guidelines/` và `README.md`; chuẩn bị kịch bản quay Video Demo 2 thành viên. | Hoàn thiện bảng so sánh chi phí On-Demand vs Provisioned (`us-east-1`, hệ số ghi x3 cho `GSI1`+`GSI2`) và đồng bộ toàn bộ tài liệu kiến trúc + `README.md`. | `3.5` | - [cost_comparison.py](../../../scripts/cost_comparison.py), [cleanup_resources.py](../../../scripts/cleanup_resources.py)<br>- [cost-analysis.md](../../architecture/cost-analysis.md)<br>- Commits: [`ca0e6da`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/ca0e6da), [`412ea66`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/412ea66), [`a025497`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/a025497) |
| **30/12 – 01/01/2027**<br>(Thứ 4 – Thứ 6) | Phối hợp Member 2 quay Video Demo (Lượt 1: Kiến trúc Single-Table, DynamoDB 10.952 items, Benchmark & Chi phí); rà soát dọn dẹp tài nguyên trên tài khoản `7818-4236-9857`; hoàn thiện Báo cáo tổng kết cuối kỳ (đầy đủ 4 tuần + Mục khai báo AI) và chốt worklog trước giờ nộp. | Hoàn tất Video Demo (≤ 10 phút), dọn sạch tài nguyên AWS và chốt hồ sơ nộp cuối kỳ đúng hạn. | `2.0` | - [Folder Video Demo (Google Drive)](https://drive.google.com/drive/folders/1Wiq-8dQlDbInInEHUh3BHezA4mENU_OJ?usp=sharing)<br>- `docs/worklogs/week-04/member-1.md` *(Commit trước giờ nộp)* |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Đã hoàn thành phần việc kiểm thử hiệu năng, phân tích so sánh chi phí On-Demand vs Provisioned, chuẩn bị script dọn dẹp tài nguyên, đồng bộ tài liệu repo và quay Video Demo.
