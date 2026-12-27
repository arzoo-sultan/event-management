"""Business logic and database operations."""
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event, Registration
from schemas import EventCreate, EventUpdate, RegistrationCreate


async def create_event(db: AsyncSession, data: EventCreate) -> Event:
    """Save a new event and return it."""
    event = Event(**data.model_dump())  # schema -> database object
    db.add(event)
    await db.commit()  # save permanently
    return event


async def get_events(db: AsyncSession) -> list[Event]:
    """Return all events, ordered by ID."""
    result = await db.execute(select(Event).order_by(Event.id))
    return list(result.scalars().all())

async def get_event(db: AsyncSession, event_id: int) -> Event | None:
    """Return one event by ID, or None if it does not exist."""
    return await db.get(Event, event_id)


async def update_event(db: AsyncSession, event: Event, data: EventUpdate) -> Event:
    """Replace the details of an existing event."""
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    await db.commit()
    return event


async def delete_event(db: AsyncSession, event: Event) -> None:
    """Permanently delete an event."""
    await db.delete(event)
    await db.commit()
class ConflictError(Exception):
    """Raised when a registration breaks a business rule."""


async def create_registration(
    db: AsyncSession, event: Event, data: RegistrationCreate
) -> Registration:
    """Register an employee if the rules allow it."""
    # Lock the event row so two people cannot take the last seat together.
    capacity = await db.scalar(
        select(Event.max_capacity).where(Event.id == event.id).with_for_update()
    )
    duplicate = await db.scalar(
        select(Registration.id).where(
            Registration.event_id == event.id,
            Registration.employee_email == data.employee_email,
        )
    )
    if duplicate is not None:
        raise ConflictError("Employee is already registered for this event")

    total = await db.scalar(
        select(func.count(Registration.id)).where(Registration.event_id == event.id)
    )
    if total >= capacity:
        raise ConflictError("Event is at full capacity")

    registration = Registration(event_id=event.id, **data.model_dump())
    db.add(registration)
    await db.commit()
    return registration


async def get_registrations(db: AsyncSession, event_id: int) -> list[Registration]:
    """Return all registrations for one event."""
    result = await db.scalars(
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.id)
    )
    return list(result.all())


async def get_registration(
    db: AsyncSession, registration_id: int
) -> Registration | None:
    """Return one registration, or None."""
    return await db.get(Registration, registration_id)


async def delete_registration(db: AsyncSession, registration: Registration) -> None:
    """Cancel a registration."""
    await db.delete(registration)
    await db.commit()    