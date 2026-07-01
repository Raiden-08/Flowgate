"""
Telemetry event models.
"""

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class TelemetryEvent:
    """
    Event emitted after every request.
    """

    tenant_id: str

    proxy_path: str

    upstream_url: str

    status_code: int

    latency_ms: float

    gateway_node: str

    timestamp: str

    def to_dict(self):
        return asdict(self)