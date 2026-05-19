"""Add seller_listings table for direct sell-form submissions."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'seller_listings',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('seller_name', sa.String(255), nullable=True),
        sa.Column('occupation', sa.String(255), nullable=True),
        sa.Column('reason_for_selling', sa.String(255), nullable=True),
        sa.Column('address', sa.String(500), nullable=False),
        sa.Column('city', sa.String(255), nullable=True),
        sa.Column('state', sa.String(10), nullable=True),
        sa.Column('year_built', sa.Integer(), nullable=True),
        sa.Column('beds', sa.Integer(), nullable=True),
        sa.Column('baths', sa.Numeric(4, 1), nullable=True),
        sa.Column('sqft', sa.Integer(), nullable=True),
        sa.Column('has_pool', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('price_per_sqft', sa.Numeric(10, 2), nullable=True),
        sa.Column('total_price', sa.Numeric(14, 2), nullable=True),
        sa.Column('photo_paths', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('status', sa.String(50), nullable=False, server_default='active'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_seller_listings_city', 'seller_listings', ['city'])
    op.create_index('ix_seller_listings_status', 'seller_listings', ['status'])
    op.create_index('ix_seller_listings_created_at', 'seller_listings', ['created_at'])


def downgrade() -> None:
    op.drop_index('ix_seller_listings_created_at', table_name='seller_listings')
    op.drop_index('ix_seller_listings_status', table_name='seller_listings')
    op.drop_index('ix_seller_listings_city', table_name='seller_listings')
    op.drop_table('seller_listings')
