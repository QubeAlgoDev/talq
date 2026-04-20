"""Initial schema — all core tables.

Revision ID: 001
Revises:
Create Date: 2026-04-20
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- orgs ---
    op.create_table(
        "orgs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("sso_config", sa.Text, nullable=True),
        sa.Column("byo_keys_config", sa.Text, nullable=True),
        sa.Column("seat_limit", sa.Integer, nullable=False, server_default="10"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # --- users ---
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False, unique=True),
        sa.Column("auth_provider_id", sa.String(255), nullable=False, unique=True),
        sa.Column("plan", sa.Enum("free", "pro", "enterprise", name="plantype"), nullable=False, server_default="free"),
        sa.Column("trial_started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("org_id", UUID(as_uuid=True), sa.ForeignKey("orgs.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"])

    # --- memberships ---
    op.create_table(
        "memberships",
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("org_id", UUID(as_uuid=True), sa.ForeignKey("orgs.id"), primary_key=True),
        sa.Column("role", sa.Enum("owner", "admin", "member", name="orgrole"), nullable=False, server_default="member"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    # --- panels ---
    op.create_table(
        "panels",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("org_id", UUID(as_uuid=True), sa.ForeignKey("orgs.id"), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("event", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_panels_user_id", "panels", ["user_id"])

    # --- questions ---
    op.create_table(
        "questions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("panel_id", UUID(as_uuid=True), sa.ForeignKey("panels.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer, nullable=False, server_default="0"),
        sa.Column("text", sa.Text, nullable=False),
        sa.Column("reference", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_questions_panel_id", "questions", ["panel_id"])

    # --- takes ---
    op.create_table(
        "takes",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("question_id", UUID(as_uuid=True), sa.ForeignKey("questions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.Enum("uploading", "transcribing", "scoring", "completed", "failed", name="takestatus"), nullable=False, server_default="uploading"),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("duration_sec", sa.Integer, nullable=True),
        sa.Column("audio_s3_key", sa.String(512), nullable=True),
        sa.Column("transcript_text", sa.Text, nullable=True),
        sa.Column("scores", JSONB, nullable=True),
        sa.Column("feedback", sa.Text, nullable=True),
        sa.Column("coaching_cues", JSONB, nullable=True),
        sa.Column("model_used", sa.String(100), nullable=True),
        sa.Column("cost_usd", sa.Float, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_takes_question_id", "takes", ["question_id"])
    op.create_index("ix_takes_user_id", "takes", ["user_id"])

    # --- usage_ledger ---
    op.create_table(
        "usage_ledger",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("take_id", UUID(as_uuid=True), sa.ForeignKey("takes.id"), nullable=True),
        sa.Column("event_type", sa.Enum("scoring", "transcription", "extraction", name="eventtype"), nullable=False),
        sa.Column("allocation_type", sa.Enum("trial", "monthly", "booster", "byo", name="allocationtype"), nullable=False),
        sa.Column("tokens_in", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tokens_out", sa.Integer, nullable=False, server_default="0"),
        sa.Column("cost_usd", sa.Float, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_usage_ledger_user_id", "usage_ledger", ["user_id"])

    # --- subscriptions ---
    op.create_table(
        "subscriptions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("provider", sa.Enum("stripe", "revenuecat", "enterprise", name="paymentprovider"), nullable=False),
        sa.Column("plan", sa.String(50), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.Enum("active", "canceled", "past_due", "trialing", "expired", name="subscriptionstatus"), nullable=False, server_default="active"),
        sa.Column("external_id", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_subscriptions_user_id", "subscriptions", ["user_id"])

    # --- boosters ---
    op.create_table(
        "boosters",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("amount_takes", sa.Integer, nullable=False, server_default="500"),
        sa.Column("purchased_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("valid_until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("takes_remaining", sa.Integer, nullable=False, server_default="500"),
    )
    op.create_index("ix_boosters_user_id", "boosters", ["user_id"])


def downgrade() -> None:
    op.drop_table("boosters")
    op.drop_table("subscriptions")
    op.drop_table("usage_ledger")
    op.drop_table("takes")
    op.drop_table("questions")
    op.drop_table("panels")
    op.drop_table("memberships")
    op.drop_table("users")
    op.drop_table("orgs")

    # Drop enums
    for name in ["plantype", "orgrole", "takestatus", "eventtype", "allocationtype", "paymentprovider", "subscriptionstatus"]:
        op.execute(f"DROP TYPE IF EXISTS {name}")
