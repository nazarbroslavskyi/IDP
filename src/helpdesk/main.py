import logging

from fastapi import FastAPI
from pydantic import BaseModel

from helpdesk import __version__
from helpdesk.api.errors import register_exception_handlers
from helpdesk.api.routes import tickets
from helpdesk.core.config import get_settings
from helpdesk.core.logging_setup import configure_logging
from helpdesk.repositories.in_memory import InMemoryCommentRepository, InMemoryTicketRepository

configure_logging()
settings = get_settings()

app = FastAPI(title=settings.app_name, version=__version__, debug=settings.debug)
# One repository per entity for the whole app lifetime; handlers get them via api/deps.py.
app.state.ticket_repository = InMemoryTicketRepository()
app.state.comment_repository = InMemoryCommentRepository()
app.include_router(tickets.router, prefix="/api/v1")
register_exception_handlers(app)

logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    status: str
    version: str


@app.get("/health", tags=["health"])
async def health() -> HealthResponse:
    """Liveness check: returns 200 while the service is up."""
    return HealthResponse(status="ok", version=__version__)
