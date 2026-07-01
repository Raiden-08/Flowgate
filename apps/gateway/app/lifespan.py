"""
Gateway startup and shutdown lifecycle.

This module creates long-lived resources exactly once
when the Gateway starts.

Every request reuses these shared resources.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from aiokafka import AIOKafkaProducer
from fastapi import FastAPI

from app.settings import settings
from app.state import GatewayState
from db.postgres import create_db_engine
from db.redis_client import create_redis_client

logger = logging.getLogger("flowgate.gateway.lifespan")

gateway_state: GatewayState | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):

    http_client = httpx.AsyncClient(
        timeout=settings.REQUEST_TIMEOUT_SECONDS,
        limits=httpx.Limits(
            max_connections=settings.MAX_HTTP_CONNECTIONS,
            max_keepalive_connections=100,
        ),
    )

    redis = create_redis_client()

    db_engine = create_db_engine()

    # Load Lua rate limiter script from proxy directory.
    lua_script = (
        Path(__file__)
        .parent.parent
        .joinpath("proxy", "bucket.lua")
        .read_text()
    )

    limiter_sha = await redis.script_load(lua_script)

    # Initialize AIOKafkaProducer for telemetry collection.
    kafka_producer = AIOKafkaProducer(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS
    )
    try:
        await kafka_producer.start()
        logger.info("Kafka telemetry producer started successfully.")
    except Exception as ex:
        # Fallback if Kafka is offline, allowing Gateway to still boot.
        logger.error(f"Kafka telemetry producer failed to start: {str(ex)}")
        kafka_producer = None

    app.state.gateway = GatewayState(
        http_client=http_client,
        redis=redis,
        db_engine=db_engine,
        limiter_sha=limiter_sha,
        node_id=settings.NODE_ID,
        kafka_producer=kafka_producer,
    )

    yield

    await http_client.aclose()
    await redis.close()
    db_engine.dispose()
    if kafka_producer:
        await kafka_producer.stop()