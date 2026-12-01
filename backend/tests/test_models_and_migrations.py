"""Tests for SQLAlchemy models and Alembic migrations."""

from datetime import datetime, timezone
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import AlertDelivery, CloudEvent, SecurityIncident


def test_alembic_creates_expected_tables_and_indexes(migrated_session: Session) -> None:
    """Initial migration creates cloud_events, security_incidents, and alert_deliveries."""
    inspector = inspect(migrated_session.bind)
    tables = set(inspector.get_table_names())
    assert {"cloud_events", "security_incidents", "alert_deliveries"}.issubset(tables)

    event_indexes = {idx["name"] for idx in inspector.get_indexes("cloud_events")}
    assert "ix_cloud_events_event_id" in event_indexes
    assert "ix_cloud_events_event_time" in event_indexes
    assert "ix_cloud_events_source_ip" in event_indexes

    incident_indexes = {
        idx["name"] for idx in inspector.get_indexes("security_incidents")
    }
    assert "ix_security_incidents_status" in incident_indexes
    assert "ix_security_incidents_severity" in incident_indexes


def test_alembic_offline_postgresql_sql_generation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Offline Alembic SQL generation compiles PostgreSQL JSONB and UUID DDL cleanly."""
    pg_url = "postgresql+psycopg2://cloudsentinel:change-me@localhost:5432/cloudsentinel"
    monkeypatch.setenv("DATABASE_URL", pg_url)
    get_settings.cache_clear()

    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", pg_url)

    command.upgrade(alembic_cfg, "head", sql=True)
    ddl = capsys.readouterr().out
    assert "CREATE TABLE cloud_events" in ddl
    assert "JSONB" in ddl
    assert "UUID" in ddl
    assert "CREATE TABLE security_incidents" in ddl
    assert "CREATE TABLE alert_deliveries" in ddl
    get_settings.cache_clear()


def test_alembic_downgrade_and_reupgrade(
    test_db_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Migration supports clean downgrade to base and re-upgrade to head."""
    monkeypatch.setenv("DATABASE_URL", test_db_url)
    get_settings.cache_clear()

    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)

    command.upgrade(alembic_cfg, "head")
    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")
    get_settings.cache_clear()


def test_cloud_event_unique_event_id(migrated_session: Session) -> None:
    """Duplicate CloudTrail event_id values are rejected by unique constraint."""
    now = datetime.now(timezone.utc)
    first = CloudEvent(
        event_id="evt-unique-001",
        event_source="signin.amazonaws.com",
        event_name="ConsoleLogin",
        event_time=now,
        aws_region="ap-south-1",
        source_ip="203.0.113.10",
        principal_arn="arn:aws:iam::123456789012:user/alice",
        principal_type="IAMUser",
        username="alice",
        error_code="Failed authentication",
        raw_event={"eventID": "evt-unique-001", "eventName": "ConsoleLogin"},
    )
    migrated_session.add(first)
    migrated_session.commit()

    duplicate = CloudEvent(
        event_id="evt-unique-001",
        event_source="signin.amazonaws.com",
        event_name="ConsoleLogin",
        event_time=now,
        aws_region="ap-south-1",
        raw_event={"eventID": "evt-unique-001", "eventName": "ConsoleLogin"},
    )
    migrated_session.add(duplicate)
    with pytest.raises(IntegrityError):
        migrated_session.commit()
    migrated_session.rollback()


def test_incident_and_alert_delivery_cascade(migrated_session: Session) -> None:
    """AlertDelivery records link to SecurityIncident and cascade on delete."""
    now = datetime.now(timezone.utc)
    incident = SecurityIncident(
        rule_id="cloudtrail_logging_change",
        dedup_key="cloudtrail_logging_change:ap-south-1",
        title="CloudTrail logging stopped",
        description="StopLogging event detected.",
        severity="critical",
        risk_score=95,
        status="open",
        source_ip="198.51.100.22",
        principal_arn="arn:aws:iam::123456789012:user/ops-admin",
        first_seen=now,
        last_seen=now,
        occurrence_count=1,
        evidence={"event_ids": ["evt-ct-001"]},
    )
    delivery = AlertDelivery(
        incident=incident,
        channel="telegram",
        delivery_status="pending",
        attempt_count=0,
    )
    migrated_session.add(incident)
    migrated_session.commit()

    assert delivery.id is not None
    assert delivery.incident_id == incident.id

    migrated_session.delete(incident)
    migrated_session.commit()
    assert migrated_session.query(AlertDelivery).count() == 0
