"""Domain errors.

The base classes say *what kind* of problem it is (not found, conflict); the API layer
maps each kind to an HTTP status in one place, so services never think about HTTP.
"""

from helpdesk.domain.models import TicketStatus


class DomainError(Exception):
    """An expected business error that the client should see."""


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class TicketNotFoundError(NotFoundError):
    def __init__(self, ticket_id: int) -> None:
        super().__init__(f"Ticket {ticket_id} not found")
        self.ticket_id = ticket_id


class InvalidStatusTransitionError(ConflictError):
    def __init__(self, current: TicketStatus, target: TicketStatus) -> None:
        super().__init__(f"Cannot change status from '{current}' to '{target}'")
        self.current = current
        self.target = target
