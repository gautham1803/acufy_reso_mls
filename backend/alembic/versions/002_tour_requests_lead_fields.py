"""Add lead qualification fields to tour_requests and make user_id nullable."""
from alembic import op
import sqlalchemy as sa

revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make user_id nullable (Google OAuth users may not be logged in)
    op.alter_column('tour_requests', 'user_id', nullable=True)

    # Add lead qualification fields captured from the tour form
    op.add_column('tour_requests', sa.Column('budget_min', sa.Integer(), nullable=True))
    op.add_column('tour_requests', sa.Column('budget_max', sa.Integer(), nullable=True))
    op.add_column('tour_requests', sa.Column('timeline_months', sa.Integer(), nullable=True))
    op.add_column('tour_requests', sa.Column('property_type_preference', sa.String(100), nullable=True))


def downgrade() -> None:
    op.drop_column('tour_requests', 'property_type_preference')
    op.drop_column('tour_requests', 'timeline_months')
    op.drop_column('tour_requests', 'budget_max')
    op.drop_column('tour_requests', 'budget_min')
    op.alter_column('tour_requests', 'user_id', nullable=False)
