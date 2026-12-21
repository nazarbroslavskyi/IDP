"""One error format for the whole API.

Every error response looks like:

    {"error": {"code": "not_found", "message": "Ticket 7 not found", "details": []}}
"""

import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from helpdesk.domain.errors import ConflictError, DomainError, NotFoundError

logger = logging.getLogger(__name__)


def error_response(
    status_code: int, code: str, message: str, details: list[dict[str, str]] | None = None
) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "details": details or []}}
    return JSONResponse(status_code=status_code, content=body)


async def handle_domain_error(_request: Request, exc: Exception) -> JSONResponse:
    if isinstance(exc, NotFoundError):
        return error_response(status.HTTP_404_NOT_FOUND, "not_found", str(exc))
    if isinstance(exc, ConflictError):
        return error_response(status.HTTP_409_CONFLICT, "conflict", str(exc))
    return error_response(status.HTTP_400_BAD_REQUEST, "bad_request", str(exc))


async def handle_validation_error(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)  # noqa: S101 - registered only for it
    details = [
        {"field": ".".join(str(part) for part in err["loc"]), "message": err["msg"]}
        for err in exc.errors()
    ]
    return error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT, "validation_error", "Invalid request", details
    )


async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
    # Full traceback goes to the log; the client gets no internals.
    logger.error("Unhandled error", exc_info=exc)
    return error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR, "internal_error", "Internal server error"
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, handle_domain_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
