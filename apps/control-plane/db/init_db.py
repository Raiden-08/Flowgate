"""
This module is only used during local development to create
database tables automatically.

In production, Alembic migrations will replace this approach.
"""

from db.models import Base
from db.session import engine


def init_database() -> None:
    """
    Create all database tables defined by the SQLAlchemy models.
    """

    Base.metadata.create_all(bind=engine)