"""Add pgvector indexes and embedding columns.

Revision ID: 0003
Revises: 0002
Create Date: 2026-04-22 09:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    conn = op.get_bind()

    conn.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))
    conn.execute(sa.text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))

    # Memory chunks conversion
    conn.execute(sa.text("ALTER TABLE memory_chunks ALTER COLUMN embedding TYPE vector(1536) USING embedding::vector(1536)"))
    conn.execute(sa.text("ALTER TABLE memory_chunks ADD COLUMN embedding_model TEXT"))
    conn.execute(sa.text("UPDATE memory_chunks SET embedding_model = 'text-embedding-3-small'"))
    conn.execute(sa.text("ALTER TABLE memory_chunks ALTER COLUMN embedding_model SET NOT NULL"))
    conn.execute(sa.text("CREATE INDEX idx_memory_chunks_embedding_hnsw ON memory_chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)"))
    conn.execute(sa.text("CREATE INDEX idx_memory_chunks_fts ON memory_chunks USING gin(to_tsvector('english', content))"))

    # Contacts
    conn.execute(sa.text("ALTER TABLE contacts ADD COLUMN search_embedding vector(1536)"))
    conn.execute(sa.text("CREATE INDEX idx_contacts_embedding_hnsw ON contacts USING hnsw (search_embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64) WHERE search_embedding IS NOT NULL AND deleted_at IS NULL"))
    conn.execute(sa.text("CREATE INDEX idx_contacts_name_trgm ON contacts USING gin((first_name || ' ' || last_name) gin_trgm_ops)"))

    # Accounts
    conn.execute(sa.text("ALTER TABLE accounts ADD COLUMN search_embedding vector(1536)"))
    conn.execute(sa.text("CREATE INDEX idx_accounts_embedding_hnsw ON accounts USING hnsw (search_embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64) WHERE search_embedding IS NOT NULL AND deleted_at IS NULL"))
    conn.execute(sa.text("CREATE INDEX idx_accounts_name_trgm ON accounts USING gin(name gin_trgm_ops)"))

    # Deals
    conn.execute(sa.text("ALTER TABLE deals ADD COLUMN search_embedding vector(1536)"))
    conn.execute(sa.text("CREATE INDEX idx_deals_embedding_hnsw ON deals USING hnsw (search_embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64) WHERE search_embedding IS NOT NULL AND deleted_at IS NULL"))

    # Activities
    conn.execute(sa.text("ALTER TABLE activities ADD COLUMN body_embedding vector(1536)"))
    conn.execute(sa.text("CREATE INDEX idx_activities_embedding_hnsw ON activities USING hnsw (body_embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64) WHERE body_embedding IS NOT NULL AND deleted_at IS NULL"))

    # Products
    conn.execute(sa.text("ALTER TABLE products ADD COLUMN search_embedding vector(1536)"))
    conn.execute(sa.text("CREATE INDEX idx_products_embedding_hnsw ON products USING hnsw (search_embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64) WHERE search_embedding IS NOT NULL AND deleted_at IS NULL"))


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_products_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE products DROP COLUMN IF EXISTS search_embedding"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_activities_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE activities DROP COLUMN IF EXISTS body_embedding"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_deals_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE deals DROP COLUMN IF EXISTS search_embedding"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_accounts_name_trgm"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_accounts_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE accounts DROP COLUMN IF EXISTS search_embedding"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_contacts_name_trgm"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_contacts_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE contacts DROP COLUMN IF EXISTS search_embedding"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_memory_chunks_fts"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_memory_chunks_embedding_hnsw"))
    conn.execute(sa.text("ALTER TABLE memory_chunks DROP COLUMN IF EXISTS embedding_model"))
    conn.execute(sa.text("ALTER TABLE memory_chunks ALTER COLUMN embedding TYPE FLOAT[] USING embedding::float8[]"))
