"""Application entry point and API endpoints."""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

import services
from db import Base, engine, get_db
from schemas import EventCreate, EventResponse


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