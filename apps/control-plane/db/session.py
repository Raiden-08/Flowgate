"""
Database session management.

This module is responsible for creating the SQLAlchemy engine,
managing the database connection pool, and providing a database
session to each incoming request.
"""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.settings import settings

# Create one shared SQLAlchemy engine.
# The engine knows how to connect to Postgres and internally
# manages a pool of reusable database connections.
engine = create_engine(
    settings.DATABASE_URL,

    # Future=True enables SQLAlchemy 2.0.
    future=True,

    # Show generated SQL in the console only when debugging.
    echo=settings.DEBUG,

    # Number of permanent database connections kept open.
    pool_size=10,

    # Extra temporary connections allowed during traffic spikes.
    max_overflow=20,

    # Recycle idle connections after one hour.
    pool_recycle=3600,
)

# SessionLocal is a factory.
# Every request gets its own independent database session.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides one database session
    per request.

    The session is always closed, even if an exception occurs.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()