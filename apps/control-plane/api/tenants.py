"""
These endpoints handle HTTP requests related to tenant
management and delegate business logic to the service layer.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from api.schemas import (
    TenantCreate,
    TenantResponse,
)
from services.tenant_service import create_tenant

router = APIRouter(
    prefix="/tenants",
    tags=["Tenants"],
)


@router.post(
    "",
    response_model=TenantResponse,
    status_code=201,
)
def create_new_tenant(
    tenant: TenantCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new FlowGate tenant.
    """

    return create_tenant(db, tenant)