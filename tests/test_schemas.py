from typing import Any

import pytest
from pydantic import ValidationError

from helpdesk.domain.models import Ticket, TicketPriority, TicketStatus
from helpdesk.schemas.tickets import TicketCreate, TicketRead, TicketUpdate

VALID_TICKET: dict[str, Any] = {
    "title": "  Cannot connect to VPN  ",
    "description": "Error 809",
    "requester_email": "anna@example.com",
}


def test_ticket_create_normalizes_input() -> None:
    ticket = TicketCreate.model_validate(VALID_TICKET | {"tags": ["VPN", "network", "vpn"]})

    assert ticket.title == "Cannot connect to VPN"
    assert ticket.priority is TicketPriority.MEDIUM
    assert ticket.tags == ["vpn", "network"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "ab"),
        ("title", "x" * 201),
        ("description", "   "),
        ("requester_email", "not-an-email"),
        ("priority", "critical"),
        ("tags", ["has space"]),
        ("tags", [f"tag-{i}" for i in range(11)]),
        ("status", "closed"),
    ],
)
def test_ticket_create_rejects_invalid_input(field: str, value: object) -> None:
    with pytest.raises(ValidationError) as error:
        TicketCreate.model_validate(VALID_TICKET | {field: value})

    assert error.value.errors()[0]["loc"][0] == field


def test_ticket_update_tracks_only_sent_fields() -> None:
    update = TicketUpdate.model_validate({"priority": "high"})

    assert update.model_dump(exclude_unset=True) == {"priority": TicketPriority.HIGH}


def test_ticket_read_from_domain_model() -> None:
    ticket = Ticket(id=7, title="VPN", description="Error 809", requester_email="anna@example.com")

    read = TicketRead.model_validate(ticket)

    assert read.id == 7
    assert read.model_dump(mode="json")["status"] == TicketStatus.OPEN.value
