"""Store owner-reported workout sets with per-day correction semantics."""

from alembic import op
import sqlalchemy as sa

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "workout_log_sets",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("local_date", sa.Date(), nullable=False),
        sa.Column("exercise_id", sa.String(80), nullable=False),
        sa.Column("set_number", sa.SmallInteger(), nullable=False),
        sa.Column("repetitions", sa.SmallInteger(), nullable=True),
        sa.Column("hold_seconds", sa.SmallInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["profiles.user_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "local_date", "exercise_id", "set_number"),
        sa.CheckConstraint("exercise_id ~ '^[a-z0-9_-]{1,80}$'", name="ck_workout_log_sets_exercise_id"),
        sa.CheckConstraint("set_number BETWEEN 1 AND 20", name="ck_workout_log_sets_set_number"),
        sa.CheckConstraint(
            "(repetitions BETWEEN 1 AND 100 AND hold_seconds IS NULL) OR "
            "(repetitions IS NULL AND hold_seconds BETWEEN 1 AND 600)",
            name="ck_workout_log_sets_value",
        ),
    )
    op.create_index("ix_workout_log_sets_owner_date", "workout_log_sets", ["user_id", "local_date"])


def downgrade() -> None:
    op.drop_index("ix_workout_log_sets_owner_date", table_name="workout_log_sets")
    op.drop_table("workout_log_sets")
