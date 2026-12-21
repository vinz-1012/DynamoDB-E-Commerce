# KẾ HOẠCH CHI TIẾT TUẦN 3 — MEMBER 2

* **Vai trò:** Input Validation, Error Handling, Security & CloudWatch Monitoring (`src/`, `tests/`, AWS Console)
* **Thời gian thực hiện:** 21/12/2026 – 25/12/2026
* **Chỉ tiêu thời gian:** Tối thiểu **8.0 giờ** (Dự kiến: **8.5 giờ**)
* **Kế hoạch tổng quan:** [overview.md](overview.md)

*(Lưu ý từ GVHD: Commit rải đều qua từng đợt trong tuần, không dồn các commit vào ngày cuối).*

---

## Bảng phân rã công việc & Lịch Commit

| Ngày | Nội dung công việc chi tiết | Thời lượng | Sản phẩm & File Commit |
| :---: | :--- | :---: | :--- |
| **21–22/12/2026**<br>(Thứ 2 – Thứ 3) | - Siết chặt Input Validation (regex `Email`, ID, `price > 0`, `quantity > 0`, `OrderStatus` hợp lệ) và Error Handling (`400`/`404`/`409`/`500`, không lộ stack trace) trong `src/`.<br>- Bổ sung Structured JSON Logging trong các Lambda handlers.<br>- Cập nhật `tests/test_api_handlers.py` kiểm thử các case lỗi mới. | 3.0 giờ | - `src/utils/*`, `src/services/*`, `src/handlers/*`<br>- `tests/test_api_handlers.py` |
| **23–24/12/2026**<br>(Thứ 4 – Thứ 5) | - Deploy bản cập nhật 3 Lambda functions lên tài khoản chính `0582-6413-3670` (`us-east-1`, `LabRole`, Tags `Project`, `Owner`).<br>- Cấu hình CloudWatch: đặt Log Retention = 7 ngày cho 3 Log Groups, tạo Dashboard `Ecommerce-Serverless-Monitor` và CloudWatch Alarms (`Errors >= 1`, `Duration > 3000ms`).<br>- Chụp ảnh minh chứng CloudWatch Logs, Dashboard, Alarms. | 3.0 giờ | - Ảnh CloudWatch (`docs/worklogs/week-03/Picture/`) |
| **25/12/2026**<br>(Thứ 6) | - Phối hợp Member 1 chạy test tích hợp end-to-end trên `https://qny9v9r1vj.execute-api.us-east-1.amazonaws.com` (bao gồm kích hoạt thử case lỗi để kiểm chứng CloudWatch Logs & Alarm).<br>- Rà soát bảo mật (`LabRole`, CORS, không lộ key) và chốt `worklogs/week-03/member-2.md` + `overview.md`. | 2.5 giờ | - Ảnh test tích hợp + Alarm<br>- `docs/worklogs/week-03/member-2.md`, `overview.md` |
| | **TỔNG CỘNG** | **8.5 giờ** | |
