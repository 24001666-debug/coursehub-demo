# CourseHub Week 07 - Release Candidate

## Spec / Implementation
- Branch: `week07-release-candidate` (từ `main`, đã gồm Buổi 6: Docker + CI).
- PR / reviewer / commit: _(điền sau khi mở PR)_
- Feature: lọc `GET /sections` (`available_only`, `course_code`) – AC1..AC6: AC1–AC5 PASS (xem Testing); AC6 PASS theo đọc mã (`App.jsx` đưa `onlyAvailable` vào query và dependency của Effect), **cần chụp Network trên máy bạn**.
- Hiện trạng repo: lọc SQL + phân trang đã có từ Buổi 5. Diff Buổi 7 chỉ gồm: `section_filters.py` (mới), import + chuẩn hóa `course_code` trong route, test, smoke script, docs.
- Cách tự kiểm chứng: `python -m pytest backend/tests -q`, `python scripts/smoke_release.py`.

## Testing (kết quả chạy thật)
- `pytest backend/tests -q`: **14 passed** (3 cũ + 6 `test_section_filters` + 5 `test_sections_route`).
- Bài 2 (mutation): đổi `> 0` thành `>= 0` -> **2 test đỏ** (`available_only`, `combined`); đã khôi phục -> 6/6 xanh.
- `npm test`: 9 passed (không đổi). `npm run build`: OK.
- Smoke qua Nginx:8080 -> backend: 3 PASS (`/api/health`, `available_only=true`, `course_code=INT9999` -> `[]`); trỏ sai địa chỉ -> exit 1.
- API trên PostgreSQL thật (DB tạm dựng từ `database/*.sql`, dữ liệu seed): mặc định 4 lớp; `available_only=true` -> PY-01, WEB-01, WEB-02; `course_code=" int2204 "` -> WEB-01, WEB-02; INT9999 -> `[]`.
- Regression: POST hợp lệ **201**; POST trùng **409**; lấp suất cuối **201** rồi người khác đăng ký **409** (remaining=0, không over-enroll); sinh viên không tồn tại **404**; DELETE **204** (body rỗng); DELETE lại **404**; `enrollment_events` ghi CREATED/CANCELLED đúng.
- **Chưa làm / cần làm trên máy bạn:** `docker compose up --build` với PostgreSQL trên host, ảnh DevTools Network (tick/bỏ tick checkbox), CI trên GitHub sau khi push.

## AI / Security
- 1 đề xuất AI đã dùng: `normalize_course_code()` dùng chung giữa route và helper; xác minh bằng `test_blank_course_code_means_no_filter` và `test_course_code_is_trimmed_uppercased_and_bound`.
- 1 đề xuất đã từ chối: chèn `return filter_sections(rows, ...)` vào route như mẫu giáo trình. Lý do: SQL đã lọc + phân trang; lọc thêm bằng Python chỉ lặp việc, không giảm rows đọc từ DB.
- Demo có auth? **Không.** Read-only? Không (chế độ `DEMO_READ_ONLY` chưa làm). Dữ liệu giả? Chỉ dữ liệu thực hành. **Không public khi chưa có auth/write-guard.**

## Release / Demo
- URL local: http://127.0.0.1:8080
- Public URL: không có.
- Known issues:
  - `database/01_schema.sql` dòng 33 từng gõ nhầm `REATE TABLE class_sections` (đã sửa ở commit riêng); script không chạy được nếu dựng DB mới từ file.
  - FastAPI cảnh báo "Duplicate Operation ID create_enrollment_enrollments_post": `POST /enrollments` được khai báo bằng hai decorator liên tiếp trong `main.py` (có từ trước, chưa sửa vì ngoài phạm vi).
  - `GET /sections` mặc định chỉ trả 10 lớp đầu (`limit=10`) – hành vi cũ, giữ nguyên.
