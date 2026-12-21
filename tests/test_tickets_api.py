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


def test_list_tickets_is_filtered_and_paginated(client: TestClient) -> None:
    for i in range(3):
        create_ticket(client, title=f"VPN ticket {i}", tags=["vpn"])
    create_ticket(client, title="Printer jam")

    response = client.get(TICKETS_URL, params={"tag": "vpn", "limit": 2, "offset": 1})

    body = response.json()
    assert body["total"] == 3
    assert [t["title"] for t in body["items"]] == ["VPN ticket 1", "VPN ticket 2"]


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


def test_change_status(client: TestClient) -> None:
    url = f"{TICKETS_URL}/{create_ticket(client)['id']}/status"

    assert client.post(url, json={"status": "in_progress"}).json()["status"] == "in_progress"
    assert client.post(url, json={"status": "open"}).status_code == status.HTTP_200_OK


def test_invalid_status_change_returns_409(client: TestClient) -> None:
    url = f"{TICKETS_URL}/{create_ticket(client)['id']}/status"

    response = client.post(url, json={"status": "resolved"})

    assert response.status_code == status.HTTP_409_CONFLICT


def test_comments(client: TestClient) -> None:
    url = f"{TICKETS_URL}/{create_ticket(client)['id']}/comments"
    comment = {"author": "agent@example.com", "body": "Could you send a screenshot?"}

    created = client.post(url, json=comment)
    listed = client.get(url)

    assert created.status_code == status.HTTP_201_CREATED
    assert [c["body"] for c in listed.json()] == [comment["body"]]
    assert client.get(f"{TICKETS_URL}/999/comments").status_code == status.HTTP_404_NOT_FOUND
