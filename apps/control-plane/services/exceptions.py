"""
Domain exceptions used by the Control Plane.

These exceptions describe business rule violations rather than
HTTP responses. The API layer is responsible for translating
them into appropriate HTTP status codes.
"""


class TenantNotFoundError(Exception):
    """Raised when a referenced tenant does not exist."""
    pass


class RouteAlreadyExistsError(Exception):
    """Raised when a tenant tries to create a duplicate route."""
    pass


class ApiKeyLimitExceededError(Exception):
    """Raised when a tenant has exceeded the allowed API key limit."""
    pass