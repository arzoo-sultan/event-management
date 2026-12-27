"""Application entry point and API endpoints."""
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_db

app = FastAPI(title="Corporate Event Management API")


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    """Confirm that the API can reach the database."""
    await db.execute(text("SELECT 1"))  # smallest possible query
    return {"status": "ok", "database": "connected"}