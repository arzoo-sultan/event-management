"""SQLAlchemy database models."""
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


class Event(Base):
    """A company event that employees can register for."""

    __tablename__ = "events"
    # The database itself rejects a capacity of zero or less.
    __table_args__ = (
        CheckConstraint("max_capacity > 0", name="positive_capacity"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    event_date: Mapped[date]
    location: Mapped[str] = mapped_column(String(200))
    max_capacity: Mapped[int]

class Registration(Base):
    """An employee's registration for one event."""

    __tablename__ = "registrations"
    # The same email cannot appear twice for one event.
    __table_args__ = (
        UniqueConstraint("event_id", "employee_email", name="unique_registration"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # Deleting an event also deletes its registrations.
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE")
    )
    employee_name: Mapped[str] = mapped_column(String(100))
    employee_email: Mapped[str] = mapped_column(String(254))    