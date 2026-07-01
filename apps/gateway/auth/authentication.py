"""
Authentication helpers.

Validates incoming API keys using a Cache-Aside strategy.

Redis is checked first.
On cache miss PostgreSQL is queried and Redis is populated.
"""

from uuid import UUID

from fastapi import Request
from sqlalchemy import text

from db.keys import api_key_cache
from app.settings import settings
from app.exceptions import AuthenticationError
from shared.models import GatewayContext
from shared.security.hashing import hash_api_key


async def authenticate(
    request: Request,
    context: GatewayContext,
) -> None:
    """
    Authenticate an incoming request.

    Populates the GatewayContext.
    """

    gateway = request.app.state.gateway

    api_key = request.headers.get("X-API-Key")

    if not api_key:
        raise AuthenticationError(
            "Missing X-API-Key header."
        )

    key_hash = hash_api_key(api_key)

    redis_key = api_key_cache(key_hash)

    #
    # Cache lookup
    #

    tenant_id = await gateway.redis.get(redis_key)

    if tenant_id:

        context.tenant_id = UUID(tenant_id)
        context.api_key_hash = key_hash

        return

    #
    # Cache miss -> PostgreSQL
    #

    with gateway.db_engine.connect() as conn:

        result = conn.execute(

            text(
                """
                SELECT tenant_id

                FROM api_keys

                WHERE key_hash = :hash
                AND is_revoked = FALSE

                LIMIT 1
                """
            ),

            {
                "hash": key_hash,
            },

        ).fetchone()

    if result is None:

        raise AuthenticationError(
            "Invalid API Key."
        )

    tenant_id = str(result[0])

    #
    # Cache for future requests
    #

    await gateway.redis.setex(

        redis_key,

        settings.AUTH_CACHE_TTL_SECONDS,

        tenant_id,

    )

    context.tenant_id = UUID(tenant_id)

    context.api_key_hash = key_hash