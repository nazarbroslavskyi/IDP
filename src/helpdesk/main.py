import logging

from fastapi import FastAPI
from pydantic import BaseModel

from helpdesk import __version__
from helpdesk.core.config import get_settings
from helpdesk.core.logging_setup import configure_logging

configure_logging()
settings = get_settings()

app = FastAPI(title=settings.app_name, version=__version__, debug=settings.debug)

logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    status: str
    version: str


@app.get("/health", tags=["health"])
async def health() -> HealthResponse:
    """Liveness check: returns 200 while the service is up."""
    return HealthResponse(status="ok", version=__version__)
