"""
API Key management endpoints.
"""

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from db.session import get_db

from api.schemas import (
    ApiKeyCreate,
    ApiKeyResponse,
)

from services.apikey_service import create_api_key

from services.exceptions import (
    TenantNotFoundError,
)

router = APIRouter(
    prefix="/apikeys",
    tags=["API Keys"],
)


@router.post(
    "",
    response_model=ApiKeyResponse,
    status_code=201,
)
def issue_api_key(
    request: ApiKeyCreate,
    db: Session = Depends(get_db),
):
    """
    Generate a new API key.
    """

    return create_api_key(
        db,
        request,
    )