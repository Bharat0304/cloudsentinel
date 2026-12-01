"""Health check endpoint."""

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import check_database_health, get_db
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service and database health check",
)
def health_check(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> HealthResponse | JSONResponse:
    """Return service status and PostgreSQL connectivity."""
    db_ok = check_database_health(db)
    payload = HealthResponse(
        status="ok" if db_ok else "degraded",
        service="cloudsentinel-api",
        environment=settings.APP_ENV,
        version=settings.APP_VERSION,
        database="ok" if db_ok else "error",
    )
    if not db_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(),
        )
    return payload
