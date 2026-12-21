from typing import Any

from fastapi import status
from fastapi.testclient import TestClient

TICKETS_URL = "/api/v1/tickets"
NEW_TICKET: dict[str, Any] = {
    "title": "Cannot connect to VPN",
    "description": "Error 809",
    "requester_email": "anna@example.com",
}


def create_ticket(client: TestClient, **overrides: Any) -> dict[str, Any]:
    response = client.post(TICKETS_URL, json=NEW_TICKET | overrides)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


def test_create_ticket(client: TestClient) -> None:
    ticket = create_ticket(client)

    assert ticket["id"] == 1
    assert ticket["status"] == "open"
    assert ticket["priority"] == "medium"
    assert ticket["assignee"] is None


def test_create_ticket_with_invalid_body_returns_422(client: TestClient) -> None:
    response = client.post(TICKETS_URL, json=NEW_TICKET | {"requester_email": "nope"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_get_ticket(client: TestClient) -> None:
    created = create_ticket(client)

    response = client.get(f"{TICKETS_URL}/{created['id']}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == created


def test_get_missing_ticket_returns_404(client: TestClient) -> None:
    response = client.get(f"{TICKETS_URL}/999")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_list_tickets(client: TestClient) -> None:
    create_ticket(client, title="First ticket")
    create_ticket(client, title="Second ticket")

    response = client.get(TICKETS_URL)

    assert [t["title"] for t in response.json()] == ["First ticket", "Second ticket"]


def test_update_ticket(client: TestClient) -> None:
    created = create_ticket(client)

    response = client.patch(
        f"{TICKETS_URL}/{created['id']}",
        json={"priority": "urgent", "assignee": "agent@example.com"},
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert (body["priority"], body["assignee"]) == ("urgent", "agent@example.com")
    assert body["title"] == created["title"]


def test_delete_ticket(client: TestClient) -> None:
    created = create_ticket(client)
    url = f"{TICKETS_URL}/{created['id']}"

    assert client.delete(url).status_code == status.HTTP_204_NO_CONTENT
    assert client.get(url).status_code == status.HTTP_404_NOT_FOUND
    assert client.delete(url).status_code == status.HTTP_404_NOT_FOUND
