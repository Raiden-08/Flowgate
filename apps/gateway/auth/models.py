"""
Objects returned by the authentication layer.
"""

from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class AuthContext:
    """
    Represents the authenticated identity of the request.

    This object travels through the Gateway pipeline and
    carries information that later stages need.
    """

    tenant_id: UUID

    api_key_hash: str