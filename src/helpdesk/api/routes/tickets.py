from typing import Annotated

from fastapi import APIRouter, Path, Query, status
from pydantic import EmailStr

from helpdesk.api.deps import TicketServiceDep
from helpdesk.domain.models import TicketPriority, TicketStatus
from helpdesk.schemas.tickets import (
    CommentCreate,
    CommentRead,
    Page,
    TicketCreate,
    TicketRead,
    TicketStatusChange,
    TicketUpdate,
)
from helpdesk.services.tickets import TicketFilters

router = APIRouter(prefix="/tickets", tags=["tickets"])

TicketId = Annotated[int, Path(ge=1)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, service: TicketServiceDep) -> TicketRead:
    return TicketRead.model_validate(service.create(data))


@router.get("")
def list_tickets(
    service: TicketServiceDep,
    status_: Annotated[TicketStatus | None, Query(alias="status")] = None,
    priority: TicketPriority | None = None,
    assignee: EmailStr | None = None,
    tag: Annotated[str | None, Query(max_length=30)] = None,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Page[TicketRead]:
    filters = TicketFilters(status=status_, priority=priority, assignee=assignee, tag=tag, search=q)
    tickets, total = service.list_tickets(filters, limit=limit, offset=offset)
    return Page[TicketRead](
        items=[TicketRead.model_validate(t) for t in tickets],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{ticket_id}")
def get_ticket(ticket_id: TicketId, service: TicketServiceDep) -> TicketRead:
    return TicketRead.model_validate(service.get(ticket_id))


@router.patch("/{ticket_id}")
def update_ticket(ticket_id: TicketId, data: TicketUpdate, service: TicketServiceDep) -> TicketRead:
    return TicketRead.model_validate(service.update(ticket_id, data))


@router.post("/{ticket_id}/status")
def change_ticket_status(
    ticket_id: TicketId, data: TicketStatusChange, service: TicketServiceDep
) -> TicketRead:
    return TicketRead.model_validate(service.change_status(ticket_id, data.status))


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: TicketId, service: TicketServiceDep) -> None:
    service.delete(ticket_id)


@router.post("/{ticket_id}/comments", status_code=status.HTTP_201_CREATED)
def add_comment(ticket_id: TicketId, data: CommentCreate, service: TicketServiceDep) -> CommentRead:
    return CommentRead.model_validate(service.add_comment(ticket_id, data))


@router.get("/{ticket_id}/comments")
def list_comments(ticket_id: TicketId, service: TicketServiceDep) -> list[CommentRead]:
    return [CommentRead.model_validate(c) for c in service.list_comments(ticket_id)]
