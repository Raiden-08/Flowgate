"""
Request context shared across the Gateway pipeline.
"""

from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class GatewayContext:
    """
    Carries information collected while a request moves
    through the Gateway.

    Each stage enriches this object instead of returning
    separate values.
    """

    # Filled by Authentication
    tenant_id: UUID | None = None
    api_key_hash: str | None = None

    # Filled by Routing
    proxy_path: str | None = None
    upstream_url: str | None = None

    # Filled by Rate Limiter
    rate_limit_remaining: int | None = None

    # Filled by Proxy
    status_code: int | None = None
    latency_ms: float | None = None