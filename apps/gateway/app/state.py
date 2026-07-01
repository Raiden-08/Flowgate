"""
Shared runtime state for the Gateway.

The Gateway creates resources like database connections,
Redis clients, HTTP connection pools, kafka producers only once
during startup.

we keep them inside a strongly typed dataclass.
"""

from dataclasses import dataclass

import httpx
import redis.asyncio as aioredis

from sqlalchemy.engine import Engine

from aiokafka import AIOKafkaProducer


@dataclass
class GatewayState:
    """
    Holds long-lived objects shared across the entire Gateway.

    Every incoming request reuses these objects instead of creating
    new ones, which greatly improves performance.
    """

    # Shared HTTP client used to forward requests
    # to upstream backend services.
    http_client: httpx.AsyncClient

    # Shared Redis connection used for
    # authentication, caching and rate limiting.
    redis: aioredis.Redis

    # Shared SQLAlchemy engine used when the
    # Gateway needs configuration from PostgreSQL.
    db_engine: Engine

    # SHA identifier returned by Redis after
    # loading our Lua rate limiter.
    limiter_sha: str
    node_id: str

    # Kafka producer used for telemetry.
    # Optional because Kafka is introduced in Phase 4.
    kafka_producer: AIOKafkaProducer | None = None