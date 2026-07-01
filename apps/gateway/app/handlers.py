"""
Global exception handlers for the Gateway.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette import status

from app.exceptions import (
    AuthenticationError,
    RouteNotFoundError,
    RateLimitExceededError,
)


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all Gateway exception handlers.
    """

    @app.exception_handler(AuthenticationError)
    async def authentication_handler(
        request: Request,
        exc: AuthenticationError,
    ):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "detail": str(exc)
            },
        )

    @app.exception_handler(RouteNotFoundError)
    async def route_handler(
        request: Request,
        exc: RouteNotFoundError,
    ):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "detail": "No matching route found."
            },
        )

    @app.exception_handler(RateLimitExceededError)
    async def limiter_handler(
        request: Request,
        exc: RateLimitExceededError,
    ):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={
                "Retry-After": "1",
            },
            content={
                "detail": "Rate limit exceeded."
            },
        )