"""Store explicit workout-day difficulty and fatigue reports."""

from alembic import op
import sqlalchemy as sa

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "workout_experiences",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("local_date", sa.Date(), nullable=False),
        sa.Column("difficulty", sa.String(16), nullable=True),
        sa.Column("fatigue", sa.String(16), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["profiles.user_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "local_date"),
        sa.CheckConstraint("difficulty IS NULL OR difficulty IN ('easy', 'moderate', 'hard', 'unsure')",
                           name="ck_workout_experiences_difficulty"),
        sa.CheckConstraint("fatigue IS NULL OR fatigue IN ('low', 'moderate', 'high', 'unsure')",
                           name="ck_workout_experiences_fatigue"),
        sa.CheckConstraint("difficulty IS NOT NULL OR fatigue IS NOT NULL", name="ck_workout_experiences_report"),
    )


def downgrade() -> None:
    op.drop_table("workout_experiences")
