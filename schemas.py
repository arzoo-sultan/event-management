"""Pydantic schemas for request validation and responses."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class EventBase(BaseModel):
    """Fields shared by all event schemas."""

    # Remove extra spaces first, so "   " counts as empty.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    event_date: date
    location: str = Field(min_length=1, max_length=200)
    max_capacity: int = Field(gt=0)  # gt means "greater than"


class EventCreate(EventBase):
    """Data needed to create an event."""


class EventUpdate(EventBase):
    """Data needed to replace an event (PUT)."""


class EventResponse(EventBase):
    """Data sent back to the user."""

    # Allows reading values from a database object.
    model_config = ConfigDict(from_attributes=True)

    id: int