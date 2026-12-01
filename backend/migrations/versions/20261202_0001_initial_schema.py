"""Initial schema for cloud_events, security_incidents, and alert_deliveries.

Revision ID: 20261202_0001
Revises:
Create Date: 2026-12-02 00:05:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20261202_0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_variant = sa.JSON().with_variant(
    postgresql.JSONB(astext_type=sa.Text()), "postgresql"
)


def upgrade() -> None:
    """Create initial CloudSentinel tables and indexes."""
    op.create_table(
        "cloud_events",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("event_id", sa.String(length=128), nullable=True),
        sa.Column("event_source", sa.String(length=255), nullable=False),
        sa.Column("event_name", sa.String(length=255), nullable=False),
        sa.Column("event_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("aws_region", sa.String(length=64), nullable=False),
        sa.Column("source_ip", sa.String(length=64), nullable=True),
        sa.Column("principal_arn", sa.String(length=512), nullable=True),
        sa.Column("principal_type", sa.String(length=64), nullable=True),
        sa.Column("username", sa.String(length=255), nullable=True),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column("raw_event", json_variant, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cloud_events")),
    )
    op.create_index(
        op.f("ix_cloud_events_aws_region"),
        "cloud_events",
        ["aws_region"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_error_code"),
        "cloud_events",
        ["error_code"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_event_id"),
        "cloud_events",
        ["event_id"],
        unique=True,
    )
    op.create_index(
        op.f("ix_cloud_events_event_name"),
        "cloud_events",
        ["event_name"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_event_time"),
        "cloud_events",
        ["event_time"],
        unique=False,
    )
    op.create_index(
        "ix_cloud_events_event_time_name",
        "cloud_events",
        ["event_time", "event_name"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_principal_arn"),
        "cloud_events",
        ["principal_arn"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_source_ip"),
        "cloud_events",
        ["source_ip"],
        unique=False,
    )
    op.create_index(
        op.f("ix_cloud_events_username"),
        "cloud_events",
        ["username"],
        unique=False,
    )

    op.create_table(
        "security_incidents",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("rule_id", sa.String(length=128), nullable=False),
        sa.Column("dedup_key", sa.String(length=255), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False),
        sa.Column("risk_score", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("source_ip", sa.String(length=64), nullable=True),
        sa.Column("principal_arn", sa.String(length=512), nullable=True),
        sa.Column("first_seen", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=False),
        sa.Column("occurrence_count", sa.Integer(), nullable=False),
        sa.Column("evidence", json_variant, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_security_incidents")),
    )
    op.create_index(
        op.f("ix_security_incidents_dedup_key"),
        "security_incidents",
        ["dedup_key"],
        unique=False,
    )
    op.create_index(
        "ix_security_incidents_dedup_status",
        "security_incidents",
        ["dedup_key", "status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_security_incidents_principal_arn"),
        "security_incidents",
        ["principal_arn"],
        unique=False,
    )
    op.create_index(
        op.f("ix_security_incidents_rule_id"),
        "security_incidents",
        ["rule_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_security_incidents_severity"),
        "security_incidents",
        ["severity"],
        unique=False,
    )
    op.create_index(
        op.f("ix_security_incidents_source_ip"),
        "security_incidents",
        ["source_ip"],
        unique=False,
    )
    op.create_index(
        op.f("ix_security_incidents_status"),
        "security_incidents",
        ["status"],
        unique=False,
    )
    op.create_index(
        "ix_security_incidents_status_severity",
        "security_incidents",
        ["status", "severity"],
        unique=False,
    )

    op.create_table(
        "alert_deliveries",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("incident_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("channel", sa.String(length=64), nullable=False),
        sa.Column("delivery_status", sa.String(length=32), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["incident_id"],
            ["security_incidents.id"],
            name=op.f("fk_alert_deliveries_incident_id_security_incidents"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_alert_deliveries")),
    )
    op.create_index(
        op.f("ix_alert_deliveries_delivery_status"),
        "alert_deliveries",
        ["delivery_status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_alert_deliveries_incident_id"),
        "alert_deliveries",
        ["incident_id"],
        unique=False,
    )


def downgrade() -> None:
    """Drop initial CloudSentinel tables and indexes."""
    op.drop_index(
        op.f("ix_alert_deliveries_incident_id"), table_name="alert_deliveries"
    )
    op.drop_index(
        op.f("ix_alert_deliveries_delivery_status"), table_name="alert_deliveries"
    )
    op.drop_table("alert_deliveries")

    op.drop_index(
        "ix_security_incidents_status_severity", table_name="security_incidents"
    )
    op.drop_index(op.f("ix_security_incidents_status"), table_name="security_incidents")
    op.drop_index(
        op.f("ix_security_incidents_source_ip"), table_name="security_incidents"
    )
    op.drop_index(
        op.f("ix_security_incidents_severity"), table_name="security_incidents"
    )
    op.drop_index(
        op.f("ix_security_incidents_rule_id"), table_name="security_incidents"
    )
    op.drop_index(
        op.f("ix_security_incidents_principal_arn"), table_name="security_incidents"
    )
    op.drop_index(
        "ix_security_incidents_dedup_status", table_name="security_incidents"
    )
    op.drop_index(
        op.f("ix_security_incidents_dedup_key"), table_name="security_incidents"
    )
    op.drop_table("security_incidents")

    op.drop_index(op.f("ix_cloud_events_username"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_source_ip"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_principal_arn"), table_name="cloud_events")
    op.drop_index("ix_cloud_events_event_time_name", table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_event_time"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_event_name"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_event_id"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_error_code"), table_name="cloud_events")
    op.drop_index(op.f("ix_cloud_events_aws_region"), table_name="cloud_events")
    op.drop_table("cloud_events")
