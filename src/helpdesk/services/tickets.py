from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace

from helpdesk.core.decorators import log_duration
from helpdesk.domain.errors import InvalidStatusTransitionError, TicketNotFoundError
from helpdesk.domain.models import Comment, Ticket, TicketPriority, TicketStatus, utc_now
from helpdesk.repositories.base import CommentRepository, TicketRepository
from helpdesk.schemas.tickets import CommentCreate, TicketCreate, TicketUpdate


@dataclass(frozen=True, slots=True, kw_only=True)
class TicketFilters:
    """Optional list filters; ``None`` means "don't filter by this"."""

    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee: str | None = None
    tag: str | None = None
    search: str | None = None


def paginate[T](items: Iterable[T], *, limit: int, offset: int) -> tuple[list[T], int]:
    """Return one page of ``items`` and the total count, in a single pass.

    Works on a lazy generator: only the items of the requested page are kept in memory.
    """
    page: list[T] = []
    total = 0
    for index, item in enumerate(items):
        total += 1
        if offset <= index < offset + limit:
            page.append(item)
    return page, total


class TicketService:
    """Business operations on tickets. Knows nothing about HTTP or how data is stored."""

    def __init__(self, tickets: TicketRepository, comments: CommentRepository) -> None:
        self._tickets = tickets
        self._comments = comments

    @log_duration
    def create(self, data: TicketCreate) -> Ticket:
        return self._tickets.add(
            title=data.title,
            description=data.description,
            requester_email=data.requester_email,
            priority=data.priority,
            tags=data.tags,
        )

    def get(self, ticket_id: int) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    @log_duration
    def list_tickets(
        self, filters: TicketFilters, *, limit: int, offset: int
    ) -> tuple[list[Ticket], int]:
        return paginate(self._filter(filters), limit=limit, offset=offset)

    @log_duration
    def update(self, ticket_id: int, data: TicketUpdate) -> Ticket:
        ticket = self.get(ticket_id)
        changes = data.model_dump(exclude_unset=True)
        return self._tickets.save(replace(ticket, **changes, updated_at=utc_now()))

    @log_duration
    def change_status(self, ticket_id: int, new_status: TicketStatus) -> Ticket:
        ticket = self.get(ticket_id)
        if not ticket.can_transition_to(new_status):
            raise InvalidStatusTransitionError(ticket.status, new_status)
        return self._tickets.save(replace(ticket, status=new_status, updated_at=utc_now()))

    @log_duration
    def delete(self, ticket_id: int) -> None:
        if not self._tickets.delete(ticket_id):
            raise TicketNotFoundError(ticket_id)
        self._comments.delete_for_ticket(ticket_id)

    @log_duration
    def add_comment(self, ticket_id: int, data: CommentCreate) -> Comment:
        self.get(ticket_id)  # 404 if the ticket does not exist
        return self._comments.add(
            ticket_id=ticket_id, author=data.author, body=data.body, is_internal=data.is_internal
        )

    def list_comments(self, ticket_id: int) -> list[Comment]:
        self.get(ticket_id)
        return list(self._comments.list_for_ticket(ticket_id))

    def _filter(self, filters: TicketFilters) -> Iterator[Ticket]:
        """Chain generator expressions; nothing runs until the result is iterated."""
        tickets = self._tickets.list_all()
        if filters.status is not None:
            tickets = (t for t in tickets if t.status is filters.status)
        if filters.priority is not None:
            tickets = (t for t in tickets if t.priority is filters.priority)
        if filters.assignee is not None:
            tickets = (t for t in tickets if t.assignee == filters.assignee)
        if filters.tag is not None:
            tag = filters.tag.lower()
            tickets = (t for t in tickets if tag in t.tags)
        if filters.search:
            search = filters.search
            tickets = (t for t in tickets if t.matches(search))
        return tickets
