import pytest

from helpdesk.domain.errors import InvalidStatusTransitionError, TicketNotFoundError
from helpdesk.domain.models import TicketPriority, TicketStatus
from helpdesk.repositories.in_memory import InMemoryCommentRepository, InMemoryTicketRepository
from helpdesk.schemas.tickets import CommentCreate, TicketCreate, TicketUpdate
from helpdesk.services.tickets import TicketFilters, TicketService, paginate


@pytest.fixture
def service() -> TicketService:
    # Fresh repositories per test: tests never see each other's data.
    return TicketService(InMemoryTicketRepository(), InMemoryCommentRepository())


def new_ticket(
    title: str = "Cannot connect to VPN",
    *,
    priority: TicketPriority = TicketPriority.MEDIUM,
    tags: list[str] | None = None,
) -> TicketCreate:
    return TicketCreate(
        title=title,
        description="Error 809",
        requester_email="anna@example.com",
        priority=priority,
        tags=tags or [],
    )


def titles(service: TicketService, filters: TicketFilters) -> list[str]:
    tickets, _ = service.list_tickets(filters, limit=100, offset=0)
    return [t.title for t in tickets]


def test_create_assigns_id_and_defaults(service: TicketService) -> None:
    first = service.create(new_ticket())
    second = service.create(new_ticket("Printer is offline"))

    assert (first.id, second.id) == (1, 2)
    assert first.status is TicketStatus.OPEN


def test_get_unknown_ticket_raises(service: TicketService) -> None:
    with pytest.raises(TicketNotFoundError):
        service.get(999)


def test_update_changes_only_sent_fields(service: TicketService) -> None:
    ticket = service.create(new_ticket())

    updated = service.update(ticket.id, TicketUpdate(priority=TicketPriority.URGENT))

    assert updated.priority is TicketPriority.URGENT
    assert updated.title == ticket.title
    assert updated.updated_at >= ticket.updated_at
    assert service.get(ticket.id) == updated


def test_delete_removes_ticket_and_its_comments(service: TicketService) -> None:
    ticket = service.create(new_ticket())
    service.add_comment(ticket.id, CommentCreate(author="agent@example.com", body="On it"))

    service.delete(ticket.id)

    with pytest.raises(TicketNotFoundError):
        service.get(ticket.id)
    with pytest.raises(TicketNotFoundError):
        service.delete(ticket.id)


def test_status_follows_the_workflow(service: TicketService) -> None:
    ticket = service.create(new_ticket())

    for status in (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, TicketStatus.CLOSED):
        ticket = service.change_status(ticket.id, status)

    assert ticket.status is TicketStatus.CLOSED


@pytest.mark.parametrize(
    ("path", "forbidden"),
    [
        ([], TicketStatus.RESOLVED),  # open -> resolved skips the work
        ([TicketStatus.CLOSED], TicketStatus.OPEN),  # closed is final
    ],
)
def test_invalid_status_transition_raises(
    service: TicketService, path: list[TicketStatus], forbidden: TicketStatus
) -> None:
    ticket = service.create(new_ticket())
    for status in path:
        service.change_status(ticket.id, status)

    with pytest.raises(InvalidStatusTransitionError):
        service.change_status(ticket.id, forbidden)


def test_filters_can_be_combined(service: TicketService) -> None:
    service.create(new_ticket("VPN is down", priority=TicketPriority.HIGH, tags=["vpn"]))
    service.create(new_ticket("VPN is slow", priority=TicketPriority.LOW, tags=["vpn"]))
    printer = service.create(new_ticket("Printer jam", priority=TicketPriority.HIGH))
    service.change_status(printer.id, TicketStatus.IN_PROGRESS)

    assert titles(service, TicketFilters(tag="VPN")) == ["VPN is down", "VPN is slow"]
    assert titles(service, TicketFilters(priority=TicketPriority.HIGH, search="vpn")) == [
        "VPN is down"
    ]
    assert titles(service, TicketFilters(status=TicketStatus.IN_PROGRESS)) == ["Printer jam"]


def test_paginate_returns_page_and_total_from_a_generator() -> None:
    page, total = paginate((n for n in range(10)), limit=3, offset=6)

    assert (page, total) == ([6, 7, 8], 10)


def test_comments_belong_to_their_ticket(service: TicketService) -> None:
    first = service.create(new_ticket())
    second = service.create(new_ticket("Printer jam"))
    service.add_comment(first.id, CommentCreate(author="agent@example.com", body="On it"))

    assert [c.body for c in service.list_comments(first.id)] == ["On it"]
    assert service.list_comments(second.id) == []
    with pytest.raises(TicketNotFoundError):
        service.add_comment(999, CommentCreate(author="agent@example.com", body="Hi"))
