from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from helpdesk.api.deps import TicketServiceDep
from helpdesk.domain.errors import TicketNotFoundError
from helpdesk.schemas.tickets import TicketCreate, TicketRead, TicketUpdate

router = APIRouter(prefix="/tickets", tags=["tickets"])

TicketId = Annotated[int, Path(ge=1)]


def not_found(error: TicketNotFoundError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


@router.post("", status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, service: TicketServiceDep) -> TicketRead:
    return TicketRead.model_validate(service.create(data))


@router.get("")
def list_tickets(service: TicketServiceDep) -> list[TicketRead]:
    return [TicketRead.model_validate(ticket) for ticket in service.list_tickets()]


@router.get("/{ticket_id}")
def get_ticket(ticket_id: TicketId, service: TicketServiceDep) -> TicketRead:
    try:
        return TicketRead.model_validate(service.get(ticket_id))
    except TicketNotFoundError as error:
        raise not_found(error) from error


@router.patch("/{ticket_id}")
def update_ticket(ticket_id: TicketId, data: TicketUpdate, service: TicketServiceDep) -> TicketRead:
    try:
        return TicketRead.model_validate(service.update(ticket_id, data))
    except TicketNotFoundError as error:
        raise not_found(error) from error


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: TicketId, service: TicketServiceDep) -> None:
    try:
        service.delete(ticket_id)
    except TicketNotFoundError as error:
        raise not_found(error) from error
