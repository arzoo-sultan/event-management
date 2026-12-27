"""Application entry point and API endpoints."""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

import services
from db import Base, engine, get_db
from models import Event
from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
)

NOT_FOUND = {404: {"description": "Event not found"}}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create any missing tables when the app starts."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Corporate Event Management API", lifespan=lifespan)


async def get_event_or_404(
    event_id: int, db: AsyncSession = Depends(get_db)
) -> Event:
    """Find the event, or respond with 404."""
    event = await services.get_event(db, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@app.get("/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """Confirm that the API can reach the database."""
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
)
async def create_event(
    data: EventCreate, db: AsyncSession = Depends(get_db)
):
    """Create a new event."""
    return await services.create_event(db, data)


@app.get("/events", response_model=list[EventResponse], tags=["Events"])
async def list_events(db: AsyncSession = Depends(get_db)):
    """Retrieve all events."""
    return await services.get_events(db)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    responses=NOT_FOUND,
    tags=["Events"],
)
async def read_event(event: Event = Depends(get_event_or_404)):
    """Retrieve a specific event."""
    return event


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    responses=NOT_FOUND,
    tags=["Events"],
)
async def update_event(
    data: EventUpdate,
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """Update an existing event."""
    return await services.update_event(db, event, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    tags=["Events"],
)
async def delete_event(
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """Delete an event."""
    await services.delete_event(db, event)


@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={**NOT_FOUND, 409: {"description": "Duplicate or event full"}},
    tags=["Registrations"],
)
async def register(
    data: RegistrationCreate,
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """Register an employee for an event."""
    try:
        return await services.create_registration(db, event, data)
    except services.ConflictError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[RegistrationResponse],
    responses=NOT_FOUND,
    tags=["Registrations"],
)
async def list_registrations(
    event: Event = Depends(get_event_or_404),
    db: AsyncSession = Depends(get_db),
):
    """View all registrations for an event."""
    return await services.get_registrations(db, event.id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Registration not found"}},
    tags=["Registrations"],
)
async def cancel_registration(
    registration_id: int, db: AsyncSession = Depends(get_db)
):
    """Cancel a registration."""
    registration = await services.get_registration(db, registration_id)
    if registration is None:
        raise HTTPException(
            status_code=404, detail="Registration not found"
        )
    await services.delete_registration(db, registration)