"""Test HTTP cho GET /sections bằng engine giả: không cần PostgreSQL.

Chứng minh: query parameter được parse đúng, được chuẩn hóa và đi vào SQL qua
bind parameter. KHÔNG chứng minh SQL chạy đúng trên PostgreSQL thật (xem
scripts/smoke_release.py và bước regression qua Compose).
"""
import pytest
from fastapi.testclient import TestClient

from backend.app import main


class FakeResult:
    def mappings(self):
        return self

    def all(self):
        return []


class FakeConnection:
    def __init__(self, calls):
        self.calls = calls

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, statement, parameters):
        self.calls.append((str(statement), dict(parameters)))
        return FakeResult()


class FakeEngine:
    def __init__(self):
        self.calls = []

    def connect(self):
        return FakeConnection(self.calls)


@pytest.fixture()
def client_and_calls(monkeypatch):
    fake = FakeEngine()
    monkeypatch.setattr(main, "engine", fake)
    return TestClient(main.app), fake.calls


def test_no_params_has_no_where_clause_and_returns_200_empty_list(client_and_calls):
    client, calls = client_and_calls
    response = client.get("/sections")

    assert response.status_code == 200
    assert response.json() == []
    sql, params = calls[0]
    assert "WHERE" not in sql
    assert "ORDER BY section.class_id" in sql
    assert "course_code" not in params


def test_available_only_adds_remaining_condition(client_and_calls):
    client, calls = client_and_calls
    assert client.get("/sections?available_only=true").status_code == 200

    assert "section.remaining > 0" in calls[0][0]


def test_course_code_is_trimmed_uppercased_and_bound(client_and_calls):
    client, calls = client_and_calls
    assert client.get("/sections", params={"course_code": " int2204 "}).status_code == 200

    sql, params = calls[0]
    assert params["course_code"] == "INT2204"
    assert ":course_code" in sql and "INT2204" not in sql  # bind parameter, không nối chuỗi


def test_blank_course_code_means_no_filter(client_and_calls):
    client, calls = client_and_calls
    assert client.get("/sections", params={"course_code": "   "}).status_code == 200

    assert "course_code" not in calls[0][1]


def test_combined_filters(client_and_calls):
    client, calls = client_and_calls
    response = client.get("/sections?course_code=int2204&available_only=true")

    assert response.status_code == 200
    sql, params = calls[0]
    assert "section.remaining > 0" in sql and ":course_code" in sql
    assert params["course_code"] == "INT2204"
