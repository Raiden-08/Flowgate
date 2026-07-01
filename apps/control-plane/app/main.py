"""
FlowGate Control Plane.

This application manages tenants, routes and API keys.

Unlike the Gateway (Data Plane), the Control Plane is used
by administrators to configure how FlowGate behaves.
"""

from fastapi import FastAPI

from app.settings import settings

from db.init_db import init_database

from api.tenants import router as tenant_router
from api.routes import router as route_router
from api.apikeys import router as apikey_router

from app.handlers import (
    register_exception_handlers,
)

# Create all database tables during local development.
#
# Later, when we introduce Alembic migrations,
# this function will be removed.
init_database()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

# Register application-wide exception handlers.
register_exception_handlers(app)

# Register feature routers.
app.include_router(tenant_router)
app.include_router(route_router)
app.include_router(apikey_router)


@app.get("/")
def health_check():
    """
    Simple endpoint used to verify that the
    Control Plane is running.
    """

    return {
        "service": settings.APP_NAME,
        "status": "healthy",
        "version": settings.APP_VERSION,
    }