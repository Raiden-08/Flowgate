"""
Tenant model.

A Tenant represents one customer using FlowGate.

Every API key, route and future billing record belongs
to exactly one tenant.
"""

import uuid
import datetime

from sqlalchemy import String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class Tenant(Base):
    __tablename__ = "tenants"

    # Public identifier used throughout the system.
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    company_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime,
        default=datetime.datetime.utcnow,
        nullable=False,
    )

    # One tenant owns many routes.
    routes = relationship(
        "RouteRule",
        back_populates="tenant",
        cascade="all, delete-orphan",
    )

    # One tenant owns many API keys.
    api_keys = relationship(
        "ApiKey",
        back_populates="tenant",
        cascade="all, delete-orphan",
    )