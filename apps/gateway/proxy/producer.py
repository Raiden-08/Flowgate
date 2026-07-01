"""
Kafka telemetry producer.
"""

import json
from datetime import datetime, timezone

from app.settings import settings
from shared.models import GatewayContext

from .events import TelemetryEvent


async def publish_event(
    request,
    context: GatewayContext,
) -> None:
    """
    Publish request telemetry.

    If Kafka is unavailable the Gateway should
    continue serving traffic.
    """

    gateway = request.app.state.gateway

    #
    # Kafka is optional until Phase 4.
    #

    if gateway.kafka_producer is None:
        return

    event = TelemetryEvent(

        tenant_id=str(context.tenant_id),

        proxy_path=context.proxy_path,

        upstream_url=context.upstream_url,

        status_code=context.status_code,

        latency_ms=context.latency_ms,

        gateway_node=settings.NODE_ID,

        timestamp=datetime.now(
            timezone.utc
        ).isoformat(),

    )

    try:

        await gateway.kafka_producer.send_and_wait(

            settings.TELEMETRY_TOPIC,

            json.dumps(
                event.to_dict()
            ).encode(),

        )

    except Exception:

        #
        # Telemetry must NEVER
        # break client traffic.
        #

        pass