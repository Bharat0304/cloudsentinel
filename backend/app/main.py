"""FastAPI application entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger


def create_app() -> FastAPI:
    """Create and configure the CloudSentinel FastAPI application."""
    settings = get_settings()
    configure_logging(settings.LOG_LEVEL)
    logger = get_logger(__name__)

    app = FastAPI(
        title="CloudSentinel API",
        description="AWS Cloud Security Monitoring & Threat Detection Platform API",
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "X-API-Key", "Authorization"],
    )

    app.include_router(health_router)

    logger.info(
        "cloudsentinel_api_initialized",
        environment=settings.APP_ENV,
        version=settings.APP_VERSION,
    )
    return app


app = create_app()
