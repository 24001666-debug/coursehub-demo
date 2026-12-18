# Feature spec – Buổi 7: bộ lọc `GET /sections`

## 1. Yêu cầu nghiệp vụ
Người dùng chọn "Chỉ hiện lớp còn chỗ" và lọc theo học phần; việc lọc do **Backend** quyết định.
Lớp còn chỗ là lớp có `remaining > 0` (cột `remaining` của view `v_section_summary`).
Khi không có tham số, API giữ nguyên hành vi cũ (tên trường, thứ tự `ORDER BY class_id`, phân trang `skip/limit`).

## 2. Contract

| Request | Mong đợi |
| --- | --- |
| `GET /sections` | Như trước Buổi 7; HTTP 200. |
| `GET /sections?available_only=true` | Chỉ các dòng `remaining > 0`; HTTP 200, có thể `[]`. |
| `GET /sections?course_code=INT2204` | Chỉ lớp của INT2204; chấp nhận chữ thường và khoảng trắng đầu/cuối. |
| `GET /sections?course_code=INT2204&available_only=true` | Thỏa cả hai điều kiện; không đổi tên trường. |
| `GET /sections?course_code=INT9999` | Không có lớp: HTTP 200 và `[]` (không phải 404). |
| `GET /sections?course_code=%20%20` | Coi như không truyền `course_code` (không lọc). |

## 3. Acceptance criteria
- **AC1** Không tham số: kết quả và thứ tự như cũ.
- **AC2** `available_only=true`: không còn lớp `remaining <= 0`.
- **AC3** `course_code` lọc đúng, không phân biệt hoa/thường, trim đầu/cuối.
- **AC4** Kết quả rỗng là `[]` + HTTP 200.
- **AC5** Không đổi schema, view, dữ liệu, `POST/DELETE /enrollments`, HTTP 409.
- **AC6** Checkbox React gửi `available_only=true` lên API và hiển thị dữ liệu server trả về (không lọc state ở client).

## 4. Ví dụ input → expected output (dùng cho unit test)
```
INPUT: WEB-01 (INT2204, remaining=0)
       WEB-02 (INT2204, remaining=2)
       DM-01  (INT2205, remaining=1)
available_only=true              -> [WEB-02, DM-01]
course_code=int2204              -> [WEB-01, WEB-02]
course_code=INT2204 + available  -> [WEB-02]
course_code=INT9999              -> []
(không tham số)                  -> [WEB-01, WEB-02, DM-01]
```

## 5. Quyết định thiết kế (khác bản mẫu của giáo trình)
Repository đã lọc **trong SQL** (`WHERE` có bind parameter + `LIMIT/OFFSET`, từ Buổi 5), nên **không** gọi
`filter_sections()` trong route (sẽ lọc hai lần và không giảm số dòng đọc từ PostgreSQL).
Thay vào đó:
- `section_filters.normalize_course_code()` được route dùng để chuẩn hóa `course_code` (đóng lỗ hổng AC3: trước đây không `strip()`).
- `section_filters.filter_sections()` là hàm thuần Python mô tả đúng contract, có 6 unit test độc lập DB.
- `test_sections_route.py` kiểm tra route sinh đúng điều kiện SQL + bind parameter bằng engine giả.

## 6. Ngoài phạm vi
Authentication/authorization, thay đổi schema/seed, deploy công khai.
