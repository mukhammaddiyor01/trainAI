"""Store weekly plan proposals and version snapshots."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("weekly_plan_proposals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("base_version_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("source_digest", sa.String(64), nullable=False),
        sa.Column("plan_digest", sa.String(64), nullable=False),
        sa.Column("content", postgresql.JSONB(none_as_null=True), nullable=False),
        sa.Column("reasons", postgresql.JSONB(none_as_null=True), nullable=True),
        sa.Column("explanation_digest", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "id", name="uq_weekly_proposal_owner_id"),
        sa.CheckConstraint("(status = 'pending' AND approved_at IS NULL) OR "
                           "(status = 'approved' AND approved_at IS NOT NULL)", name="ck_weekly_proposal_lifecycle"),
        sa.CheckConstraint("source_digest ~ '^[0-9a-f]{64}$' AND plan_digest ~ '^[0-9a-f]{64}$'",
                           name="ck_weekly_proposal_digests"),
        sa.CheckConstraint("jsonb_typeof(content) = 'array' AND jsonb_array_length(content) = 7",
                           name="ck_weekly_proposal_content"),
        sa.CheckConstraint("(base_version_id IS NULL AND reasons IS NULL AND explanation_digest IS NULL) OR "
                           "(base_version_id IS NOT NULL AND reasons IS NOT NULL AND explanation_digest IS NOT NULL "
                           "AND jsonb_typeof(reasons) = 'array' AND jsonb_array_length(reasons) > 0 "
                           "AND explanation_digest ~ '^[0-9a-f]{64}$')", name="ck_weekly_proposal_reasons"))
    op.create_index("ix_weekly_proposals_owner_created", "weekly_plan_proposals", ["user_id", "created_at"])
    op.create_table("weekly_plan_versions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("proposal_id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("plan_digest", sa.String(64), nullable=False),
        sa.Column("content", postgresql.JSONB(none_as_null=True), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("superseded_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "id", name="uq_weekly_version_owner_id"),
        sa.UniqueConstraint("user_id", "version", name="uq_weekly_version_number"),
        sa.UniqueConstraint("proposal_id", name="uq_weekly_version_proposal"),
        sa.ForeignKeyConstraint(["user_id", "proposal_id"], ["weekly_plan_proposals.user_id", "weekly_plan_proposals.id"],
                                ondelete="CASCADE"),
        sa.CheckConstraint("version >= 1", name="ck_weekly_version_number"),
        sa.CheckConstraint("plan_digest ~ '^[0-9a-f]{64}$'", name="ck_weekly_version_digest"),
        sa.CheckConstraint("jsonb_typeof(content) = 'array' AND jsonb_array_length(content) = 7",
                           name="ck_weekly_version_content"),
        sa.CheckConstraint("(status = 'active' AND superseded_at IS NULL) OR "
                           "(status = 'superseded' AND superseded_at IS NOT NULL)", name="ck_weekly_version_lifecycle"))
    op.create_index("uq_weekly_version_active_owner", "weekly_plan_versions", ["user_id"], unique=True,
                    postgresql_where=sa.text("status = 'active'"))
    op.create_foreign_key("fk_weekly_proposal_base", "weekly_plan_proposals", "weekly_plan_versions",
                          ["user_id", "base_version_id"], ["user_id", "id"])


def downgrade():
    op.drop_constraint("fk_weekly_proposal_base", "weekly_plan_proposals", type_="foreignkey")
    op.drop_index("uq_weekly_version_active_owner", table_name="weekly_plan_versions")
    op.drop_table("weekly_plan_versions")
    op.drop_index("ix_weekly_proposals_owner_created", table_name="weekly_plan_proposals")
    op.drop_table("weekly_plan_proposals")
