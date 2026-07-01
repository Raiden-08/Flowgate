"""
Redis Token Bucket limiter.

Executes the Lua script already loaded into Redis.
"""

import time

from db.keys import rate_limit_bucket
from app.settings import settings
from app.exceptions import RateLimitExceededError
from shared.models import GatewayContext


async def enforce_rate_limit(
    request,
    context: GatewayContext,
) -> None:
    """
    Enforce the token bucket rate limiter.

    Raises
    ------
    RateLimitExceededError
    """

    gateway = request.app.state.gateway

    redis_key = rate_limit_bucket(

        str(context.tenant_id),

        context.proxy_path,

    )

    #
    # Execute previously loaded Lua script.
    #

    result = await gateway.redis.evalsha(

        gateway.limiter_sha,

        1,

        redis_key,

        settings.DEFAULT_BUCKET_CAPACITY,

        settings.DEFAULT_REFILL_RATE,

        int(time.time() * 1000),

    )

    allowed = int(result[0])

    remaining = int(result[1])

    context.rate_limit_remaining = remaining

    if allowed == 0:

        raise RateLimitExceededError()