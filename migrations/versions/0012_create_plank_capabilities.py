"""Store an explicit plank-capability self-report without backfilling profiles."""

from alembic import op
import sqlalchemy as sa

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "plank_capabilities",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("answer", sa.String(24), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["profiles.user_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
        sa.CheckConstraint(
            "answer IN ('can_hold_with_control', 'cannot_hold', 'pain_or_discomfort', 'unsure')",
            name="ck_plank_capabilities_answer",
        ),
    )


def downgrade() -> None:
    op.drop_table("plank_capabilities")
