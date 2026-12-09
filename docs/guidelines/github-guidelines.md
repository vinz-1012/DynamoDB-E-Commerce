# QUY CHUẨN GITHUB & TÀI LIỆU (GITHUB GUIDELINES)

Tài liệu này quy định quy trình làm việc nhóm trên GitHub, cách quản lý nhánh, commit, Pull Request và chuẩn viết tài liệu Markdown/Mermaid.

---

## 1. Quy tắc đặt tên Branch

Sử dụng mô hình nhánh đơn giản, rõ ràng cho nhóm 2 thành viên:

| Loại nhánh | Quy ước đặt tên | Mục đích |
| :--- | :--- | :--- |
| Nhánh chính | `main` | Lưu trữ phiên bản ổn định, tài liệu và mã nguồn đã được kiểm duyệt. |
| Nhánh phát triển | `dev` | Nhánh tích hợp công việc của hai thành viên trước khi gộp vào `main`. |
| Nhánh tính năng | `feature/<ten-chuc-nang>` | Phát triển chức năng mới (ví dụ: `feature/lambda-order-api`). |
| Nhánh tài liệu | `docs/<noi-dung>` | Soạn thảo hoặc cập nhật tài liệu (ví dụ: `docs/week-01-architecture`). |
| Nhánh sửa lỗi | `fix/<mo-ta-loi>` | Khắc phục lỗi phát sinh (ví dụ: `fix/gsi1-key-mapping`). |

- **Lưu ý:** Không push trực tiếp các thay đổi lớn lên `main` mà chưa qua kiểm tra giữa hai thành viên.

---

## 2. Quy tắc Commit (Conventional Commits)

Mỗi commit message phải ngắn gọn, rõ ràng theo định dạng:

```text
<type>(<scope>): <mô tả ngắn gọn>
```

Các `<type>` phổ biến:
- `docs`: Thêm hoặc chỉnh sửa tài liệu (`docs/architecture/`, `docs/plans/`, `docs/worklogs/`).
- `feat`: Thêm chức năng mới hoặc script mới.
- `fix`: Sửa lỗi logic, lỗi tài liệu hoặc lỗi cấu hình.
- `refactor`: Tái cấu trúc mã nguồn/tài liệu nhưng không thay đổi hành vi.
- `chore`: Công việc cấu hình, cập nhật `.gitignore`, dọn dẹp file.

**Ví dụ:**
- `docs(week-01): add single-table database architecture and access patterns`
- `docs(guidelines): define aws learner lab tagging and region rules`

---

## 3. Quy tắc Pull Request (PR)

1. Mỗi thành viên khi hoàn thành phần việc trên nhánh `docs/...` hoặc `feature/...` sẽ tạo Pull Request về nhánh `dev` (hoặc `main` đối với tài liệu đã thống nhất).
2. Tiêu đề PR theo chuẩn Commit Message; phần mô tả PR nêu rõ:
   - Các file đã thay đổi/thêm mới.
   - Liên kết tới mục tiêu tuần trong `docs/plans/week-XX/`.
3. Thành viên còn lại thực hiện **review chéo** (kiểm tra tính nhất quán PK/SK, chính tả, link Markdown, sơ đồ Mermaid) trước khi Merge.

---

## 4. Quy tắc quản lý tài liệu Markdown

- **Cấu trúc thư mục cố định:**
  - `docs/architecture/`: Tài liệu thiết kế kiến trúc hệ thống và cơ sở dữ liệu.
  - `docs/guidelines/`: Các quy chuẩn chung của dự án.
  - `docs/plans/week-XX/`: Kế hoạch chi tiết từng tuần (`overview.md`, `member-1.md`, `member-2.md`).
  - `docs/worklogs/week-XX/`: Nhật ký công việc thực tế từng tuần.
- **Liên kết tương đối (Relative Links):** Luôn sử dụng đường dẫn tương đối giữa các file Markdown trong repository (ví dụ: `[access-patterns.md](../architecture/access-patterns.md)`).
- **Không tạo file trùng lặp:** Cập nhật trực tiếp vào file hiện có thay vì tạo các bản sao như `architecture_v2.md` hay `final_plan.md`.
- **Trung thực dữ liệu:** Tuyệt đối không ghi trước kết quả hoặc ngày giờ hoàn thành giả trong `worklogs/`.

---

## 5. Quy tắc quản lý sơ đồ Mermaid

- Đặt sơ đồ trực tiếp trong khối mã ` ```mermaid ... ``` ` ngay trong tài liệu Markdown liên quan để dễ hiển thị trên GitHub.
- Sử dụng nhãn tiếng Việt hoặc tiếng Anh ngắn gọn, đặt trong dấu ngoặc kép `"..."` nếu chứa ký tự đặc biệt như `(`, `)`, `/`, `<br/>`.
- Mỗi sơ đồ bắt buộc phải có phần **chú thích thành phần** và **giải thích luồng dữ liệu** đi kèm bên dưới.
