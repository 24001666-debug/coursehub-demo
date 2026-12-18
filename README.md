# CourseHub demo

React → (Nginx) → FastAPI → PostgreSQL. Môi trường thực hành, **không có xác thực**: không dùng dữ liệu thật, không public khi chưa chặn ghi ở Backend.

## Chạy kiểm thử
```bash
pip install -r backend/requirements-dev.txt
python -m pytest backend/tests -q          # không cần PostgreSQL (DB_* chỉ cần có giá trị)
cd frontend && npm ci && npm test && npm run build
```

## Chạy bằng Docker Compose
```bash
cp backend/.env.docker.example backend/.env.docker   # điền thông tin PostgreSQL trên máy bạn
docker compose up --build
# UI: http://127.0.0.1:8080   API qua Nginx: http://127.0.0.1:8080/api/sections
python scripts/smoke_release.py                      # smoke test chỉ đọc
```

## GET /sections
Tham số tùy chọn: `available_only` (bool), `course_code`, `q`, `skip`, `limit`. Xem `docs/feature_spec_week07.md`.

## Tài liệu
`docs/feature_spec_week07.md`, `docs/week07_notes.md`.
