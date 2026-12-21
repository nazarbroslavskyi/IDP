import itertools
from collections.abc import Iterator

from helpdesk.domain.models import Comment, Ticket, TicketPriority


class InMemoryTicketRepository:
    """Keeps tickets in a dict keyed by id. Data lives only while the process runs."""

    def __init__(self) -> None:
        self._tickets: dict[int, Ticket] = {}
        self._ids = itertools.count(start=1)

    def add(
        self,
        *,
        title: str,
        description: str,
        requester_email: str,
        priority: TicketPriority,
        tags: list[str],
    ) -> Ticket:
        ticket = Ticket(
            id=next(self._ids),
            title=title,
            description=description,
            requester_email=requester_email,
            priority=priority,
            tags=tags,
        )
        self._tickets[ticket.id] = ticket
        return ticket

    def get(self, ticket_id: int) -> Ticket | None:
        return self._tickets.get(ticket_id)

    def list_all(self) -> Iterator[Ticket]:
        yield from self._tickets.values()

    def save(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket

    def delete(self, ticket_id: int) -> bool:
        return self._tickets.pop(ticket_id, None) is not None


class InMemoryCommentRepository:
    def __init__(self) -> None:
        self._comments: dict[int, Comment] = {}
        self._ids = itertools.count(start=1)

    def add(self, *, ticket_id: int, author: str, body: str, is_internal: bool) -> Comment:
        comment = Comment(
            id=next(self._ids),
            ticket_id=ticket_id,
            author=author,
            body=body,
            is_internal=is_internal,
        )
        self._comments[comment.id] = comment
        return comment

    def list_for_ticket(self, ticket_id: int) -> Iterator[Comment]:
        return (c for c in self._comments.values() if c.ticket_id == ticket_id)

    def delete_for_ticket(self, ticket_id: int) -> None:
        # Build the id list first: a dict must not change size while it is being iterated.
        for comment_id in [c.id for c in self._comments.values() if c.ticket_id == ticket_id]:
            del self._comments[comment_id]
