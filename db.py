"""Database connection and session configuration."""
import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

load_dotenv()  # read the variables stored in .env

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")

# The engine manages connections to PostgreSQL.
# pool_pre_ping replaces connections that dropped while idle.
engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)

# A factory that creates sessions.
# expire_on_commit=False keeps data readable after saving.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Parent class for all database models."""


async def get_db():
    """Give each request its own session, then close it."""
    async with SessionLocal() as session:
        yield session