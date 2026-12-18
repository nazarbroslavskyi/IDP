from collections.abc import Iterator
from typing import Protocol

from helpdesk.domain.models import Ticket, TicketPriority


class TicketRepository(Protocol):
    """Storage interface the service depends on.

    Any class with these methods fits (structural typing), so the in-memory version
    can later be swapped for a database one without touching the service.
    """

    def add(
        self,
        *,
        title: str,
        description: str,
        requester_email: str,
        priority: TicketPriority,
        tags: list[str],
    ) -> Ticket: ...

    def get(self, ticket_id: int) -> Ticket | None: ...

    def list_all(self) -> Iterator[Ticket]: ...

    def save(self, ticket: Ticket) -> Ticket: ...

    def delete(self, ticket_id: int) -> bool: ...
