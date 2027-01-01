# NHẬT KÝ CÔNG VIỆC TUẦN 4 — MEMBER 2

* **Vai trò:** CloudWatch Monitoring during Load Test, Demo Video (≤ 10 min), Resource Cleanup & Final Review
* **Thời gian thực hiện:** 28/12/2026 – 01/01/2027
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Tổng ghi nhận: **8.5 giờ**)
* **Kế hoạch cá nhân:** [plans/week-04/member-2.md](../../plans/week-04/member-2.md)
* **Folder Video Demo (≤ 10 phút):** [Google Drive Demo Video](https://drive.google.com/drive/folders/1Wiq-8dQlDbInInEHUh3BHezA4mENU_OJ?usp=sharing)

---

## Bảng ghi nhận công việc thực tế

| Ngày | Nội dung công việc | Kết quả đạt được | Số giờ | Minh chứng (File, Ảnh & Commit) |
| :---: | :--- | :--- | :---: | :--- |
| **28/12/2026**<br>(Thứ 2) | Bật AWS Learner Lab tài khoản chính `0582-6413-3670` (`us-east-1`) phối hợp Member 1 chạy benchmark tải `45` request đồng thời; theo dõi **CloudWatch Dashboard** (`Ecommerce-Serverless-Monitor`), **DynamoDB Monitor** (`Latency`, `GSI2 Usage`) và kiểm tra số dư chi phí Learner Lab. | CloudWatch ghi nhận `Errors = 0`, `Duration 53.1–79.4 ms`; DynamoDB độ trễ nội bộ `1.0–3.5 ms` (không throttling); chi phí thực tế **`Used $0.6 of $50`**. | `3.0` | - Ảnh Dashboard: [02-cloudwatch-dashboard-load-test.jpg](Picture/02-cloudwatch-dashboard-load-test.jpg)<br>- Ảnh DynamoDB: [03-gsi2-usage](Picture/03-dynamodb-monitor-gsi2-usage.jpg), [04-latency](Picture/04-dynamodb-monitor-latency.jpg)<br>- Ảnh Chi phí: [05-learner-lab-cost-used.jpg](Picture/05-learner-lab-cost-used.jpg)<br>- Commit: [`bb02643`](https://github.com/vinz-1012/DynamoDB-E-Commerce/commit/bb02643) |
| **30/12/2026**<br>(Thứ 4) | Phối hợp Member 1 quay & dựng **Video Demo (≤ 10 phút)** (Lượt 2: trình diễn AWS Lambda `LabRole`, API Gateway 14 routes, chạy `test_e2e_api.py` `12/12 PASS`, CloudWatch Logs/Dashboard/Alarms và báo cáo chi phí `$0.6 / $50`); rà soát dọn dẹp tài nguyên sau demo bằng `scripts/cleanup_resources.py`. | Hoàn tất Video Demo đăng tải lên Google Drive và thực hiện dọn dẹp tài nguyên cuối đợt theo quy định. | `3.5` | - [Folder Video Demo (Google Drive)](https://drive.google.com/drive/folders/1Wiq-8dQlDbInInEHUh3BHezA4mENU_OJ?usp=sharing)<br>- [scripts/cleanup_resources.py](../../../scripts/cleanup_resources.py) |
| **01/01/2027**<br>(Thứ 6) | Rà soát toàn bộ repository GitHub (link tài liệu, ảnh minh chứng 4 tuần, link Video Demo), đối chiếu Báo cáo tổng kết cuối kỳ (kèm Mục khai báo AI 4 tuần) và chốt `member-2.md` + `overview.md` trước giờ nộp. | Toàn bộ hồ sơ dự án trên GitHub đầy đủ, nhất quán và chốt đúng hạn. | `2.0` | - `docs/worklogs/week-04/member-2.md`<br>- `docs/worklogs/week-04/overview.md` |

---

## Tổng kết cá nhân

- **Tổng số giờ thực tế:** **8.5 giờ** *(Đạt chỉ tiêu ≥ 8.0 giờ/tuần)*
- **Trạng thái:** Hoàn thành toàn bộ phần việc Tuần 4 của Member 2 (giám sát CloudWatch & DynamoDB khi chạy tải, ghi nhận chi phí cuối đợt `Used $0.6 of $50`, quay Video Demo, dọn tài nguyên và chốt hồ sơ trước giờ nộp).
