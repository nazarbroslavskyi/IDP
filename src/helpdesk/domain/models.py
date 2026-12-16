"""Domain model of the helpdesk.

Plain dataclasses and enums with no FastAPI or Pydantic imports: this layer describes
what a ticket *is*, not how it travels over HTTP.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


def utc_now() -> datetime:
    return datetime.now(UTC)


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING_ON_CUSTOMER = "waiting_on_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


@dataclass(slots=True, kw_only=True)
class Ticket:
    id: int
    title: str
    description: str
    requester_email: str
    status: TicketStatus = TicketStatus.OPEN
    priority: TicketPriority = TicketPriority.MEDIUM
    assignee: str | None = None
    tags: list[str] = field(default_factory=list[str])
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    @property
    def is_closed(self) -> bool:
        return self.status is TicketStatus.CLOSED


@dataclass(slots=True, kw_only=True)
class Comment:
    id: int
    ticket_id: int
    author: str
    body: str
    is_internal: bool = False
    created_at: datetime = field(default_factory=utc_now)
