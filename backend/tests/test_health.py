"""Tests for the /health endpoint and logging redaction."""

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.logging import _redact_sensitive_fields
from app.database.session import get_db
from app.main import create_app


def test_health_endpoint_ok(client: TestClient) -> None:
    """GET /health returns 200 and ok database status when connected."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "cloudsentinel-api",
        "environment": "test",
        "version": "0.1.0",
        "database": "ok",
    }


def test_health_endpoint_degraded_when_db_fails() -> None:
    """GET /health returns 503 degraded without exposing database credentials."""

    class FailingSession(Session):
        def execute(self, *args, **kwargs):  # type: ignore[override]
            raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    app = create_app()

    def _failing_db():
        yield FailingSession()

    app.dependency_overrides[get_db] = _failing_db

    with TestClient(app) as test_client:
        response = test_client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"] == "error"
    assert "password" not in str(body).lower()
    assert "connection refused" not in str(body).lower()


def test_log_redaction_masks_sensitive_keys() -> None:
    """Sensitive fields are masked before serialization."""
    record = {
        "event": "startup",
        "database_url": "postgresql+psycopg2://cloudsentinel:secret@localhost:5432/cloudsentinel",
        "telegram_bot_token": "123456:ABC-DEF",
        "aws_secret_access_key": "super-secret",
        "app_env": "development",
    }
    redacted = _redact_sensitive_fields(None, "info", record)
    assert redacted["database_url"] == "[REDACTED]"
    assert redacted["telegram_bot_token"] == "[REDACTED]"
    assert redacted["aws_secret_access_key"] == "[REDACTED]"
    assert redacted["app_env"] == "development"
