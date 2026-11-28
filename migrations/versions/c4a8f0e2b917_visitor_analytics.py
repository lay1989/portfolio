"""Add cookie-free visitor analytics (page views and tracked clicks)."""

import sqlalchemy as sa
from alembic import op

revision = "c4a8f0e2b917"
down_revision = "b3c9e2f4a7d1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "analytics_event",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.Column("day", sa.String(10), nullable=False),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("path", sa.String(300), nullable=False),
        sa.Column("visitor", sa.String(16), nullable=False),
        sa.Column("source", sa.String(60), nullable=False),
        sa.Column("device", sa.String(10), nullable=False),
        sa.Column("browser", sa.String(20), nullable=False),
        sa.Column("label", sa.String(80), nullable=False, server_default=""),
        sa.Column("target", sa.String(200), nullable=False, server_default=""),
        sa.CheckConstraint("kind IN ('view','click')", name="analytics_kind"),
    )
    op.create_index("analytics_event_day", "analytics_event", ["day", "kind"])
    op.create_index("analytics_event_visitor", "analytics_event", ["day", "visitor"])
    op.create_index("ix_analytics_event_created_at", "analytics_event", ["created_at"])
    op.create_table(
        "analytics_salt",
        sa.Column("day", sa.String(10), primary_key=True),
        sa.Column("salt", sa.String(64), nullable=False),
    )


def downgrade():
    op.drop_table("analytics_salt")
    op.drop_table("analytics_event")
