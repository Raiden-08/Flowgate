"""
Shared SQLAlchemy base class.

Every database model inherits from this Base object.
SQLAlchemy uses it to discover all tables that belong
to our application.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy models.

    Keeping Base in its own file avoids circular imports
    and gives every model a single common parent.
    """

    pass