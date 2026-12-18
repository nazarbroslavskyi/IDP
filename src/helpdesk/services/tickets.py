from dataclasses import replace

from helpdesk.domain.errors import TicketNotFoundError
from helpdesk.domain.models import Ticket, utc_now
from helpdesk.repositories.base import TicketRepository
from helpdesk.schemas.tickets import TicketCreate, TicketUpdate


class TicketService:
    """Business operations on tickets. Knows nothing about HTTP or how data is stored."""

    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def create(self, data: TicketCreate) -> Ticket:
        return self._repository.add(
            title=data.title,
            description=data.description,
            requester_email=data.requester_email,
            priority=data.priority,
            tags=data.tags,
        )

    def get(self, ticket_id: int) -> Ticket:
        ticket = self._repository.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    def list_tickets(self) -> list[Ticket]:
        return list(self._repository.list_all())

    def update(self, ticket_id: int, data: TicketUpdate) -> Ticket:
        ticket = self.get(ticket_id)
        changes = data.model_dump(exclude_unset=True)
        updated = replace(ticket, **changes, updated_at=utc_now())
        return self._repository.save(updated)

    def delete(self, ticket_id: int) -> None:
        if not self._repository.delete(ticket_id):
            raise TicketNotFoundError(ticket_id)
