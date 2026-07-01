"""
Business logic related to Tenants.

This module contains all operations that create, retrieve
or validate tenant records.
"""

from sqlalchemy.orm import Session

from db.models import Tenant
from api.schemas import TenantCreate


def create_tenant(
    db: Session,
    tenant_data: TenantCreate,
) -> Tenant:
    """
    Create a new tenant.
    """

    tenant = Tenant(
        company_name=tenant_data.company_name,
    )

    db.add(tenant)
    db.commit()
    db.refresh(tenant)

    return tenant


def get_tenant(
    db: Session,
    tenant_id,
) -> Tenant | None:
    """
    Return a tenant if it exists.
    """

    return (
        db.query(Tenant)
        .filter(Tenant.id == tenant_id)
        .first()
    )