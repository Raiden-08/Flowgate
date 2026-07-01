"""
These handlers convert domain exceptions raised by the
service layer into appropriate HTTP responses.
basically If an exception occurs, what HTTP response should users receive.
Keeping this logic in one place avoids repeating
try/except blocks inside every API router.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette import status

from services.exceptions import (
    TenantNotFoundError,
    RouteAlreadyExistsError,
    ApiKeyLimitExceededError,
)


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register every application-specific exception handler.
    """

    @app.exception_handler(TenantNotFoundError)
    async def tenant_not_found_handler(
        request: Request,
        exc: TenantNotFoundError,
    ):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "detail": "Tenant not found."
            },
        )

    @app.exception_handler(RouteAlreadyExistsError)
    async def duplicate_route_handler(
        request: Request,
        exc: RouteAlreadyExistsError,
    ):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail":
                "Route already exists for this tenant."
            },
        )

    @app.exception_handler(ApiKeyLimitExceededError)
    async def api_key_limit_handler(
        request: Request,
        exc: ApiKeyLimitExceededError,
    ):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail":
                "API key limit exceeded."
            },
        )