"""initial_schema

Revision ID: 20241214_1200_001
Revises: 
Create Date: 2024-12-14 12:00:00

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20241214_1200_001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create voices table
    op.create_table(
        "voices",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("provider", sa.String(50), nullable=False),
        sa.Column("provider_voice_id", sa.String(255), nullable=True),
        sa.Column("is_cloned", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("clone_audio_url", sa.Text(), nullable=True),
        sa.Column("config", postgresql.JSON(), nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # Create agents table
    op.create_table(
        "agents",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("persona_prompt", sa.Text(), nullable=False),
        sa.Column("catchphrases", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("content_rules", postgresql.JSON(), nullable=False, server_default="{}"),
        sa.Column("default_background", sa.Text(), nullable=True),
        sa.Column("reference_images_folder", sa.String(500), nullable=True),
        sa.Column("default_voice_id", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(["default_voice_id"], ["voices.id"], ondelete="SET NULL"),
    )

    # Create jobs table
    op.create_table(
        "jobs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("agent_id", sa.String(36), nullable=False),
        sa.Column("theme_prompt", sa.Text(), nullable=False),
        sa.Column("background_prompt", sa.Text(), nullable=True),
        sa.Column("status", sa.String(50), nullable=False),
        sa.Column("current_step", sa.String(100), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("script", sa.Text(), nullable=True),
        sa.Column("generated_image_urls", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("video_url", sa.Text(), nullable=True),
        sa.Column("estimated_cost_usd", sa.Numeric(10, 4), nullable=True),
        sa.Column("actual_cost_usd", sa.Numeric(10, 4), nullable=True),
        sa.Column("job_metadata", postgresql.JSON(), nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(["agent_id"], ["agents.id"], ondelete="CASCADE"),
    )

    # Create indexes
    op.create_index("idx_jobs_agent_id", "jobs", ["agent_id"])
    op.create_index("idx_jobs_status", "jobs", ["status"])
    op.create_index("idx_jobs_created_at", "jobs", ["created_at"], postgresql_ops={"created_at": "DESC"})


def downgrade() -> None:
    op.drop_index("idx_jobs_created_at", table_name="jobs")
    op.drop_index("idx_jobs_status", table_name="jobs")
    op.drop_index("idx_jobs_agent_id", table_name="jobs")
    op.drop_table("jobs")
    op.drop_table("agents")
    op.drop_table("voices")

