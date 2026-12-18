"""Dependency injection wiring for route handlers.

FastAPI resolves the chain on every request:

    Request -> TicketRepository (one per app) -> TicketService (new per request)

Routes only declare ``service: TicketServiceDep``; this module decides how it is built.
"""

from typing import Annotated, cast

from fastapi import Depends, Request

from helpdesk.repositories.base import TicketRepository
from helpdesk.services.tickets import TicketService


def get_ticket_repository(request: Request) -> TicketRepository:
    return cast(TicketRepository, request.app.state.ticket_repository)


TicketRepositoryDep = Annotated[TicketRepository, Depends(get_ticket_repository)]


def get_ticket_service(repository: TicketRepositoryDep) -> TicketService:
    return TicketService(repository)


TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
