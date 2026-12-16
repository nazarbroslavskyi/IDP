from helpdesk.domain.models import Comment, Ticket, TicketPriority, TicketStatus


def make_ticket(*, ticket_id: int = 1, status: TicketStatus = TicketStatus.OPEN) -> Ticket:
    return Ticket(
        id=ticket_id,
        title="Cannot log in",
        description="Password reset email never arrives",
        requester_email="user@example.com",
        status=status,
    )


def test_new_ticket_defaults() -> None:
    ticket = make_ticket()

    assert ticket.status is TicketStatus.OPEN
    assert ticket.priority is TicketPriority.MEDIUM
    assert ticket.assignee is None
    assert ticket.tags == []
    assert ticket.created_at.tzinfo is not None


def test_tickets_do_not_share_mutable_defaults() -> None:
    first, second = make_ticket(ticket_id=1), make_ticket(ticket_id=2)

    first.tags.append("billing")

    assert second.tags == []


def test_is_closed() -> None:
    assert make_ticket(status=TicketStatus.CLOSED).is_closed
    assert not make_ticket(status=TicketStatus.RESOLVED).is_closed


def test_status_serializes_as_plain_string() -> None:
    assert TicketStatus.IN_PROGRESS == "in_progress"
    assert TicketStatus("waiting_on_customer") is TicketStatus.WAITING_ON_CUSTOMER


def test_comment_is_public_by_default() -> None:
    comment = Comment(id=1, ticket_id=1, author="agent@example.com", body="Looking into it")

    assert comment.is_internal is False
