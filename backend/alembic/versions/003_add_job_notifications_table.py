"""Add job notifications table

Revision ID: 003
Revises: 002
Create Date: 2026-12-17 15:35:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create job_notifications table for admin-managed job postings."""
    
    op.create_table(
        'job_notifications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('notification_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('organization', sa.String(), nullable=False),
        sa.Column('advt_no', sa.String(), nullable=False),
        sa.Column('board_type', sa.String(), nullable=False),
        sa.Column('sector', sa.String(), nullable=False),
        sa.Column('state', sa.String(), nullable=False),
        sa.Column('qualification_level', sa.String(), nullable=False),
        sa.Column('qualification_label', sa.String(), nullable=False),
        sa.Column('vacancies', sa.Integer(), nullable=True),
        sa.Column('vacancy_breakdown', sa.JSON(), nullable=False),
        sa.Column('min_age', sa.Integer(), nullable=False),
        sa.Column('max_age', sa.Integer(), nullable=False),
        sa.Column('fee', sa.JSON(), nullable=False),
        sa.Column('pay_scale', sa.String(), nullable=False),
        sa.Column('start_date', sa.String(), nullable=False),
        sa.Column('last_date', sa.String(), nullable=False),
        sa.Column('exam_date', sa.String(), nullable=True),
        sa.Column('selection_stages', sa.JSON(), nullable=False),
        sa.Column('highlights', sa.JSON(), nullable=False),
        sa.Column('official_url', sa.String(), nullable=False),
        sa.Column('is_new', sa.Boolean(), default=False, nullable=False),
        sa.Column('is_expired', sa.Boolean(), default=False, nullable=False),
        sa.Column('physical_required', sa.Boolean(), default=False, nullable=False),
        sa.Column('is_uploaded', sa.Boolean(), default=False, nullable=False),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for fast querying
    op.create_index(op.f('ix_job_notifications_id'), 'job_notifications', ['id'], unique=False)
    op.create_index(op.f('ix_job_notifications_notification_id'), 'job_notifications', ['notification_id'], unique=True)
    op.create_index(op.f('ix_job_notifications_organization'), 'job_notifications', ['organization'], unique=False)
    op.create_index(op.f('ix_job_notifications_board_type'), 'job_notifications', ['board_type'], unique=False)
    op.create_index(op.f('ix_job_notifications_sector'), 'job_notifications', ['sector'], unique=False)
    op.create_index(op.f('ix_job_notifications_state'), 'job_notifications', ['state'], unique=False)
    op.create_index(op.f('ix_job_notifications_is_expired'), 'job_notifications', ['is_expired'], unique=False)


def downgrade() -> None:
    """Drop job_notifications table."""
    op.drop_index(op.f('ix_job_notifications_is_expired'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_state'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_sector'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_board_type'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_organization'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_notification_id'), table_name='job_notifications')
    op.drop_index(op.f('ix_job_notifications_id'), table_name='job_notifications')
    op.drop_table('job_notifications')
