"""Normalized AWS CloudTrail event model."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Index, String, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

JSONVariant = JSON().with_variant(JSONB(), "postgresql")


class CloudEvent(Base):
    """Normalized CloudTrail management event persisted for auditing and correlation."""

    __tablename__ = "cloud_events"
    __table_args__ = (
        Index("ix_cloud_events_event_time_name", "event_time", "event_name"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    event_id: Mapped[str | None] = mapped_column(
        String(128), unique=True, nullable=True, index=True
    )
    event_source: Mapped[str] = mapped_column(String(255), nullable=False)
    event_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    event_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    aws_region: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_ip: Mapped[str | None] = mapped_column(
        String(64), nullable=True, index=True
    )
    principal_arn: Mapped[str | None] = mapped_column(
        String(512), nullable=True, index=True
    )
    principal_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    username: Mapped[str | None] = mapped_column(
        String(255), nullable=True, index=True
    )
    error_code: Mapped[str | None] = mapped_column(
        String(128), nullable=True, index=True
    )
    raw_event: Mapped[dict[str, Any]] = mapped_column(JSONVariant, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
