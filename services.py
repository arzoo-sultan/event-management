"""Business logic and database operations."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event
from schemas import EventCreate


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