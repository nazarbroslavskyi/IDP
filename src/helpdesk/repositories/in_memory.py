import itertools
from collections.abc import Iterator

from helpdesk.domain.models import Ticket, TicketPriority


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
