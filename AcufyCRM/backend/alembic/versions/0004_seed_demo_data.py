"""Seed demo data for development.

Revision ID: 0004
Revises: 0003
Create Date: 2026-04-22 12:00:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Seed demo data."""
    conn = op.get_bind()

    # Create a demo team
    conn.execute(sa.text("""
        INSERT INTO teams (id, name, timezone, default_currency, created_at, updated_at)
        VALUES (
            'a0000000-0000-0000-0000-000000000001'::uuid,
            'Demo Team',
            'UTC',
            'USD',
            NOW(),
            NOW()
        )
    """))

    # Create demo user
    conn.execute(sa.text("""
        INSERT INTO users (id, team_id, auth0_sub, email, full_name, role, created_at, updated_at)
        VALUES (
            'b0000000-0000-0000-0000-000000000001'::uuid,
            'a0000000-0000-0000-0000-000000000001'::uuid,
            'auth0|demo-user',
            'demo@example.com',
            'Demo User',
            'manager',
            NOW(),
            NOW()
        )
    """))

    # Create deal stages
    conn.execute(sa.text("""
        INSERT INTO deal_stages (id, team_id, name, position, probability, is_won, is_lost, created_at, updated_at)
        VALUES
            ('c0000000-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Prospecting', 1, 10, false, false, NOW(), NOW()),
            ('c0000000-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Qualification', 2, 25, false, false, NOW(), NOW()),
            ('c0000000-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Proposal', 3, 50, false, false, NOW(), NOW()),
            ('c0000000-0000-0000-0000-000000000004'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Negotiation', 4, 75, false, false, NOW(), NOW()),
            ('c0000000-0000-0000-0000-000000000005'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Won', 5, 100, true, false, NOW(), NOW()),
            ('c0000000-0000-0000-0000-000000000006'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Lost', 6, 0, false, true, NOW(), NOW())
    """))

    # Create accounts
    conn.execute(sa.text("""
        INSERT INTO accounts (id, team_id, name, industry, website, size, owner_user_id, created_at, updated_at)
        VALUES
            ('d0000000-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Acme Corp', 'Manufacturing', 'acme.com', 500, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW()),
            ('d0000000-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'TechFlow Inc', 'Software', 'techflow.io', 250, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW()),
            ('d0000000-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Global Solutions Ltd', 'Consulting', 'global-solutions.com', 1000, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW())
    """))

    # Create contacts
    conn.execute(sa.text("""
        INSERT INTO contacts (id, team_id, account_id, first_name, last_name, email, phone, title, stage, lead_score, owner_user_id, created_at, updated_at)
        VALUES
            ('e0000000-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000001'::uuid, 'John', 'Doe', 'john.doe@acme.com', '+1-555-0101', 'VP Sales', 'prospect', 85, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW()),
            ('e0000000-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000002'::uuid, 'Jane', 'Smith', 'jane.smith@techflow.io', '+1-555-0102', 'CTO', 'prospect', 90, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW()),
            ('e0000000-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000003'::uuid, 'Bob', 'Johnson', 'bob.johnson@global.com', '+1-555-0103', 'CFO', 'lead', 60, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW()),
            ('e0000000-0000-0000-0000-000000000004'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000001'::uuid, 'Alice', 'Williams', 'alice.williams@acme.com', '+1-555-0104', 'Director of Ops', 'prospect', 75, 'b0000000-0000-0000-0000-000000000001'::uuid, NOW(), NOW())
    """))

    # Create products
    conn.execute(sa.text("""
        INSERT INTO products (id, team_id, name, description, price, currency, is_active, created_at, updated_at)
        VALUES
            ('f0000000-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'CRM Pro', 'Full-featured CRM platform', 99000, 'USD', true, NOW(), NOW()),
            ('f0000000-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Implementation', 'Professional implementation services', 75000, 'USD', true, NOW(), NOW()),
            ('f0000000-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Premium Support', '24/7 priority support', 50000, 'USD', true, NOW(), NOW()),
            ('f0000000-0000-0000-0000-000000000004'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'Training Package', 'On-site training program', 30000, 'USD', true, NOW(), NOW()),
            ('f0000000-0000-0000-0000-000000000005'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'API License', 'Extended API access', 25000, 'USD', true, NOW(), NOW())
    """))

    # Create deals
    conn.execute(sa.text("""
        INSERT INTO deals (id, team_id, account_id, contact_id, name, amount, currency, stage_id, owner_user_id, probability, created_at, updated_at)
        VALUES
            ('a1111111-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000001'::uuid, 'Enterprise Platform License', 250000, 'USD', 'c0000000-0000-0000-0000-000000000003'::uuid, 'b0000000-0000-0000-0000-000000000001'::uuid, 70, NOW(), NOW()),
            ('a1111111-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000002'::uuid, 'e0000000-0000-0000-0000-000000000002'::uuid, 'Implementation Services', 75000, 'USD', 'c0000000-0000-0000-0000-000000000004'::uuid, 'b0000000-0000-0000-0000-000000000001'::uuid, 50, NOW(), NOW()),
            ('a1111111-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000004'::uuid, 'Support & Maintenance', 50000, 'USD', 'c0000000-0000-0000-0000-000000000005'::uuid, 'b0000000-0000-0000-0000-000000000001'::uuid, 100, NOW(), NOW()),
            ('a1111111-0000-0000-0000-000000000004'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'd0000000-0000-0000-0000-000000000003'::uuid, 'e0000000-0000-0000-0000-000000000003'::uuid, 'Training Program', 30000, 'USD', 'c0000000-0000-0000-0000-000000000002'::uuid, 'b0000000-0000-0000-0000-000000000001'::uuid, 60, NOW(), NOW())
    """))

    # Create activities
    conn.execute(sa.text("""
        INSERT INTO activities (id, team_id, contact_id, deal_id, type, user_id, subject, occurred_at, created_at, updated_at)
        VALUES
            ('a2222222-0000-0000-0000-000000000001'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000001'::uuid, 'a1111111-0000-0000-0000-000000000001'::uuid, 'call', 'b0000000-0000-0000-0000-000000000001'::uuid, 'Discovery Call', NOW(), NOW(), NOW()),
            ('a2222222-0000-0000-0000-000000000002'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000002'::uuid, 'a1111111-0000-0000-0000-000000000002'::uuid, 'email', 'b0000000-0000-0000-0000-000000000001'::uuid, 'Proposal Sent', NOW(), NOW(), NOW()),
            ('a2222222-0000-0000-0000-000000000003'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000003'::uuid, 'a1111111-0000-0000-0000-000000000003'::uuid, 'meeting', 'b0000000-0000-0000-0000-000000000001'::uuid, 'Demo Session', NOW(), NOW(), NOW()),
            ('a2222222-0000-0000-0000-000000000004'::uuid, 'a0000000-0000-0000-0000-000000000001'::uuid, 'e0000000-0000-0000-0000-000000000004'::uuid, 'a1111111-0000-0000-0000-000000000004'::uuid, 'call', 'b0000000-0000-0000-0000-000000000001'::uuid, 'Follow-up Call', NOW(), NOW(), NOW())
    """))


def downgrade() -> None:
    """Remove seed data."""
    conn = op.get_bind()

    conn.execute(sa.text("DELETE FROM activities WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM deals WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM products WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM contacts WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM deal_stages WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM accounts WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM users WHERE team_id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
    conn.execute(sa.text("DELETE FROM teams WHERE id = 'a0000000-0000-0000-0000-000000000001'::uuid"))
