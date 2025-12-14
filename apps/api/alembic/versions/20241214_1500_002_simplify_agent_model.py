"""Simplify agent model and remove voices

Revision ID: 20241214_1500_002
Revises: 20241214_1200_001
Create Date: 2024-12-14 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20241214_1500_002'
down_revision: Union[str, None] = '20241214_1200_001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade database schema."""
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    
    # Check if the constraint exists before trying to drop it
    constraints = [c['name'] for c in inspector.get_foreign_keys('agents')]
    if 'fk_agents_default_voice_id' in constraints:
        op.drop_constraint('fk_agents_default_voice_id', 'agents', type_='foreignkey')
    
    # Get existing columns
    existing_columns = [c['name'] for c in inspector.get_columns('agents')]
    
    # Remove old columns from agents table (only if they exist)
    if 'default_voice_id' in existing_columns:
        op.drop_column('agents', 'default_voice_id')
    if 'catchphrases' in existing_columns:
        op.drop_column('agents', 'catchphrases')
    if 'content_rules' in existing_columns:
        op.drop_column('agents', 'content_rules')
    if 'default_background' in existing_columns:
        op.drop_column('agents', 'default_background')
    if 'persona_prompt' in existing_columns:
        op.drop_column('agents', 'persona_prompt')
    
    # Check if voices table exists before trying to drop it
    if 'voices' in inspector.get_table_names():
        op.drop_table('voices')
    
    # Add new columns (only if they don't exist)
    if 'personality_description' not in existing_columns:
        op.add_column('agents', sa.Column('personality_description', sa.Text(), nullable=False, server_default=''))
    if 'has_generated_images' not in existing_columns:
        op.add_column('agents', sa.Column('has_generated_images', sa.Boolean(), nullable=False, server_default='false'))
    
    # Add unique constraint to name (check if it doesn't exist)
    unique_constraints = [c['name'] for c in inspector.get_unique_constraints('agents')]
    if 'uq_agents_name' not in unique_constraints:
        op.create_unique_constraint('uq_agents_name', 'agents', ['name'])
    
    # Remove server defaults after backfill
    op.alter_column('agents', 'personality_description', server_default=None)
    op.alter_column('agents', 'has_generated_images', server_default=None)


def downgrade() -> None:
    """Downgrade database schema."""
    # This is a destructive migration, downgrade recreates the old structure
    # but data will be lost
    
    # Remove unique constraint
    op.drop_constraint('uq_agents_name', 'agents', type_='unique')
    
    # Remove new columns
    op.drop_column('agents', 'has_generated_images')
    op.drop_column('agents', 'personality_description')
    
    # Add back old columns
    op.add_column('agents', sa.Column('persona_prompt', sa.Text(), nullable=False, server_default=''))
    op.add_column('agents', sa.Column('default_background', sa.Text(), nullable=True))
    op.add_column('agents', sa.Column('content_rules', postgresql.JSON(), nullable=False, server_default='{}'))
    op.add_column('agents', sa.Column('catchphrases', postgresql.ARRAY(sa.Text()), nullable=False, server_default='{}'))
    op.add_column('agents', sa.Column('default_voice_id', sa.String(36), nullable=True))
    
    # Recreate voices table
    op.create_table(
        'voices',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('provider_voice_id', sa.String(255), nullable=True),
        sa.Column('is_cloned', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('clone_audio_url', sa.Text(), nullable=True),
        sa.Column('config', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    
    # Add back foreign key
    op.create_foreign_key(
        'fk_agents_default_voice_id',
        'agents',
        'voices',
        ['default_voice_id'],
        ['id'],
        ondelete='SET NULL'
    )
    
    # Remove server defaults
    op.alter_column('agents', 'persona_prompt', server_default=None)
    op.alter_column('agents', 'content_rules', server_default=None)
    op.alter_column('agents', 'catchphrases', server_default=None)

