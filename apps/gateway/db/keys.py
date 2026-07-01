"""
Redis key builders.

Keeping every Redis key format in one place ensures
consistent naming across the Gateway.
"""


def api_key_cache(key_hash: str) -> str:
    return f"auth:{key_hash}"


def route_cache(
    tenant_id: str,
    path: str,
) -> str:
    return f"route:{tenant_id}:{path}"


def rate_limit_bucket(
    tenant_id: str,
    path: str,
) -> str:
    return f"bucket:{tenant_id}:{path}"