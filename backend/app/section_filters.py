"""Bộ lọc thuần Python cho kết quả GET /sections của CourseHub (Buổi 7).

Module không mở connection và không ghi PostgreSQL. Nó dùng cho hai việc:
- ``normalize_course_code``: chuẩn hóa tham số course_code; route GET /sections
  dùng hàm này trước khi đưa vào câu SQL có bind parameter.
- ``filter_sections``: mô tả contract lọc trên danh sách dòng đã đọc; được unit
  test độc lập với database và dùng làm "bản đặc tả chạy được" của bộ lọc SQL.
"""
from __future__ import annotations

from typing import Any, Mapping


def normalize_course_code(course_code: str | None) -> str:
    """Trim + upper; None hoặc chuỗi toàn khoảng trắng -> '' (nghĩa là không lọc)."""
    return (course_code or "").strip().upper()


def filter_sections(
    rows: list[Mapping[str, Any]],
    *,
    course_code: str | None = None,
    available_only: bool = False,
) -> list[Mapping[str, Any]]:
    """Giữ thứ tự nguồn; không sửa dữ liệu và không ghi database."""
    code = normalize_course_code(course_code)
    return [
        row
        for row in rows
        if (not code or str(row["course_code"]).upper() == code)
        and (not available_only or int(row["remaining"]) > 0)
    ]
