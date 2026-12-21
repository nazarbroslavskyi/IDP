import logging

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from helpdesk.api.deps import get_ticket_service
from helpdesk.core.decorators import log_duration
from helpdesk.main import app

TICKETS_URL = "/api/v1/tickets"


def test_not_found_uses_common_error_format(client: TestClient) -> None:
    response = client.get(f"{TICKETS_URL}/42")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {
        "error": {"code": "not_found", "message": "Ticket 42 not found", "details": []}
    }


def test_conflict_uses_common_error_format(client: TestClient) -> None:
    body = {"title": "VPN down", "description": "Error 809", "requester_email": "a@example.com"}
    ticket_id = client.post(TICKETS_URL, json=body).json()["id"]

    response = client.post(f"{TICKETS_URL}/{ticket_id}/status", json={"status": "resolved"})

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["error"]["code"] == "conflict"


def test_validation_error_lists_invalid_fields(client: TestClient) -> None:
    response = client.post(TICKETS_URL, json={"title": "VPN down"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert {d["field"] for d in error["details"]} == {
        "body.description",
        "body.requester_email",
    }


def test_unexpected_error_hides_internals() -> None:
    def broken_service() -> None:
        raise RuntimeError("database password is hunter2")

    app.dependency_overrides[get_ticket_service] = broken_service
    try:
        with TestClient(app, raise_server_exceptions=False) as client:
            response = client.get(TICKETS_URL)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.json()["error"] == {
        "code": "internal_error",
        "message": "Internal server error",
        "details": [],
    }


def test_log_duration_keeps_result_and_logs(caplog: pytest.LogCaptureFixture) -> None:
    @log_duration
    def add(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.DEBUG):
        assert add(2, 3) == 5

    assert add.__name__ == "add"
    assert "add took" in caplog.text
