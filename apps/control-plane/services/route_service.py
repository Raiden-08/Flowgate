"""
Business logic related to Route Rules.
"""

from sqlalchemy.orm import Session

from db.models import RouteRule
from api.schemas import RouteCreate

from .tenant_service import get_tenant
from .exceptions import (
    TenantNotFoundError,
    RouteAlreadyExistsError,
)


def create_route(
    db: Session,
    route_data: RouteCreate,
) -> RouteRule:
    """
    Register a new route for a tenant.
    """

    tenant = get_tenant(
        db,
        route_data.tenant_id,
    )

    if tenant is None:
        raise TenantNotFoundError()

    # Prevent duplicate routes for the same tenant.
    existing = (
        db.query(RouteRule)
        .filter(
            RouteRule.tenant_id == route_data.tenant_id,
            RouteRule.proxy_path == route_data.proxy_path,
        )
        .first()
    )

    if existing:
        raise RouteAlreadyExistsError()

    route = RouteRule(
        tenant_id=route_data.tenant_id,
        proxy_path=route_data.proxy_path,
        target_cluster_url=route_data.target_cluster_url,
    )

    db.add(route)
    db.commit()
    db.refresh(route)

    return route