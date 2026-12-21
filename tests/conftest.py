from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from helpdesk.api.deps import get_comment_repository, get_ticket_repository
from helpdesk.main import app
from helpdesk.repositories.in_memory import InMemoryCommentRepository, InMemoryTicketRepository


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Every test gets its own empty repositories instead of the app-wide ones.
    tickets = InMemoryTicketRepository()
    comments = InMemoryCommentRepository()
    app.dependency_overrides[get_ticket_repository] = lambda: tickets
    app.dependency_overrides[get_comment_repository] = lambda: comments
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
