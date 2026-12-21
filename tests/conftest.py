from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from helpdesk.api.deps import get_ticket_repository
from helpdesk.main import app
from helpdesk.repositories.in_memory import InMemoryTicketRepository


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Every test gets its own empty repository instead of the app-wide one.
    repository = InMemoryTicketRepository()
    app.dependency_overrides[get_ticket_repository] = lambda: repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
