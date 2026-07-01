"""
Business logic related to API keys.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from services.exceptions import TenantNotFoundError

from db.models import ApiKey
from api.schemas import ApiKeyCreate

from shared.security.hashing import (
    generate_api_key,
    hash_api_key,
    get_display_prefix,
)

from .tenant_service import get_tenant


def create_api_key(
    db: Session,
    request: ApiKeyCreate,
):
    """
    Generate and store a new API key.
    """

    tenant = get_tenant(
        db,
        request.tenant_id,
    )

    if tenant is None:
        if tenant is None:
            raise TenantNotFoundError()

    raw_key = generate_api_key()

    hashed_key = hash_api_key(raw_key)

    db_key = ApiKey(

        tenant_id=request.tenant_id,

        key_hash=hashed_key,

        display_prefix=get_display_prefix(
            raw_key
        ),
    )

    db.add(db_key)

    db.commit()

    return {

        "warning":
        "Store this key safely. It will not be shown again.",

        "api_key": raw_key,

        "tenant_id": request.tenant_id,
    }