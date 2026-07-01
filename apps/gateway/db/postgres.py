"""
PostgreSQL helpers for the Gateway.

Unlike the Control Plane, the Gateway only reads
configuration data from PostgreSQL.

The SQLAlchemy engine created here is shared across
the application and internally manages a pool of
database connections.
"""

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.settings import settings


def create_db_engine() -> Engine:
    """
    Create a shared SQLAlchemy engine.

    The engine manages reusable database connections
    that can be shared safely across many requests.
    """

    return create_engine(

        settings.DATABASE_URL,

        future=True,

        echo=settings.DEBUG,

        pool_size=10,

        max_overflow=20,

        pool_recycle=3600,
    )