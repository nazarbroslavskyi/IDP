"""API contract for tickets and comments.

Pydantic models validate incoming JSON (``*Create`` / ``*Update``) and shape outgoing
JSON (``*Read``). They are separate from the domain dataclasses so the API can change
without reshaping the domain, and vice versa.
"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from helpdesk.domain.models import TicketPriority, TicketStatus

MAX_TAGS = 10

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]
Tag = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        min_length=1,
        max_length=30,
        pattern=r"^[A-Za-z0-9-]+$",
    ),
]


def unique_tags(tags: list[str]) -> list[str]:
    """Drop duplicates, keep first occurrence: ["vpn", "bug", "vpn"] -> ["vpn", "bug"]."""
    return list(dict.fromkeys(tags))


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Title = Field(examples=["Cannot connect to VPN"])
    description: Text = Field(examples=["VPN client fails with error 809 since this morning."])
    requester_email: EmailStr = Field(examples=["anna@example.com"])
    priority: TicketPriority = TicketPriority.MEDIUM
    tags: list[Tag] = Field(default_factory=list[str], max_length=MAX_TAGS, examples=[["vpn"]])

    @field_validator("tags")
    @classmethod
    def _unique_tags(cls, tags: list[str]) -> list[str]:
        return unique_tags(tags)


class TicketUpdate(BaseModel):
    """Partial update (PATCH): only the fields the client sends are changed.

    Status is not editable here; it changes through a dedicated transition endpoint.
    """

    model_config = ConfigDict(extra="forbid")

    title: Title | None = None
    description: Text | None = None
    priority: TicketPriority | None = None
    assignee: EmailStr | None = None
    tags: list[Tag] | None = Field(default=None, max_length=MAX_TAGS)

    @field_validator("tags")
    @classmethod
    def _unique_tags(cls, tags: list[str] | None) -> list[str] | None:
        return None if tags is None else unique_tags(tags)


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    requester_email: str
    status: TicketStatus
    priority: TicketPriority
    assignee: str | None
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    author: EmailStr = Field(examples=["agent@example.com"])
    body: Text = Field(examples=["Could you send a screenshot of the error?"])
    is_internal: bool = False


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    author: str
    body: str
    is_internal: bool
    created_at: datetime


class TicketStatusChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: TicketStatus


class Page[T](BaseModel):
    """One page of a list plus the total number of matching items."""

    items: list[T]
    total: int
    limit: int
    offset: int
