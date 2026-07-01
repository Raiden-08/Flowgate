"""
Route model.

Defines where FlowGate should forward incoming requests
for a specific tenant.
"""

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    ForeignKey,
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from .base import Base


class RouteRule(Base):
    __tablename__ = "route_rules"

    # Internal identifier.
    # Auto-increment integers are fine because this ID is never exposed publicly.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    tenant_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Path clients call through FlowGate.
    proxy_path: Mapped[str] = mapped_column(
        String(255),
        unique=False,
        nullable=False,
    )

    # Actual upstream backend.
    target_cluster_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    # Allows routes to be disabled without deleting them.
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    tenant = relationship(
        "Tenant",
        back_populates="routes",
    )