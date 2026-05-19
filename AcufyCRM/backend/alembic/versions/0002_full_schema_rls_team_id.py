"""0002 — Full schema: drop incomplete 0001 tables, recreate all 22 tables with RLS on app.current_team_id.

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-22 00:00:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    # ── Drop incomplete tables from 0001 ─────────────────────────────────────
    conn.execute(sa.text(
        "DROP TABLE IF EXISTS memory_chunks, activities, deals, contacts, accounts CASCADE"
    ))

    # ── Drop existing enum types to recreate them cleanly ─────────────────────
    conn.execute(sa.text("DROP TYPE IF EXISTS user_role CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS calendar_provider_enum CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS contact_stage CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS activity_type CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS task_priority CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS agent_run_status CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS agent_task_status CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS approval_action_type CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS approval_status CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS compliance_result CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS deal_contact_role CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS consent_type CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS consent_action CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS custom_field_entity_type CASCADE"))
    conn.execute(sa.text("DROP TYPE IF EXISTS custom_field_type CASCADE"))

    # ── ENUM types ────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TYPE user_role AS ENUM ('admin','manager','rep');
        CREATE TYPE calendar_provider_enum AS ENUM ('google','microsoft');
        CREATE TYPE contact_stage AS ENUM ('lead','prospect','customer','churned');
        CREATE TYPE activity_type AS ENUM ('call','email','sms','note','meeting','task','document_sent');
        CREATE TYPE task_priority AS ENUM ('low','medium','high');
        CREATE TYPE agent_run_status AS ENUM ('running','awaiting_approval','complete','failed','cancelled');
        CREATE TYPE agent_task_status AS ENUM ('running','complete','failed');
        CREATE TYPE approval_action_type AS ENUM ('send_email','send_sms','calendar_event');
        CREATE TYPE approval_status AS ENUM ('pending','approved','rejected','expired');
        CREATE TYPE compliance_result AS ENUM ('pass','fail','soft_block');
        CREATE TYPE deal_contact_role AS ENUM ('decision_maker','champion','influencer','blocker','end_user');
        CREATE TYPE consent_type AS ENUM ('sms','email','gdpr');
        CREATE TYPE consent_action AS ENUM ('grant','revoke');
        CREATE TYPE custom_field_entity_type AS ENUM ('account','contact','deal','product');
        CREATE TYPE custom_field_type AS ENUM ('text','number','date','boolean','select','multi_select');
    """))

    # ── teams ─────────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE teams (
            id UUID PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            timezone VARCHAR(50) NOT NULL DEFAULT 'UTC',
            default_currency VARCHAR(3) NOT NULL DEFAULT 'USD',
            company_signature_block TEXT,
            active_rule_packs TEXT[] NOT NULL DEFAULT ARRAY['universal'],
            pipeline_stages JSONB NOT NULL DEFAULT '[]'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """))

    # ── users ─────────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE users (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            auth0_sub VARCHAR(255) NOT NULL UNIQUE,
            email VARCHAR(320) NOT NULL,
            full_name VARCHAR(255) NOT NULL DEFAULT '',
            role user_role NOT NULL DEFAULT 'rep',
            is_active BOOLEAN NOT NULL DEFAULT true,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_users_team_id ON users(team_id);
        CREATE INDEX ix_users_email ON users(email);
    """))

    # ── user_calendar_integrations ────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE user_calendar_integrations (
            id UUID PRIMARY KEY,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            provider calendar_provider_enum NOT NULL,
            access_token_encrypted TEXT NOT NULL,
            refresh_token_encrypted TEXT NOT NULL,
            token_expires_at TIMESTAMP WITH TIME ZONE,
            scopes TEXT[] NOT NULL DEFAULT ARRAY[]::text[],
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_user_calendar_integrations_user_id ON user_calendar_integrations(user_id);
    """))

    # ── accounts ──────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE accounts (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            domain VARCHAR(255),
            industry VARCHAR(100),
            size INTEGER,
            annual_revenue NUMERIC(18, 2),
            description TEXT,
            website VARCHAR(512),
            phone VARCHAR(50),
            address_json JSONB,
            custom_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
            owner_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_accounts_team_id ON accounts(team_id);
        CREATE INDEX ix_accounts_domain ON accounts(domain);
    """))

    # ── contacts ──────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE contacts (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            account_id UUID REFERENCES accounts(id) ON DELETE SET NULL,
            first_name VARCHAR(150) NOT NULL,
            last_name VARCHAR(150) NOT NULL,
            email VARCHAR(320),
            phone VARCHAR(50),
            title VARCHAR(200),
            department VARCHAR(200),
            linkedin_url VARCHAR(512),
            consent_sms BOOLEAN NOT NULL DEFAULT false,
            consent_email BOOLEAN NOT NULL DEFAULT false,
            consent_source TEXT,
            consent_timestamp TIMESTAMP WITH TIME ZONE,
            unsubscribed_at TIMESTAMP WITH TIME ZONE,
            lead_score INTEGER NOT NULL DEFAULT 0,
            stage contact_stage NOT NULL DEFAULT 'lead',
            custom_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
            owner_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_contacts_team_id ON contacts(team_id);
        CREATE INDEX ix_contacts_account_id ON contacts(account_id);
        CREATE INDEX ix_contacts_email ON contacts(email);
    """))

    # ── products ──────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE products (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            sku VARCHAR(100),
            description TEXT,
            price NUMERIC(18, 2) NOT NULL,
            currency VARCHAR(3) NOT NULL DEFAULT 'USD',
            is_active BOOLEAN NOT NULL DEFAULT true,
            custom_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_products_team_id ON products(team_id);
    """))

    # ── deal_stages ───────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE deal_stages (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            name VARCHAR(100) NOT NULL,
            position INTEGER NOT NULL,
            probability INTEGER NOT NULL DEFAULT 50,
            is_won BOOLEAN NOT NULL DEFAULT false,
            is_lost BOOLEAN NOT NULL DEFAULT false,
            color VARCHAR(7) NOT NULL DEFAULT '#94a3b8',
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_deal_stages_team_id ON deal_stages(team_id);
    """))

    # ── deals ─────────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE deals (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            amount NUMERIC(18, 2),
            currency VARCHAR(3) NOT NULL DEFAULT 'USD',
            expected_close_date DATE,
            probability INTEGER,
            stage_id UUID NOT NULL REFERENCES deal_stages(id) ON DELETE RESTRICT,
            contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
            account_id UUID REFERENCES accounts(id) ON DELETE SET NULL,
            owner_user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            description TEXT,
            custom_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE,
            CONSTRAINT ck_deals_contact_or_account CHECK (contact_id IS NOT NULL OR account_id IS NOT NULL)
        );
        CREATE INDEX ix_deals_team_id ON deals(team_id);
        CREATE INDEX ix_deals_stage_id ON deals(stage_id);
        CREATE INDEX ix_deals_contact_id ON deals(contact_id);
        CREATE INDEX ix_deals_account_id ON deals(account_id);
    """))

    # ── deal_contact_roles ────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE deal_contact_roles (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            deal_id UUID NOT NULL REFERENCES deals(id) ON DELETE CASCADE,
            contact_id UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
            role deal_contact_role NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE,
            UNIQUE (deal_id, contact_id)
        );
        CREATE INDEX ix_deal_contact_roles_team_id ON deal_contact_roles(team_id);
        CREATE INDEX ix_deal_contact_roles_deal_id ON deal_contact_roles(deal_id);
    """))

    # ── deal_line_items ───────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE deal_line_items (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            deal_id UUID NOT NULL REFERENCES deals(id) ON DELETE CASCADE,
            product_id UUID NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
            quantity NUMERIC(12, 4) NOT NULL,
            unit_price NUMERIC(18, 2) NOT NULL,
            discount_pct NUMERIC(5, 2) NOT NULL DEFAULT 0,
            total NUMERIC(18, 2) NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_deal_line_items_deal_id ON deal_line_items(deal_id);
    """))

    # ── activities ────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE activities (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            type activity_type NOT NULL,
            contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
            account_id UUID REFERENCES accounts(id) ON DELETE SET NULL,
            deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            subject TEXT NOT NULL,
            body TEXT,
            occurred_at TIMESTAMP WITH TIME ZONE NOT NULL,
            metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_activities_team_id ON activities(team_id);
        CREATE INDEX ix_activities_contact_id ON activities(contact_id);
        CREATE INDEX ix_activities_deal_id ON activities(deal_id);
    """))

    # ── tasks ─────────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE tasks (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            description TEXT,
            due_at TIMESTAMP WITH TIME ZONE NOT NULL,
            contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
            deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
            account_id UUID REFERENCES accounts(id) ON DELETE SET NULL,
            assigned_to UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            created_by UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            is_ai_proposed BOOLEAN NOT NULL DEFAULT false,
            completed_at TIMESTAMP WITH TIME ZONE,
            priority task_priority NOT NULL DEFAULT 'medium',
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_tasks_team_id ON tasks(team_id);
    """))

    # ── documents ─────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE documents (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            name VARCHAR(512) NOT NULL,
            storage_key TEXT NOT NULL,
            mime_type VARCHAR(255) NOT NULL,
            size_bytes INTEGER NOT NULL,
            deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
            contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
            uploaded_by UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_documents_team_id ON documents(team_id);
        CREATE INDEX ix_documents_deal_id ON documents(deal_id);
    """))

    # ── consent_records ───────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE consent_records (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            contact_id UUID NOT NULL REFERENCES contacts(id) ON DELETE RESTRICT,
            type consent_type NOT NULL,
            action consent_action NOT NULL,
            source TEXT NOT NULL,
            ip_address VARCHAR(45),
            user_agent TEXT,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_consent_records_team_id ON consent_records(team_id);
        CREATE INDEX ix_consent_records_contact_id ON consent_records(contact_id);
    """))

    # ── agent_runs ────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE agent_runs (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
            goal TEXT NOT NULL,
            context JSONB NOT NULL DEFAULT '{}'::jsonb,
            status agent_run_status NOT NULL DEFAULT 'running',
            started_at TIMESTAMP WITH TIME ZONE NOT NULL,
            completed_at TIMESTAMP WITH TIME ZONE,
            error TEXT,
            total_cost_usd NUMERIC(12, 6) NOT NULL DEFAULT 0,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_agent_runs_team_id ON agent_runs(team_id);
    """))

    # ── agent_tasks ───────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE agent_tasks (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            run_id UUID NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
            agent_name VARCHAR(100) NOT NULL,
            input JSONB NOT NULL DEFAULT '{}'::jsonb,
            output JSONB,
            tool_calls JSONB NOT NULL DEFAULT '[]'::jsonb,
            status agent_task_status NOT NULL DEFAULT 'running',
            started_at TIMESTAMP WITH TIME ZONE NOT NULL,
            completed_at TIMESTAMP WITH TIME ZONE,
            cost_usd NUMERIC(12, 6) NOT NULL DEFAULT 0,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_agent_tasks_team_id ON agent_tasks(team_id);
        CREATE INDEX ix_agent_tasks_run_id ON agent_tasks(run_id);
    """))

    # ── agent_approvals ───────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE agent_approvals (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            run_id UUID NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
            agent_name VARCHAR(100) NOT NULL,
            action_type approval_action_type NOT NULL,
            draft_content JSONB NOT NULL,
            agent_reasoning TEXT NOT NULL,
            compliance_results JSONB NOT NULL DEFAULT '{}'::jsonb,
            status approval_status NOT NULL DEFAULT 'pending',
            decided_by UUID REFERENCES users(id) ON DELETE SET NULL,
            decided_at TIMESTAMP WITH TIME ZONE,
            human_edits JSONB,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_agent_approvals_team_id ON agent_approvals(team_id);
        CREATE INDEX ix_agent_approvals_run_id ON agent_approvals(run_id);
    """))

    # ── memory_chunks ─────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE memory_chunks (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            contact_id UUID REFERENCES contacts(id) ON DELETE SET NULL,
            account_id UUID REFERENCES accounts(id) ON DELETE SET NULL,
            deal_id UUID REFERENCES deals(id) ON DELETE SET NULL,
            content TEXT NOT NULL,
            embedding FLOAT[] NOT NULL,
            source TEXT NOT NULL,
            metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_memory_chunks_team_id ON memory_chunks(team_id);
        CREATE INDEX ix_memory_chunks_contact_id ON memory_chunks(contact_id);
    """))

    # ── audit_logs ────────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE audit_logs (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            user_id UUID REFERENCES users(id) ON DELETE SET NULL,
            agent_run_id UUID REFERENCES agent_runs(id) ON DELETE SET NULL,
            entity_type VARCHAR(100) NOT NULL,
            entity_id UUID NOT NULL,
            action VARCHAR(100) NOT NULL,
            old_value JSONB,
            new_value JSONB,
            ip_address VARCHAR(45),
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_audit_logs_team_id ON audit_logs(team_id);
    """))

    # ── compliance_checks ─────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE compliance_checks (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            run_id UUID NOT NULL REFERENCES agent_runs(id) ON DELETE CASCADE,
            approval_id UUID REFERENCES agent_approvals(id) ON DELETE SET NULL,
            rule_pack_id VARCHAR(100) NOT NULL,
            rule_pack_version VARCHAR(50) NOT NULL,
            rule_id VARCHAR(100) NOT NULL,
            rule_version VARCHAR(50) NOT NULL,
            result compliance_result NOT NULL,
            details JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX ix_compliance_checks_team_id ON compliance_checks(team_id);
        CREATE INDEX ix_compliance_checks_run_id ON compliance_checks(run_id);
    """))

    # ── custom_fields ─────────────────────────────────────────────────────────
    conn.execute(sa.text("""
        CREATE TABLE custom_fields (
            id UUID PRIMARY KEY,
            team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
            entity_type custom_field_entity_type NOT NULL,
            name VARCHAR(100) NOT NULL,
            field_type custom_field_type NOT NULL,
            options JSONB,
            is_required BOOLEAN NOT NULL DEFAULT false,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
            deleted_at TIMESTAMP WITH TIME ZONE
        );
        CREATE INDEX ix_custom_fields_team_id ON custom_fields(team_id);
    """))

    # ── RLS: enable and create policies ──────────────────────────────────────
    _rls_tables = [
        "accounts", "contacts", "products", "deal_stages", "deals",
        "deal_contact_roles", "deal_line_items", "activities", "tasks",
        "documents", "consent_records", "agent_runs", "agent_tasks",
        "agent_approvals", "memory_chunks", "audit_logs",
        "compliance_checks", "custom_fields",
    ]

    for table in _rls_tables:
        conn.execute(sa.text(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY"))
        conn.execute(sa.text(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY"))
        conn.execute(sa.text(f"""
            CREATE POLICY tenant_isolation ON {table}
            USING (team_id = (current_setting('app.current_team_id', TRUE))::uuid)
        """))

        # Service-role bypass (used by migrations and background workers)
        conn.execute(sa.text(f"""
            CREATE POLICY service_bypass ON {table}
            TO acufy
            USING (true)
            WITH CHECK (true)
        """))


def downgrade() -> None:
    conn = op.get_bind()

    tables = [
        "custom_fields", "compliance_checks", "audit_logs", "memory_chunks",
        "agent_approvals", "agent_tasks", "agent_runs", "consent_records",
        "documents", "tasks", "activities", "deal_line_items",
        "deal_contact_roles", "deals", "deal_stages", "products",
        "contacts", "accounts", "user_calendar_integrations", "users", "teams",
    ]
    for table in tables:
        conn.execute(sa.text(f"DROP TABLE IF EXISTS {table} CASCADE"))

    enum_types = [
        "user_role", "calendar_provider_enum", "contact_stage", "activity_type",
        "task_priority", "agent_run_status", "agent_task_status",
        "approval_action_type", "approval_status", "compliance_result",
        "deal_contact_role", "consent_type", "consent_action",
        "custom_field_entity_type", "custom_field_type",
    ]
    for t in enum_types:
        conn.execute(sa.text(f"DROP TYPE IF EXISTS {t} CASCADE"))
