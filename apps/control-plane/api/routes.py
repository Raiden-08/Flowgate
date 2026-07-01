"""
Route management endpoints.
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
    RouteCreate,
    RouteResponse,
)

from services.route_service import create_route

from services.exceptions import (
    TenantNotFoundError,
    RouteAlreadyExistsError,
)

router = APIRouter(
    prefix="/routes",
    tags=["Routes"],
)


@router.post(
    "",
    response_model=RouteResponse,
    status_code=201,
)
def register_route(
    route: RouteCreate,
    db: Session = Depends(get_db),
):
    """
    Register a new upstream route.
    """
    return create_route(
        db,
        route,
    )