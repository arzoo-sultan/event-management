"""Application entry point and API endpoints."""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from models import Event
import services
from db import Base, engine, get_db
from schemas import EventCreate, EventResponse, EventUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create any missing tables when the app starts."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Corporate Event Management API", lifespan=lifespan)


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    """Confirm that the API can reach the database."""
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_event(data: EventCreate, db: AsyncSession = Depends(get_db)):
    """Create a new event."""
    return await services.create_event(db, data)


@app.get("/events", response_model=list[EventResponse])
async def list_events(db: AsyncSession = Depends(get_db)):
    """Retrieve all events."""
    return await services.get_events(db)

async def get_event_or_404(
    event_id: int, db: AsyncSession = Depends(get_db)
) -> Event:
    """Find the event, or respond with 404."""
    event = await services.get_event(db, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


NOT_FOUND = {404: {"description": "Event not found"}}


@app.get("/events/{event_id}", response_model=EventResponse, responses=NOT_FOUND)
async def read_event(event: Event = Depends(get_event_or_404)):
    """Retrieve a specific event."""
    return event


@app.put("/events/{event_id}", response_model=EventResponse, responses=NOT_FOUND)
async def update_event(
    data: EventUpdate,
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """Update an existing event."""
    return await services.update_event(db, event, data)


@app.delete("/events/{event_id}", status_code=204, responses=NOT_FOUND)
async def delete_event(
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """Delete an event."""
    await services.delete_event(db, event)