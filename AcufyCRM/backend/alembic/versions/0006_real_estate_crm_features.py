"""Real-estate CRM features: pre-approval, referral source, commission, transaction checklist,
agent_type on users, and updated pipeline stages.

Revision ID: 0006
Revises: 0005
"""
from __future__ import annotations
from typing import Sequence, Union
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from alembic import op

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# ── Real estate pipeline stages (replaces generic B2B stages) ────────────────
RE_STAGES = [
    ("Lead",            1,  10,  False, False, "#94a3b8"),
    ("Pre-Qualified",   2,  20,  False, False, "#f59e0b"),
    ("Active Search",   3,  35,  False, False, "#3b82f6"),
    ("Offer Made",      4,  50,  False, False, "#8b5cf6"),
    ("Under Contract",  5,  65,  False, False, "#ec4899"),
    ("Inspection",      6,  75,  False, False, "#f97316"),
    ("Financing",       7,  85,  False, False, "#06b6d4"),
    ("Clear to Close",  8,  95,  False, False, "#10b981"),
    ("Closed Won",      9, 100,  True,  False, "#22c55e"),
    ("Closed Lost",    10,   0,  False, True,  "#ef4444"),
]

# 50 checklist tasks organised by stage name
CHECKLIST_TEMPLATES: list[tuple[str, str, int, bool]] = [
    # (stage_name, task_name, order, is_required)
    ("Lead", "Verify contact info and preferred communication method", 1, True),
    ("Lead", "Confirm budget range and buying timeline", 2, True),

    ("Pre-Qualified", "Collect financial overview (income, savings, debt)", 1, True),
    ("Pre-Qualified", "Refer to lender or confirm pre-approval in progress", 2, True),
    ("Pre-Qualified", "Document must-have vs nice-to-have property features", 3, False),
    ("Pre-Qualified", "Set up MLS property search alerts for client", 4, False),
    ("Pre-Qualified", "Explain buyer agency agreement", 5, True),

    ("Active Search", "Send first curated property match report", 1, True),
    ("Active Search", "Book first showing appointment", 2, True),
    ("Active Search", "Follow up within 24 h after each showing", 3, True),
    ("Active Search", "Narrow selection to top 2-3 properties with client", 4, False),
    ("Active Search", "Verify HOA fees and restrictions on shortlisted homes", 5, False),
    ("Active Search", "Confirm flood zone and insurance estimates", 6, False),

    ("Offer Made", "Run comparative market analysis (CMA)", 1, True),
    ("Offer Made", "Discuss offer strategy — price, terms, contingencies", 2, True),
    ("Offer Made", "Draft purchase agreement with client", 3, True),
    ("Offer Made", "Submit offer to listing agent", 4, True),
    ("Offer Made", "Negotiate counter-offers", 5, False),
    ("Offer Made", "Confirm earnest money amount and due date", 6, True),
    ("Offer Made", "Attach pre-approval letter to offer", 7, True),

    ("Under Contract", "Collect fully executed purchase agreement", 1, True),
    ("Under Contract", "Submit earnest money deposit", 2, True),
    ("Under Contract", "Order title search", 3, True),
    ("Under Contract", "Notify lender — begin formal loan application", 4, True),
    ("Under Contract", "Schedule home inspection within option period", 5, True),
    ("Under Contract", "Review seller property disclosures", 6, True),
    ("Under Contract", "Request HOA documents if applicable", 7, False),
    ("Under Contract", "Set all contingency deadlines in calendar", 8, True),

    ("Inspection", "Attend inspection or review report with client", 1, True),
    ("Inspection", "Negotiate repair credits or seller repairs", 2, False),
    ("Inspection", "Confirm repair resolution in writing", 3, True),
    ("Inspection", "Order termite/pest inspection if needed", 4, False),
    ("Inspection", "Review survey for encroachments", 5, False),
    ("Inspection", "Confirm homeowners insurance quote obtained", 6, True),
    ("Inspection", "Remove or waive inspection contingency in writing", 7, True),

    ("Financing", "Confirm appraisal ordered by lender", 1, True),
    ("Financing", "Review appraisal report with client", 2, True),
    ("Financing", "Resolve appraisal gap if below purchase price", 3, False),
    ("Financing", "Ensure all lender conditions and docs submitted", 4, True),
    ("Financing", "Confirm formal loan approval — clear to close", 5, True),
    ("Financing", "Review title commitment for issues", 6, True),
    ("Financing", "Remove financing contingency in writing", 7, True),

    ("Clear to Close", "Schedule final walkthrough 24-48 h before closing", 1, True),
    ("Clear to Close", "Confirm closing date, time, and location with all parties", 2, True),
    ("Clear to Close", "Review Closing Disclosure with client", 3, True),
    ("Clear to Close", "Verify wire instructions by phone — fraud prevention", 4, True),
    ("Clear to Close", "Remind buyer to bring cashier's check or confirm wire sent", 5, True),
    ("Clear to Close", "Confirm key and access handoff arrangements", 6, True),

    ("Closed Won", "Attend closing and confirm all documents signed", 1, True),
    ("Closed Won", "Confirm recording with title company", 2, True),
    ("Closed Won", "Deliver keys and garage openers to buyer", 3, True),
    ("Closed Won", "Send personalised thank-you note and request review", 4, True),
    ("Closed Won", "File commission disbursement authorisation", 5, True),
]


def upgrade() -> None:
    conn = op.get_bind()

    # ── 1. New enums ──────────────────────────────────────────────────────────
    conn.execute(sa.text(
        "CREATE TYPE pre_approval_status AS ENUM "
        "('not_started','in_progress','approved','denied') "
        "-- skip if exists"
    ) if False else sa.text(
        "DO $$ BEGIN "
        "  CREATE TYPE pre_approval_status AS ENUM ('not_started','in_progress','approved','denied'); "
        "EXCEPTION WHEN duplicate_object THEN NULL; "
        "END $$;"
    ))
    conn.execute(sa.text(
        "DO $$ BEGIN "
        "  CREATE TYPE agent_type AS ENUM ('freelance','team_agent','broker_admin'); "
        "EXCEPTION WHEN duplicate_object THEN NULL; "
        "END $$;"
    ))

    # ── 2. Contact new columns ────────────────────────────────────────────────
    op.add_column("contacts",
        sa.Column("pre_approval_status",
                  sa.Enum("not_started", "in_progress", "approved", "denied",
                          name="pre_approval_status", create_type=False),
                  nullable=True),
        schema="crm",
    )
    op.add_column("contacts",
        sa.Column("pre_approval_amount", sa.Numeric(18, 2), nullable=True),
        schema="crm",
    )
    op.add_column("contacts",
        sa.Column("pre_approval_expiry", sa.Date(), nullable=True),
        schema="crm",
    )
    op.add_column("contacts",
        sa.Column("referral_source", sa.String(255), nullable=True),
        schema="crm",
    )

    # ── 3. Deal new columns ───────────────────────────────────────────────────
    op.add_column("deals",
        sa.Column("commission_rate", sa.Numeric(5, 4), nullable=False,
                  server_default="0.0250"),
        schema="crm",
    )
    op.add_column("deals",
        sa.Column("commission_amount", sa.Numeric(18, 2), nullable=True),
        schema="crm",
    )

    # ── 4. User agent_type column ─────────────────────────────────────────────
    op.add_column("users",
        sa.Column("agent_type",
                  sa.Enum("freelance", "team_agent", "broker_admin",
                          name="agent_type", create_type=False),
                  nullable=True),
        schema="crm",
    )

    # ── 5. deal_checklist_items table ─────────────────────────────────────────
    op.create_table(
        "deal_checklist_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("team_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("crm.teams.id", ondelete="CASCADE"), nullable=False),
        sa.Column("deal_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("crm.deals.id", ondelete="CASCADE"), nullable=False),
        sa.Column("stage_name", sa.String(100), nullable=False),
        sa.Column("task_name", sa.String(255), nullable=False),
        sa.Column("task_order", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_by_id", postgresql.UUID(as_uuid=True),
                  sa.ForeignKey("crm.users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
        schema="crm",
    )
    op.create_index("ix_checklist_deal_id", "deal_checklist_items", ["deal_id"], schema="crm")
    op.create_index("ix_checklist_stage",   "deal_checklist_items", ["stage_name"], schema="crm")

    # ── 6. Replace B2B deal stages with RE transaction stages ─────────────────
    # Step 6a: Insert new RE stages first (so deals can be remapped)
    conn.execute(sa.text("""
        INSERT INTO crm.deal_stages
            (id, team_id, name, position, probability, is_won, is_lost, color, created_at, updated_at)
        SELECT
            gen_random_uuid(), t.id,
            'Lead', 1, 10, false, false, '#94a3b8', now(), now()
        FROM crm.teams t
        WHERE NOT EXISTS (
            SELECT 1 FROM crm.deal_stages ds
            WHERE ds.team_id = t.id AND ds.name = 'Lead' AND ds.deleted_at IS NULL
        )
    """))

    # Step 6b: Point all existing deals to the new 'Lead' stage for their team
    conn.execute(sa.text("""
        UPDATE crm.deals d
        SET stage_id = (
            SELECT ds.id FROM crm.deal_stages ds
            WHERE ds.team_id = d.team_id AND ds.name = 'Lead' AND ds.deleted_at IS NULL
            LIMIT 1
        )
        WHERE EXISTS (
            SELECT 1 FROM crm.deal_stages old_ds
            WHERE old_ds.id = d.stage_id
            AND old_ds.name IN (
                'Prospecting','Qualification','Proposal','Negotiation',
                'New','Qualifying','Qualified'
            )
        )
    """))

    # Step 6c: Soft-delete old generic stages (keep won/lost for now — will replace below)
    conn.execute(sa.text("""
        UPDATE crm.deal_stages
        SET deleted_at = now()
        WHERE name IN (
            'Prospecting','Qualification','Proposal','Negotiation',
            'New','Qualifying','Qualified'
        )
        AND deleted_at IS NULL
    """))

    # Step 6d: Insert remaining RE stages for every team (literal SQL — no params to avoid psycopg3 type ambiguity)
    for (name, pos, prob, is_won, is_lost, color) in RE_STAGES:
        if name == "Lead":
            continue  # already inserted above
        # Escape single quotes in name just in case
        safe_name = name.replace("'", "''")
        safe_color = color.replace("'", "''")
        conn.execute(sa.text(f"""
            INSERT INTO crm.deal_stages
                (id, team_id, name, position, probability, is_won, is_lost, color,
                 created_at, updated_at)
            SELECT
                gen_random_uuid(), t.id,
                '{safe_name}', {pos}, {prob}, {str(is_won).lower()}, {str(is_lost).lower()}, '{safe_color}',
                now(), now()
            FROM crm.teams t
            WHERE NOT EXISTS (
                SELECT 1 FROM crm.deal_stages ds
                WHERE ds.team_id = t.id AND ds.name = '{safe_name}' AND ds.deleted_at IS NULL
            )
        """))

    # Step 6e: Remap deals in old Closed Won/Lost to new ones, then soft-delete old
    conn.execute(sa.text("""
        UPDATE crm.deals d
        SET stage_id = (
            SELECT ds.id FROM crm.deal_stages ds
            WHERE ds.team_id = d.team_id AND ds.name = 'Closed Won' AND ds.deleted_at IS NULL
            ORDER BY ds.created_at DESC LIMIT 1
        )
        WHERE EXISTS (
            SELECT 1 FROM crm.deal_stages old_ds
            WHERE old_ds.id = d.stage_id AND old_ds.name IN ('Won','Closed Won','Closed')
        )
    """))
    conn.execute(sa.text("""
        UPDATE crm.deals d
        SET stage_id = (
            SELECT ds.id FROM crm.deal_stages ds
            WHERE ds.team_id = d.team_id AND ds.name = 'Closed Lost' AND ds.deleted_at IS NULL
            ORDER BY ds.created_at DESC LIMIT 1
        )
        WHERE EXISTS (
            SELECT 1 FROM crm.deal_stages old_ds
            WHERE old_ds.id = d.stage_id AND old_ds.name IN ('Lost','Closed Lost')
        )
    """))
    conn.execute(sa.text("""
        UPDATE crm.deal_stages
        SET deleted_at = now()
        WHERE name IN ('Won','Lost','Closed Won','Closed Lost')
        AND deleted_at IS NULL
        AND id NOT IN (
            SELECT stage_id FROM crm.deals WHERE stage_id IS NOT NULL
        )
    """))


def downgrade() -> None:
    conn = op.get_bind()

    op.drop_index("ix_checklist_stage",   table_name="deal_checklist_items", schema="crm")
    op.drop_index("ix_checklist_deal_id", table_name="deal_checklist_items", schema="crm")
    op.drop_table("deal_checklist_items", schema="crm")

    op.drop_column("users",    "agent_type",         schema="crm")
    op.drop_column("deals",    "commission_amount",   schema="crm")
    op.drop_column("deals",    "commission_rate",     schema="crm")
    op.drop_column("contacts", "referral_source",     schema="crm")
    op.drop_column("contacts", "pre_approval_expiry", schema="crm")
    op.drop_column("contacts", "pre_approval_amount", schema="crm")
    op.drop_column("contacts", "pre_approval_status", schema="crm")
    op.drop_column("users",    "agent_type",         schema="crm")

    conn.execute(sa.text("DROP TYPE IF EXISTS agent_type;"))
    conn.execute(sa.text("DROP TYPE IF EXISTS pre_approval_status;"))
