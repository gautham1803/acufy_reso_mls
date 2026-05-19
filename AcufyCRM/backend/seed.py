"""Demo data seeder — populates the DB with realistic CRM seed data.

Run:  python seed.py                  (idempotent via ON CONFLICT DO NOTHING)
      python seed.py --wipe            (DROP and re-seed, dev-only safety guard)

All UUIDs are stable so repeated runs are idempotent.
Auth0 subs are stubs — real Auth0 users must be created separately.
"""
from __future__ import annotations

import asyncio
import sys
import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import structlog

from app.core.db import AsyncSessionLocal
from app.core.logging import configure_logging

logger: structlog.BoundLogger = structlog.get_logger(__name__)

# ── Stable seed IDs ────────────────────────────────────────────────────────────
TEAM_ID         = uuid.UUID("00000000-0000-0000-0000-000000000001")
USER_ADMIN_ID   = uuid.UUID("00000000-0000-0000-0001-000000000001")
USER_MANAGER_ID = uuid.UUID("00000000-0000-0000-0001-000000000002")
USER_REP_ID     = uuid.UUID("00000000-0000-0000-0001-000000000003")

# Pipeline stage IDs
STAGE_PROSPECT_ID = uuid.UUID("00000000-0000-0000-0002-000000000001")
STAGE_QUALIFY_ID  = uuid.UUID("00000000-0000-0000-0002-000000000002")
STAGE_DEMO_ID     = uuid.UUID("00000000-0000-0000-0002-000000000003")
STAGE_PROPOSAL_ID = uuid.UUID("00000000-0000-0000-0002-000000000004")
STAGE_NEGOTIATE_ID= uuid.UUID("00000000-0000-0000-0002-000000000005")
STAGE_WON_ID      = uuid.UUID("00000000-0000-0000-0002-000000000006")
STAGE_LOST_ID     = uuid.UUID("00000000-0000-0000-0002-000000000007")

# Account IDs
ACC_IDS = [uuid.UUID(f"00000000-0000-0000-0003-{i:012d}") for i in range(1, 6)]

# Contact IDs (20)
CTX_IDS = [uuid.UUID(f"00000000-0000-0000-0004-{i:012d}") for i in range(1, 21)]

# Product IDs (10)
PROD_IDS = [uuid.UUID(f"00000000-0000-0000-0005-{i:012d}") for i in range(1, 11)]

# Deal IDs (12)
DEAL_IDS = [uuid.UUID(f"00000000-0000-0000-0006-{i:012d}") for i in range(1, 13)]

now = datetime.now(UTC)
td = timedelta


def _q(query: str, params: dict | None = None):
    from sqlalchemy import text
    return text(query), params or {}


# ── Helpers ────────────────────────────────────────────────────────────────────
def isodate(d: date) -> str:
    return d.isoformat()


async def exec_many(session, rows: list[tuple]) -> None:
    from sqlalchemy import text
    for (query, params) in rows:
        await session.execute(text(query), params)


# ── Seed fixtures ──────────────────────────────────────────────────────────────

async def seed_team(session) -> None:
    await session.execute(*_q(
        """
        INSERT INTO teams (id, name, timezone, default_currency,
                           company_signature_block, active_rule_packs,
                           pipeline_stages, created_at, updated_at)
        VALUES (:id, :name, :tz, :cur, :sig, ARRAY['universal','gdpr']::text[],
                '[]'::jsonb, NOW(), NOW())
        ON CONFLICT DO NOTHING
        """,
        {
            "id": str(TEAM_ID),
            "name": "Acufy Demo Team",
            "tz": "America/Chicago",
            "cur": "USD",
            "sig": "Acufy CRM | demo@acufy.local | +1-800-ACUFY",
        },
    ))


async def seed_users(session) -> None:
    rows = [
        (str(USER_ADMIN_ID),   "auth0|stub-admin",   "admin@acufy.local",   "Alex Admin",   "admin"),
        (str(USER_MANAGER_ID), "auth0|stub-manager", "mgr@acufy.local",     "Morgan Manager","manager"),
        (str(USER_REP_ID),     "auth0|stub-rep",     "rep@acufy.local",     "Riley Rep",    "rep"),
    ]
    for uid, sub, email, name, role in rows:
        await session.execute(*_q(
            """
            INSERT INTO users (id, team_id, auth0_sub, email, full_name, role, is_active, created_at, updated_at)
            VALUES (:id, :team_id, :sub, :email, :name, :role::user_role, true, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": uid, "team_id": str(TEAM_ID), "sub": sub,
             "email": email, "name": name, "role": role},
        ))


async def seed_pipeline_stages(session) -> None:
    stages = [
        (STAGE_PROSPECT_ID, "Prospecting",  1, 10,  False, False, "#94a3b8"),
        (STAGE_QUALIFY_ID,  "Qualification",2, 25,  False, False, "#60a5fa"),
        (STAGE_DEMO_ID,     "Demo",         3, 40,  False, False, "#a78bfa"),
        (STAGE_PROPOSAL_ID, "Proposal",     4, 60,  False, False, "#f59e0b"),
        (STAGE_NEGOTIATE_ID,"Negotiation",  5, 75,  False, False, "#fb923c"),
        (STAGE_WON_ID,      "Closed Won",   6, 100, True,  False, "#22c55e"),
        (STAGE_LOST_ID,     "Closed Lost",  7, 0,   False, True,  "#ef4444"),
    ]
    for sid, name, pos, prob, is_won, is_lost, color in stages:
        await session.execute(*_q(
            """
            INSERT INTO deal_stages (id, team_id, name, position, probability,
                                     is_won, is_lost, color, created_at, updated_at)
            VALUES (:id, :team_id, :name, :pos, :prob,
                    :is_won, :is_lost, :color, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(sid), "team_id": str(TEAM_ID), "name": name, "pos": pos,
             "prob": prob, "is_won": is_won, "is_lost": is_lost, "color": color},
        ))


async def seed_accounts(session) -> None:
    data = [
        (ACC_IDS[0], "Acme Corporation",     "acme.com",      "Technology",        850,   12_000_000),
        (ACC_IDS[1], "Globex Industries",     "globex.io",     "Manufacturing",     2200,  85_000_000),
        (ACC_IDS[2], "Initech Financial",     "initech.com",   "Financial Services",350,   22_000_000),
        (ACC_IDS[3], "Umbrella Biotech",      "umbrella.bio",  "Life Sciences",     520,   41_000_000),
        (ACC_IDS[4], "Soylent Logistics",     "soylent.co",    "Logistics",         180,    8_500_000),
    ]
    for aid, name, domain, industry, size, revenue in data:
        await session.execute(*_q(
            """
            INSERT INTO accounts (id, team_id, name, domain, industry, size,
                                  annual_revenue, owner_user_id, custom_fields,
                                  created_at, updated_at)
            VALUES (:id, :team_id, :name, :domain, :industry, :size,
                    :revenue, :owner, '{}'::jsonb, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(aid), "team_id": str(TEAM_ID), "name": name,
             "domain": domain, "industry": industry, "size": size,
             "revenue": str(revenue), "owner": str(USER_REP_ID)},
        ))


async def seed_contacts(session) -> None:
    # 20 contacts: first 15 linked to accounts, last 5 standalone (B2C)
    data = [
        # account-linked
        (CTX_IDS[0],  "Alice",   "Nguyen",     "alice@acme.com",           "+15550001",  "VP Sales",          "customer", ACC_IDS[0], True,  True),
        (CTX_IDS[1],  "Brian",   "Kowalski",   "brian@acme.com",           "+15550002",  "IT Director",       "prospect", ACC_IDS[0], True,  True),
        (CTX_IDS[2],  "Carla",   "Reyes",      "carla@globex.io",          "+15550003",  "CTO",               "customer", ACC_IDS[1], True,  True),
        (CTX_IDS[3],  "Derek",   "Washington", "derek@globex.io",          "+15550004",  "Procurement Mgr",   "prospect", ACC_IDS[1], False, True),
        (CTX_IDS[4],  "Elena",   "Petrov",     "elena@initech.com",        "+15550005",  "CFO",               "customer", ACC_IDS[2], True,  True),
        (CTX_IDS[5],  "Frank",   "Okonkwo",    "frank@initech.com",        "+15550006",  "Operations Lead",   "lead",     ACC_IDS[2], False, False),
        (CTX_IDS[6],  "Grace",   "Chen",       "grace@umbrella.bio",       "+15550007",  "Head of R&D",       "prospect", ACC_IDS[3], True,  True),
        (CTX_IDS[7],  "Hector",  "Morales",    "hector@umbrella.bio",      "+15550008",  "Lab Manager",       "lead",     ACC_IDS[3], False, True),
        (CTX_IDS[8],  "Iris",    "Tanaka",     "iris@soylent.co",          "+15550009",  "CEO",               "customer", ACC_IDS[4], True,  True),
        (CTX_IDS[9],  "James",   "Patel",      "james@soylent.co",         "+15550010",  "Fleet Coordinator", "prospect", ACC_IDS[4], False, True),
        (CTX_IDS[10], "Karen",   "Osei",       "karen@acme.com",           "+15550011",  "Legal Counsel",     "lead",     ACC_IDS[0], False, False),
        (CTX_IDS[11], "Leo",     "Zimmermann", "leo@globex.io",            "+15550012",  "Safety Officer",    "lead",     ACC_IDS[1], False, False),
        (CTX_IDS[12], "Maya",    "Fernandez",  "maya@initech.com",         "+15550013",  "BI Analyst",        "prospect", ACC_IDS[2], True,  True),
        (CTX_IDS[13], "Nate",    "Li",         "nate@umbrella.bio",        "+15550014",  "Regulatory Affairs","lead",     ACC_IDS[3], False, False),
        (CTX_IDS[14], "Olivia",  "Johansson",  "olivia@soylent.co",        "+15550015",  "Finance Manager",   "prospect", ACC_IDS[4], True,  True),
        # standalone B2C
        (CTX_IDS[15], "Paul",    "Bishop",     "paul.bishop@gmail.com",    "+15550016",  None,                "lead",     None, False, False),
        (CTX_IDS[16], "Quinn",   "Hartley",    "quinn.hartley@outlook.com","+15550017",  None,                "lead",     None, False, True),
        (CTX_IDS[17], "Rachel",  "Adeyemi",    "rachel.adeyemi@icloud.com","+15550018",  None,                "prospect", None, True,  True),
        (CTX_IDS[18], "Sam",     "Cruz",       "sam.cruz@yahoo.com",       "+15550019",  None,                "lead",     None, False, False),
        (CTX_IDS[19], "Tina",    "Muller",     "tina.muller@proton.me",    "+15550020",  None,                "customer", None, True,  True),
    ]
    for (cid, fn, ln, email, phone, title, stage, acc_id, con_sms, con_email) in data:
        await session.execute(*_q(
            """
            INSERT INTO contacts (id, team_id, account_id, first_name, last_name,
                                  email, phone, title, stage,
                                  consent_sms, consent_email,
                                  owner_user_id, custom_fields, created_at, updated_at)
            VALUES (:id, :team_id, :acc_id, :fn, :ln,
                    :email, :phone, :title, :stage::contact_stage,
                    :con_sms, :con_email,
                    :owner, '{}'::jsonb, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(cid), "team_id": str(TEAM_ID),
             "acc_id": str(acc_id) if acc_id else None,
             "fn": fn, "ln": ln, "email": email, "phone": phone,
             "title": title, "stage": stage,
             "con_sms": con_sms, "con_email": con_email,
             "owner": str(USER_REP_ID)},
        ))


async def seed_products(session) -> None:
    data = [
        (PROD_IDS[0], "CRM Starter",         "CRM-STR-001",  4_900),
        (PROD_IDS[1], "CRM Professional",    "CRM-PRO-001", 14_900),
        (PROD_IDS[2], "CRM Enterprise",      "CRM-ENT-001", 39_900),
        (PROD_IDS[3], "AI Agent Add-on",     "AI-AGT-001",   9_500),
        (PROD_IDS[4], "Compliance Pack (GDPR)","COMP-GDR-001", 3_500),
        (PROD_IDS[5], "Compliance Pack (HIPAA)","COMP-HIP-001",4_200),
        (PROD_IDS[6], "Data Migration",      "SVC-MIG-001", 12_000),
        (PROD_IDS[7], "Onboarding Bundle",   "SVC-ONB-001",  6_000),
        (PROD_IDS[8], "Support SLA Bronze",  "SUP-BRZ-001",  1_200),
        (PROD_IDS[9], "Support SLA Gold",    "SUP-GLD-001",  4_800),
    ]
    for pid, name, sku, price in data:
        await session.execute(*_q(
            """
            INSERT INTO products (id, team_id, name, sku, price, currency,
                                  is_active, custom_fields, created_at, updated_at)
            VALUES (:id, :team_id, :name, :sku, :price, 'USD',
                    true, '{}'::jsonb, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(pid), "team_id": str(TEAM_ID),
             "name": name, "sku": sku, "price": str(price)},
        ))


async def seed_deals(session) -> None:
    # Mix of all pipeline stages, including one won + one lost
    data = [
        # id,         name,                              amount,   stage_id,           contact_id,   account_id,   owner
        (DEAL_IDS[0],  "Acme Enterprise Expansion",       48_000,  STAGE_NEGOTIATE_ID,  CTX_IDS[0],   ACC_IDS[0],  USER_REP_ID),
        (DEAL_IDS[1],  "Globex Platform Migration",       82_500,  STAGE_PROPOSAL_ID,   CTX_IDS[2],   ACC_IDS[1],  USER_REP_ID),
        (DEAL_IDS[2],  "Initech Compliance Suite",        22_400,  STAGE_DEMO_ID,       CTX_IDS[4],   ACC_IDS[2],  USER_REP_ID),
        (DEAL_IDS[3],  "Umbrella AI Agent Pilot",         18_000,  STAGE_QUALIFY_ID,    CTX_IDS[6],   ACC_IDS[3],  USER_MANAGER_ID),
        (DEAL_IDS[4],  "Soylent Starter",                  9_800,  STAGE_PROSPECT_ID,   CTX_IDS[8],   ACC_IDS[4],  USER_REP_ID),
        (DEAL_IDS[5],  "Acme Support Gold Renewal",        4_800,  STAGE_WON_ID,        CTX_IDS[1],   ACC_IDS[0],  USER_MANAGER_ID),
        (DEAL_IDS[6],  "Globex HIPAA Compliance",          4_200,  STAGE_LOST_ID,       CTX_IDS[3],   ACC_IDS[1],  USER_REP_ID),
        (DEAL_IDS[7],  "Initech Data Migration",          12_000,  STAGE_QUALIFY_ID,    CTX_IDS[12],  ACC_IDS[2],  USER_REP_ID),
        (DEAL_IDS[8],  "Umbrella Enterprise License",     39_900,  STAGE_DEMO_ID,       CTX_IDS[7],   ACC_IDS[3],  USER_MANAGER_ID),
        (DEAL_IDS[9],  "Rachel B2C Starter",               4_900,  STAGE_PROSPECT_ID,   CTX_IDS[17],  None,        USER_REP_ID),
        (DEAL_IDS[10], "Tina Professional Upgrade",       14_900,  STAGE_NEGOTIATE_ID,  CTX_IDS[19],  None,        USER_REP_ID),
        (DEAL_IDS[11], "Soylent Fleet Analytics",         27_000,  STAGE_PROPOSAL_ID,   CTX_IDS[9],   ACC_IDS[4],  USER_MANAGER_ID),
    ]
    for (did, name, amount, stage_id, contact_id, account_id, owner_id) in data:
        await session.execute(*_q(
            """
            INSERT INTO deals (id, team_id, name, amount, currency, stage_id,
                               contact_id, account_id, owner_user_id,
                               custom_fields, created_at, updated_at)
            VALUES (:id, :team_id, :name, :amount, 'USD', :stage_id,
                    :contact_id, :account_id, :owner,
                    '{}'::jsonb, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(did), "team_id": str(TEAM_ID), "name": name,
             "amount": str(amount), "stage_id": str(stage_id),
             "contact_id": str(contact_id) if contact_id else None,
             "account_id": str(account_id) if account_id else None,
             "owner": str(owner_id)},
        ))

    # Line items for first deal
    for i, (prod_id, qty, price) in enumerate([
        (PROD_IDS[2], 1, 39_900),  # Enterprise
        (PROD_IDS[3], 1,  9_500),  # AI Agent
        (PROD_IDS[9], 1,  4_800),  # Support Gold
    ]):
        li_id = uuid.UUID(f"00000000-0000-0000-0007-{i+1:012d}")
        total = qty * price
        await session.execute(*_q(
            """
            INSERT INTO deal_line_items (id, team_id, deal_id, product_id,
                                         quantity, unit_price, discount_pct, total,
                                         created_at, updated_at)
            VALUES (:id, :team_id, :deal_id, :prod_id,
                    :qty, :price, 0, :total, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(li_id), "team_id": str(TEAM_ID),
             "deal_id": str(DEAL_IDS[0]), "prod_id": str(prod_id),
             "qty": str(qty), "price": str(price), "total": str(total)},
        ))


async def seed_activities(session) -> None:
    acts = [
        (uuid.UUID(f"00000000-0000-0000-0008-{i+1:012d}"), atype, contact_id, deal_id, subject, body)
        for i, (atype, contact_id, deal_id, subject, body) in enumerate([
            ("call",  CTX_IDS[0],  DEAL_IDS[0], "Discovery call Q2",         "Discussed expansion needs. Budget confirmed."),
            ("email", CTX_IDS[2],  DEAL_IDS[1], "Proposal sent",              "Sent 3-year migration roadmap proposal."),
            ("sms",   CTX_IDS[4],  DEAL_IDS[2], "Demo reminder",              None),
            ("meeting", CTX_IDS[6], DEAL_IDS[3],"AI pilot kickoff",           "30-min intro meeting with Umbrella R&D team."),
            ("note",  CTX_IDS[8],  DEAL_IDS[4], "Initial outreach note",      "Soylent interested in starter; budget Q3."),
            ("call",  CTX_IDS[1],  DEAL_IDS[5], "Renewal call — closed won",  "Alice confirmed PO. DocuSign sent."),
            ("email", CTX_IDS[3],  DEAL_IDS[6], "HIPAA deal — lost",          "Competitor won on price."),
            ("meeting",CTX_IDS[12],DEAL_IDS[7], "Migration scope workshop",   "3-hour workshop with Initech IT team."),
            ("call",  CTX_IDS[7],  DEAL_IDS[8], "Enterprise demo follow-up",  "Strong interest; procurement in loop."),
            ("email", CTX_IDS[17], DEAL_IDS[9], "B2C welcome email",          "Sent onboarding guide to Rachel."),
            ("note",  CTX_IDS[19], DEAL_IDS[10],"Upgrade negotiation note",   "Tina wants GDPR pack bundled."),
            ("meeting",CTX_IDS[9], DEAL_IDS[11],"Fleet analytics requirements","Documented 12 data pipeline requirements."),
            ("sms",   CTX_IDS[0],  DEAL_IDS[0], "Contract reminder SMS",      None),
            ("document_sent", CTX_IDS[4], DEAL_IDS[2], "Compliance doc sent", "Sent GDPR assessment template."),
            ("task",  CTX_IDS[6],  DEAL_IDS[3], "Follow up on pilot results", "Scheduled check-in for next week."),
        ])
    ]
    for (aid, atype, contact_id, deal_id, subject, body) in acts:
        await session.execute(*_q(
            """
            INSERT INTO activities (id, team_id, type, contact_id, deal_id, user_id,
                                    subject, body, occurred_at, metadata,
                                    created_at, updated_at)
            VALUES (:id, :team_id, :type::activity_type, :contact_id, :deal_id,
                    :user_id, :subject, :body, NOW() - interval '7 days' * random(),
                    '{}'::jsonb, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(aid), "team_id": str(TEAM_ID),
             "type": atype, "contact_id": str(contact_id), "deal_id": str(deal_id),
             "user_id": str(USER_REP_ID), "subject": subject, "body": body},
        ))


async def seed_tasks(session) -> None:
    tasks = [
        ("Follow up with Alice on contract",         CTX_IDS[0],  DEAL_IDS[0],  "high",   now + td(days=2)),
        ("Send Globex revised proposal",              CTX_IDS[2],  DEAL_IDS[1],  "high",   now + td(days=3)),
        ("Schedule Initech compliance demo",          CTX_IDS[4],  DEAL_IDS[2],  "medium", now + td(days=5)),
        ("Prep Umbrella AI pilot environment",        CTX_IDS[6],  DEAL_IDS[3],  "medium", now + td(days=7)),
        ("Check Soylent budget approval status",      CTX_IDS[8],  DEAL_IDS[4],  "low",    now + td(days=10)),
    ]
    for i, (title, contact_id, deal_id, priority, due_at) in enumerate(tasks):
        tid = uuid.UUID(f"00000000-0000-0000-0009-{i+1:012d}")
        await session.execute(*_q(
            """
            INSERT INTO tasks (id, team_id, title, contact_id, deal_id,
                               assigned_to, created_by, priority, due_at,
                               created_at, updated_at)
            VALUES (:id, :team_id, :title, :contact_id, :deal_id,
                    :assigned_to, :created_by, :priority::task_priority, :due_at,
                    NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(tid), "team_id": str(TEAM_ID), "title": title,
             "contact_id": str(contact_id), "deal_id": str(deal_id),
             "assigned_to": str(USER_REP_ID), "created_by": str(USER_MANAGER_ID),
             "priority": priority, "due_at": due_at.isoformat()},
        ))


async def seed_consent_records(session) -> None:
    consented = [
        (CTX_IDS[0],  "sms",   "grant", "web_form"),
        (CTX_IDS[0],  "email", "grant", "web_form"),
        (CTX_IDS[2],  "sms",   "grant", "api"),
        (CTX_IDS[2],  "email", "grant", "api"),
        (CTX_IDS[4],  "email", "grant", "import"),
        (CTX_IDS[17], "email", "grant", "web_form"),
        (CTX_IDS[17], "sms",   "grant", "web_form"),
        (CTX_IDS[19], "sms",   "grant", "crm_ui"),
        (CTX_IDS[19], "email", "grant", "crm_ui"),
        (CTX_IDS[19], "gdpr",  "grant", "gdpr_banner"),
        # One revocation
        (CTX_IDS[11], "sms",   "revoke","unsubscribe_link"),
    ]
    for i, (cid, ctype, action, source) in enumerate(consented):
        rid = uuid.UUID(f"00000000-0000-0000-0010-{i+1:012d}")
        await session.execute(*_q(
            """
            INSERT INTO consent_records (id, team_id, contact_id, type, action,
                                         source, created_at)
            VALUES (:id, :team_id, :contact_id, :type::consent_type,
                    :action::consent_action, :source, NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(rid), "team_id": str(TEAM_ID),
             "contact_id": str(cid), "type": ctype,
             "action": action, "source": source},
        ))


async def seed_custom_fields(session) -> None:
    fields = [
        ("contact", "NPS Score",        "number"),
        ("contact", "Preferred Channel","select"),
        ("deal",    "Competitor",        "text"),
        ("deal",    "Close Probability Override", "number"),
        ("account", "Account Tier",     "select"),
    ]
    for i, (entity, name, ftype) in enumerate(fields):
        fid = uuid.UUID(f"00000000-0000-0000-0011-{i+1:012d}")
        await session.execute(*_q(
            """
            INSERT INTO custom_fields (id, team_id, entity_type, name, field_type,
                                        is_required, created_at, updated_at)
            VALUES (:id, :team_id, :entity::custom_field_entity_type, :name,
                    :ftype::custom_field_type, false, NOW(), NOW())
            ON CONFLICT DO NOTHING
            """,
            {"id": str(fid), "team_id": str(TEAM_ID),
             "entity": entity, "name": name, "ftype": ftype},
        ))


# ── Main ───────────────────────────────────────────────────────────────────────

async def seed(*, wipe: bool = False) -> None:
    """Run the seeder."""
    configure_logging()
    logger.info("seeder.start", wipe=wipe)

    async with AsyncSessionLocal() as session:
        if wipe:
            from sqlalchemy import text
            logger.warning("seeder.wipe", msg="Deleting all demo data")
            # Delete in reverse FK order
            for tbl in [
                "custom_fields", "consent_records", "tasks", "activities",
                "deal_line_items", "deal_contact_roles", "deals", "deal_stages",
                "products", "contacts", "accounts",
                "user_calendar_integrations", "users", "teams",
            ]:
                await session.execute(text(f"DELETE FROM {tbl} WHERE team_id = :tid"), {"tid": str(TEAM_ID)})
            await session.commit()

        await seed_team(session)
        await seed_users(session)
        await seed_pipeline_stages(session)
        await seed_accounts(session)
        await seed_contacts(session)
        await seed_products(session)
        await seed_deals(session)
        await seed_activities(session)
        await seed_tasks(session)
        await seed_consent_records(session)
        await seed_custom_fields(session)
        await session.commit()

    logger.info(
        "seeder.complete",
        team=str(TEAM_ID),
        accounts=5,
        contacts=20,
        products=10,
        deals=12,
        activities=15,
        tasks=5,
        consent_records=11,
        custom_fields=5,
    )


if __name__ == "__main__":
    asyncio.run(seed(wipe="--wipe" in sys.argv))
