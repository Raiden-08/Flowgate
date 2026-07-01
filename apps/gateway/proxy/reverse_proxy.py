"""
Reverse proxy implementation.
"""

import time

from fastapi import Request
from fastapi.responses import StreamingResponse

from proxy.producer import publish_event
from shared.models import GatewayContext
from app.settings import settings

async def forward_request(
    request: Request,
    context: GatewayContext,
):
    """
    Forward the client request to the
    resolved upstream service.
    """

    gateway = request.app.state.gateway

    headers = dict(request.headers)

    #
    # Remove headers we should never forward.
    #

    headers.pop("host", None)

    headers.pop("x-api-key", None)

    #
    # Add Gateway metadata.
    #

    headers["X-FlowGate-Tenant"] = str(
        context.tenant_id
    )

    headers["X-FlowGate-Node"] = (
        gateway.node_id
        if hasattr(gateway, "node_id")
        else "gateway"
    )

    start = time.perf_counter()

    upstream_request = gateway.http_client.build_request(

        method=request.method,

        url=f"{context.upstream_url}{context.proxy_path}",

        headers=headers,

        params=request.query_params,

        content=await request.body(),

    )

    upstream_response = await gateway.http_client.send(

        upstream_request,

        stream=True,

    )

    latency = (
        time.perf_counter()
        - start
    ) * 1000

    context.latency_ms = round(latency, 2)

    context.status_code = upstream_response.status_code

    #
    # Fire-and-forget telemetry.
    #

    await publish_event(
        request,
        context,
    )

    response_headers = dict(
        upstream_response.headers
    )

    #
    # Helpful response headers.
    #

    response_headers[
        "X-RateLimit-Remaining"
    ] = str(context.rate_limit_remaining)

    response_headers[
        "X-FlowGate-Node"
    ] = settings.NODE_ID

    return StreamingResponse(

        upstream_response.aiter_raw(),

        status_code=upstream_response.status_code,

        headers=response_headers,

    )