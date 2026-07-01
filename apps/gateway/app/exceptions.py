"""
Gateway specific exceptions.
"""


class AuthenticationError(Exception):
    """Raised when API Key authentication fails."""

    pass


class RouteNotFoundError(Exception):
    """Raised when no matching upstream route exists."""

    pass


class RateLimitExceededError(Exception):
    """Raised when the request exceeds the configured rate limit."""

    pass