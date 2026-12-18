# CourseHub Week 07 - Release Candidate

## Spec / Implementation
- Branch: `week07-release-candidate` (từ `main`, đã gồm Buổi 6: Docker + CI).
- PR / reviewer / commit: ⬜ (điền link PR, tên reviewer, commit hash sau khi mở PR)
- Feature: lọc `GET /sections` (`available_only`, `course_code`). Spec: `docs/feature_spec_week07.md`.
  - AC1–AC5: PASS (xem Testing).
  - AC6: PASS. Tick checkbox tạo request `GET /api/sections?skip=0&limit=11&available_only=true` (HTTP 200); lớp hết chỗ DM-01 biến mất khỏi bảng, 4 lớp còn lại đều có remaining > 0. Request `courses` và `enrollments` không bị tải lại.
- Hiện trạng repo: lọc SQL + phân trang đã có từ Buổi 5. Diff Buổi 7 gồm: `section_filters.py` (mới), import và chuẩn hóa `course_code` trong route, test, smoke script, docs.
- Cách tự kiểm chứng: `python -m pytest backend/tests -q`, `python scripts/smoke_release.py`.

## Testing

### Chạy trên máy cá nhân
- `python -m pytest backend/tests -q`: **14 passed** (3 cũ + 6 `test_section_filters` + 5 `test_sections_route`).
- `npm test`: 9 passed. `npm run build`: OK.
- `docker compose up --build`: Compose chạy, giao diện mở được ở http://127.0.0.1:8080.
- `python scripts/smoke_release.py` qua Nginx:8080:
  - PASS `GET /api/health` (HTTP 200 + JSON object)
  - PASS `GET /api/sections?available_only=true` (4 lớp)
  - PASS `GET /api/sections?course_code=INT9999` (`[]` + HTTP 200)
- Regression trên giao diện (DevTools Network):
  - POST đăng ký RACE-01: HTTP **201**.
  - DELETE hủy RACE-01: HTTP **204** (body rỗng); đã hủy, dữ liệu trở về như ban đầu.
  - GET enrollments với mã không tồn tại `99999999`: HTTP **404**; giao diện hiện "HTTP 404: Khong tim thay sinh vien".
  - HTTP **409** (đăng ký lớp đã hết chỗ): **chưa thử trên giao diện ở máy cá nhân**; xem kết quả kiểm bằng DB tạm bên dưới.

### Kiểm thử bổ sung (PostgreSQL tạm dựng từ `database/*.sql` + dữ liệu seed, tách khỏi DB học)
- Bài 2 (mutation): đổi `> 0` thành `>= 0` làm **2 test đỏ** (`available_only`, `combined`); đã khôi phục, 6/6 xanh.
- API: mặc định 4 lớp; `available_only=true` -> PY-01, WEB-01, WEB-02; `course_code=" int2204 "` -> WEB-01, WEB-02; `INT9999` -> `[]`.
- Regression: POST hợp lệ **201**; POST trùng **409**; lấp suất cuối **201** rồi người khác đăng ký **409** (không over-enroll); sinh viên không tồn tại **404**; DELETE **204**; DELETE lại **404**; `enrollment_events` ghi CREATED/CANCELLED đúng.
- Giới hạn: DB tạm khác dữ liệu trên máy (ví dụ không có lớp RACE-01), nên số lớp trả về không trùng nhau. Test 409 trên DB tạm chỉ chứng minh logic, không thay thế việc thử trên DB học.

### CI
- GitHub Actions (Backend / Frontend / Docker): ⬜ PASS/FAIL (điền sau khi mở PR).

## AI / Security
- 1 đề xuất AI đã dùng: `normalize_course_code()` dùng chung giữa route và helper; xác minh bằng `test_blank_course_code_means_no_filter` và `test_course_code_is_trimmed_uppercased_and_bound`.
- 1 đề xuất đã từ chối: chèn `return filter_sections(rows, ...)` vào route như mẫu giáo trình. Lý do: SQL đã lọc + phân trang, lọc thêm bằng Python chỉ lặp việc và không giảm số dòng đọc từ DB.
- Demo có auth? **Không.** Read-only? Không (`DEMO_READ_ONLY` chưa làm). Dữ liệu giả? Chỉ dữ liệu thực hành. **Không public khi chưa có auth và write-guard.**

## Release / Demo
- URL local: http://127.0.0.1:8080
- Public URL: không có.
- Known issues:
  - `database/01_schema.sql` dòng 33 từng gõ nhầm `REATE TABLE class_sections` (đã sửa ở commit riêng); trước khi sửa, dựng DB mới từ file này sẽ lỗi.
  - FastAPI cảnh báo "Duplicate Operation ID create_enrollment_enrollments_post": `POST /enrollments` được khai báo bằng hai decorator liên tiếp trong `main.py` (có từ trước, chưa sửa vì ngoài phạm vi).
  - `GET /sections` mặc định chỉ trả 10 lớp đầu (`limit=10`), hành vi cũ, giữ nguyên.
  - `StarletteDeprecationWarning` về `httpx` trong test: không ảnh hưởng kết quả.