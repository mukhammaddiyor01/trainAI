"""Store explicit meal observations and ordered portions."""
from alembic import op
import sqlalchemy as sa

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("meal_logs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("local_date", sa.Date(), nullable=False),
        sa.Column("local_minute", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("local_minute BETWEEN 0 AND 1439", name="ck_meal_logs_minute"))
    op.create_index("ix_meal_logs_owner_date", "meal_logs", ["user_id", "local_date"])
    op.create_table("meal_log_portions",
        sa.Column("meal_id", sa.Uuid(), sa.ForeignKey("meal_logs.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("position", sa.SmallInteger(), primary_key=True),
        sa.Column("food_id", sa.String(80), nullable=False),
        sa.Column("grams", sa.Float(), nullable=False),
        sa.CheckConstraint("position BETWEEN 1 AND 50", name="ck_meal_log_portions_position"),
        sa.CheckConstraint("grams > 0 AND grams <= 10000", name="ck_meal_log_portions_grams"))


def downgrade():
    op.drop_table("meal_log_portions")
    op.drop_index("ix_meal_logs_owner_date", table_name="meal_logs")
    op.drop_table("meal_logs")
