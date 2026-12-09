"""Store a prior band-assisted pull-up experience report without backfill."""

from alembic import op
import sqlalchemy as sa

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "assisted_pullup_capabilities",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("answer", sa.String(40), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["profiles.user_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
        sa.CheckConstraint(
            "answer IN ('prior_controlled_rep_reported', 'no_prior_controlled_rep_reported', 'unsure')",
            name="ck_assisted_pullup_capabilities_answer",
        ),
    )


def downgrade() -> None:
    op.drop_table("assisted_pullup_capabilities")
