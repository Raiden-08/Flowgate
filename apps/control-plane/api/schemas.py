"""
Pydantic schemas used by the Control Plane API.

Schemas validate incoming request data and define
the structure of API responses.

 these classes are not
database tables. They just describe how data
moves in and out of the application.
"""

import uuid
import datetime

from pydantic import BaseModel, ConfigDict, Field


# Tenant Schemas
class TenantCreate(BaseModel):
    """
    Request body for creating a new tenant.
    """

    company_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Customer company name."
    )


class TenantResponse(BaseModel):
    """
    Response returned after creating or retrieving a tenant.
    """

    id: uuid.UUID
    company_name: str
    created_at: datetime.datetime

    # Allows Pydantic to serialize SQLAlchemy objects directly.
    model_config = ConfigDict(from_attributes=True)


# Route Schemas
class RouteCreate(BaseModel):
    """
    Request body for registering a new route.
    """

    tenant_id: uuid.UUID

    proxy_path: str = Field(
        ...,
        min_length=1,
        max_length=255,
        examples=["/payments"]
    )

    target_cluster_url: str = Field(
        ...,
        examples=["http://payment-service:9000"]
    )


class RouteResponse(BaseModel):

    id: int
    tenant_id: uuid.UUID
    proxy_path: str
    target_cluster_url: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)



# API Key Schemas
class ApiKeyCreate(BaseModel):
    """
    Request body for creating a new API key.
    """

    tenant_id: uuid.UUID


class ApiKeyResponse(BaseModel):
    """
    API key returned exactly once after creation.
    """

    warning: str
    api_key: str
    tenant_id: uuid.UUID