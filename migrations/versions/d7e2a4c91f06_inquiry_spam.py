"""File likely spam inquiries separately instead of in the inbox."""

import sqlalchemy as sa
from alembic import op

revision = "d7e2a4c91f06"
down_revision = "c4a8f0e2b917"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("inquiry") as batch:
        batch.add_column(sa.Column("spam_reason", sa.String(80), nullable=True))


def downgrade():
    with op.batch_alter_table("inquiry") as batch:
        batch.drop_column("spam_reason")
