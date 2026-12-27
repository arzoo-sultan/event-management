"""Business logic and database operations."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event
from schemas import EventCreate, EventUpdate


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