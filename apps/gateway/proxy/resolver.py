"""
Route resolution.

Determines where a request should be forwarded.

Uses a Cache-Aside strategy with Redis.
"""

from fastapi import Request
from sqlalchemy import text

from db.keys import route_cache
from app.settings import settings
from app.exceptions import RouteNotFoundError
from shared.models import GatewayContext


async def resolve_route(
    request: Request,
    context: GatewayContext,
) -> None:
    """
    Resolve the upstream destination.

    Populates GatewayContext.
    """

    gateway = request.app.state.gateway

    proxy_path = "/" + request.path_params["path"]

    redis_key = route_cache(

        str(context.tenant_id),

        proxy_path,

    )

    #
    # Redis lookup
    #

    upstream = await gateway.redis.get(redis_key)

    if upstream:

        context.proxy_path = proxy_path
        context.upstream_url = upstream

        return

    #
    # Cache miss
    #

    with gateway.db_engine.connect() as conn:

        result = conn.execute(

            text(
                """
                SELECT target_cluster_url

                FROM route_rules

                WHERE tenant_id = :tenant

                AND proxy_path = :path

                AND is_active = TRUE

                LIMIT 1
                """
            ),

            {

                "tenant": str(context.tenant_id),

                "path": proxy_path,

            },

        ).fetchone()

    if result is None:

        raise RouteNotFoundError()

    upstream = result[0]

    await gateway.redis.setex(

        redis_key,

        settings.ROUTE_CACHE_TTL_SECONDS,

        upstream,

    )

    context.proxy_path = proxy_path

    context.upstream_url = upstream