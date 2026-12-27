"""Pydantic schemas for request validation and responses."""
from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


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

class RegistrationCreate(BaseModel):
    """Data needed to register an employee."""

    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: str = Field(min_length=1, max_length=100)
    employee_email: EmailStr

    @field_validator("employee_email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        """Treat A@x.com and a@x.com as the same person."""
        return value.lower()


class RegistrationResponse(BaseModel):
    """Registration data sent back to the user."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    employee_name: str
    employee_email: str    