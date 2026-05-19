"""Add application-specific tables (users, activities, embeddings, etc)."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('username', sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('first_name', sa.String(255), nullable=True),
        sa.Column('last_name', sa.String(255), nullable=True),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('preferred_location', sa.String(255), nullable=True),
        sa.Column('price_range_min', sa.Integer(), nullable=True),
        sa.Column('price_range_max', sa.Integer(), nullable=True),
        sa.Column('bedrooms_min', sa.Integer(), nullable=True),
        sa.Column('preferred_property_types', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.true(), nullable=True),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_unique_constraint('uq_users_email', 'users', ['email'])
    op.create_unique_constraint('uq_users_username', 'users', ['username'])
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_username', 'users', ['username'])

    # Create user_activity table
    op.create_table(
        'user_activity',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('session_id', sa.String(36), nullable=False),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('listing_id', sa.Integer(), nullable=True),
        sa.Column('event_metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_user_activity_user_id', 'user_activity', ['user_id'])
    op.create_index('ix_user_activity_session_id', 'user_activity', ['session_id'])
    op.create_index('ix_user_activity_listing_id', 'user_activity', ['listing_id'])
    op.create_index('ix_user_activity_created_at', 'user_activity', ['created_at'])

    # Create listing_embeddings table with pgvector
    # Note: pgvector extension will be installed separately on production
    op.create_table(
        'listing_embeddings',
        sa.Column('listing_id', sa.Integer(), nullable=False),
        sa.Column('embedding', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('embedded_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('listing_id')
    )

    # Create user_preference_vectors table
    op.create_table(
        'user_preference_vectors',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('preference_vector', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('embedding_count', sa.Integer(), server_default='0', nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('user_id')
    )

    # Create saved_searches table
    op.create_table(
        'saved_searches',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(1000), nullable=True),
        sa.Column('filters', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('search_type', sa.String(50), nullable=True),
        sa.Column('alert_enabled', sa.Boolean(), server_default=sa.false(), nullable=True),
        sa.Column('alert_frequency', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_saved_searches_user_id', 'saved_searches', ['user_id'])

    # Create tour_requests table
    op.create_table(
        'tour_requests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('listing_id', sa.Integer(), nullable=False),
        sa.Column('preferred_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('preferred_time', sa.String(50), nullable=True),
        sa.Column('tour_type', sa.String(50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('status', sa.String(50), server_default='pending', nullable=True),
        sa.Column('visitor_phone', sa.String(20), nullable=True),
        sa.Column('visitor_email', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('confirmed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_tour_requests_user_id', 'tour_requests', ['user_id'])
    op.create_index('ix_tour_requests_listing_id', 'tour_requests', ['listing_id'])


def downgrade() -> None:
    op.drop_index('ix_tour_requests_listing_id', table_name='tour_requests')
    op.drop_index('ix_tour_requests_user_id', table_name='tour_requests')
    op.drop_table('tour_requests')

    op.drop_index('ix_saved_searches_user_id', table_name='saved_searches')
    op.drop_table('saved_searches')

    op.drop_table('user_preference_vectors')

    op.drop_index('ix_listing_embeddings_vector', table_name='listing_embeddings')
    op.drop_table('listing_embeddings')

    op.drop_index('ix_user_activity_created_at', table_name='user_activity')
    op.drop_index('ix_user_activity_listing_id', table_name='user_activity')
    op.drop_index('ix_user_activity_session_id', table_name='user_activity')
    op.drop_index('ix_user_activity_user_id', table_name='user_activity')
    op.drop_table('user_activity')

    op.drop_unique_constraint('uq_users_username', table_name='users')
    op.drop_unique_constraint('uq_users_email', table_name='users')
    op.drop_index('ix_users_username', table_name='users')
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
