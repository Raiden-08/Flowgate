"""
The original API key is shown exactly once.
Only SHA-256 hash is stored in PostgreSQL.
"""

import hashlib
import secrets


def generate_api_key() -> str:
    """
    Generate a  API key.

    Example:
        fg_live_7d4e18a3f4c2...

    """

    return f"fg_live_{secrets.token_hex(16)}"


def hash_api_key(api_key: str) -> str:
    """
    Compute the SHA-256 hash of an API key.

    Only this hash is stored.
    """

    return hashlib.sha256(
        api_key.encode("utf-8") # sha doesnt understand python strings, convert it to bytes
    ).hexdigest()


def get_display_prefix(api_key: str) -> str:
    """
    Return a short prefix for dashboard display.

    This allows users to identify which key they are looking at
    without revealing it
    """

    return api_key[:12]


def verify_api_key(api_key: str, stored_hash: str) -> bool:
    """
    Verify whether a supplied API key matches the stored hash.

    Used by the Gateway during authentication.
    """

    return hash_api_key(api_key) == stored_hash