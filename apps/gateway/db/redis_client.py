"""
Redis client helpers.

This module creates and manages the shared Redis client
used throughout the Gateway.

Redis is responsible for:

- API key cache
- Route cache
- Rate limiting
"""

import redis.asyncio as aioredis

from app.settings import settings


def create_redis_client() -> aioredis.Redis:
    """
    Create a shared Redis client.

    The client internally manages its own connection pool,
    allowing thousands of requests to reuse the same
    connections efficiently.
    """

    return aioredis.from_url(

        settings.REDIS_URL,

        decode_responses=True,

        health_check_interval=30,
    )