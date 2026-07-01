"""

All configurable values used by the Data Plane live here.

Reading configuration from environment variables allows the
same application code to run locally, inside Docker, or in
production without modification.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Shared Gateway configuration.
    """

    # Application Metadata

    APP_NAME: str = "FlowGate Gateway"

    APP_VERSION: str = "1.0.0"

    DEBUG: bool = False

    # Gateway Identity

    # Every gateway node receives its own identifier.
    # This is useful for debugging and telemetry.
    NODE_ID: str = "gateway-node"


    # PostgreSQL

    DATABASE_URL: str

    # Redis

    REDIS_URL: str

    # Cache authentication lookups for 5 minutes.
    AUTH_CACHE_TTL_SECONDS: int = 300

    # Cache route lookups for 5 minutes.
    ROUTE_CACHE_TTL_SECONDS: int = 300

    # Kafka (Phase 4)

    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"

    TELEMETRY_TOPIC: str = "flowgate-telemetry"

    # HTTP Forwarding


    REQUEST_TIMEOUT_SECONDS: float = 10.0

    MAX_HTTP_CONNECTIONS: int = 1000

    # Default Rate Limiting


    DEFAULT_BUCKET_CAPACITY: int = 100

    DEFAULT_REFILL_RATE: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )


settings = Settings()