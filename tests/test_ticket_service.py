import pytest

from helpdesk.domain.errors import TicketNotFoundError
from helpdesk.domain.models import TicketPriority, TicketStatus
from helpdesk.repositories.in_memory import InMemoryTicketRepository
from helpdesk.schemas.tickets import TicketCreate, TicketUpdate
from helpdesk.services.tickets import TicketService


@pytest.fixture
def service() -> TicketService:
    # A fresh repository per test: tests never see each other's tickets.
    return TicketService(InMemoryTicketRepository())


def new_ticket(title: str = "Cannot connect to VPN") -> TicketCreate:
    return TicketCreate(title=title, description="Error 809", requester_email="anna@example.com")


def test_create_assigns_id_and_defaults(service: TicketService) -> None:
    first = service.create(new_ticket())
    second = service.create(new_ticket("Printer is offline"))

    assert (first.id, second.id) == (1, 2)
    assert first.status is TicketStatus.OPEN


def test_get_unknown_ticket_raises(service: TicketService) -> None:
    with pytest.raises(TicketNotFoundError):
        service.get(999)


def test_list_tickets(service: TicketService) -> None:
    service.create(new_ticket("A ticket"))
    service.create(new_ticket("B ticket"))

    assert [t.title for t in service.list_tickets()] == ["A ticket", "B ticket"]


def test_update_changes_only_sent_fields(service: TicketService) -> None:
    ticket = service.create(new_ticket())

    updated = service.update(ticket.id, TicketUpdate(priority=TicketPriority.URGENT))

    assert updated.priority is TicketPriority.URGENT
    assert updated.title == ticket.title
    assert updated.updated_at >= ticket.updated_at
    assert service.get(ticket.id) == updated


def test_delete(service: TicketService) -> None:
    ticket = service.create(new_ticket())

    service.delete(ticket.id)

    with pytest.raises(TicketNotFoundError):
        service.get(ticket.id)
    with pytest.raises(TicketNotFoundError):
        service.delete(ticket.id)
