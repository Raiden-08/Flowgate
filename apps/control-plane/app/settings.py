"""
Application configuration.

This module reads configuration values from environment variables so that
the application can run in different environments (local, Docker, cloud)
without changing any source code.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration object for the Control Plane.

    Every setting here can be overridden using an environment variable.
    """

    # PostgreSQL connection string.
    # Used by SQLAlchemy to connect to our configuration database.
    DATABASE_URL: str

    # Enables additional debugging features during development. set to false during prod
    DEBUG: bool = False

    # Metadata shown in Swagger/OpenAPI.
    APP_NAME: str = "FlowGate Control Plane"
    APP_VERSION: str = "1.0.0"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )


# Create one shared settings object.
# Every file imports this instead of reading os.getenv() repeatedly.
settings = Settings()