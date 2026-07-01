"""
FlowGate Gateway.

The Data Plane is responsible for:

- Authentication
- Route Resolution
- Rate Limiting
- Reverse Proxying
- Telemetry
"""

from fastapi import FastAPI, Request

from app.lifespan import lifespan

from app.handlers import register_exception_handlers

from shared.models import GatewayContext

from auth.authentication import authenticate
from proxy.resolver import resolve_route
from proxy.redis_limiter import enforce_rate_limit
from proxy.reverse_proxy import forward_request


app = FastAPI(
    title="FlowGate Gateway",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

@app.get("/health")
async def health():
    return {
        "service": "gateway",
        "status": "healthy",
    }

@app.api_route(
    "/{path:path}",

    methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
        "HEAD",
    ],
)

async def gateway(request: Request):
    # Context object shared by every stage.

    context = GatewayContext()
    # Athentication

    await authenticate(
        request,
        context,
    )
    # Route Resolution
    await resolve_route(

        request,
        context,
    )
    # Rate Limiting

    await enforce_rate_limit(
        request,
        context,
    )

    # Reverse Proxy
    return await forward_request(
        request,
        context,
    )