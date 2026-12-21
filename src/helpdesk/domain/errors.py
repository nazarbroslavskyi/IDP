from helpdesk.domain.models import TicketStatus


class TicketNotFoundError(Exception):
    def __init__(self, ticket_id: int) -> None:
        super().__init__(f"Ticket {ticket_id} not found")
        self.ticket_id = ticket_id


class InvalidStatusTransitionError(Exception):
    def __init__(self, current: TicketStatus, target: TicketStatus) -> None:
        super().__init__(f"Cannot change status from '{current}' to '{target}'")
        self.current = current
        self.target = target
