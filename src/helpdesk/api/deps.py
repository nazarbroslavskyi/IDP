"""Dependency injection wiring for route handlers.

FastAPI resolves the chain on every request:

    Request -> repositories (one per app) -> TicketService (new per request)

Routes only declare ``service: TicketServiceDep``; this module decides how it is built.
"""

from typing import Annotated, cast

from fastapi import Depends, Request

from helpdesk.repositories.base import CommentRepository, TicketRepository
from helpdesk.services.tickets import TicketService


def get_ticket_repository(request: Request) -> TicketRepository:
    return cast(TicketRepository, request.app.state.ticket_repository)


def get_comment_repository(request: Request) -> CommentRepository:
    return cast(CommentRepository, request.app.state.comment_repository)


TicketRepositoryDep = Annotated[TicketRepository, Depends(get_ticket_repository)]
CommentRepositoryDep = Annotated[CommentRepository, Depends(get_comment_repository)]


def get_ticket_service(
    tickets: TicketRepositoryDep, comments: CommentRepositoryDep
) -> TicketService:
    return TicketService(tickets, comments)


TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
