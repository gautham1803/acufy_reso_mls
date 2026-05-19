"""Import/export service — CSV validation, async job queuing, streaming export."""
from __future__ import annotations

import csv
import io
import json
from typing import AsyncIterator
from uuid import UUID, uuid4

import structlog
from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.schemas.imports import (
    ExportFilters,
    FieldMapping,
    ImportJobOut,
    ImportStartRequest,
    ImportValidateRequest,
    ImportValidateResponse,
)

logger = structlog.get_logger(__name__)

SUPPORTED_ENTITY_TYPES = {"contact", "account", "deal"}

# Known column headers → field name suggestions
_COLUMN_HINTS: dict[str, dict[str, str]] = {
    "contact": {
        "first_name": "first_name",
        "last name": "last_name",
        "email": "email",
        "phone": "phone",
        "company": "company_name",
        "title": "job_title",
        "linkedin": "linkedin_url",
    },
    "account": {
        "company": "name",
        "name": "name",
        "website": "website",
        "industry": "industry",
        "employees": "employee_count",
        "revenue": "annual_revenue",
    },
    "deal": {
        "deal name": "name",
        "amount": "amount",
        "close date": "expected_close_date",
        "stage": "stage_name",
    },
}


def _suggest_mapping(headers: list[str], entity_type: str) -> list[FieldMapping]:
    hints = _COLUMN_HINTS.get(entity_type, {})
    mappings = []
    for h in headers:
        hn = h.strip().lower()
        target = hints.get(hn, None)
        mappings.append(FieldMapping(source_column=h, target_field=target))
    return mappings


async def validate_csv_simple(
    team_id: UUID,
    entity_type: str,
    file_contents: bytes,
) -> dict:
    """Simple CSV validation — returns column names and preview rows."""
    text = file_contents.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return {"columns": [], "row_count": 0, "preview_rows": [], "errors": ["CSV is empty"]}
    return {
        "columns": list(rows[0].keys()),
        "row_count": len(rows),
        "preview_rows": rows[:5],
        "errors": [],
    }


async def validate_csv(
    team_id: UUID,
    data: ImportValidateRequest,
    file_contents: bytes,
) -> ImportValidateResponse:
    if data.entity_type not in SUPPORTED_ENTITY_TYPES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            detail=f"Unsupported entity type: {data.entity_type}")
    text = file_contents.decode("utf-8-sig", errors="replace")
    reader = csv.reader(io.StringIO(text))
    try:
        headers = next(reader)
    except StopIteration:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="CSV is empty")

    row_count = sum(1 for _ in reader)
    if row_count > 100_000:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            detail="CSV exceeds maximum of 100,000 rows")

    suggested = _suggest_mapping(headers, data.entity_type)
    return ImportValidateResponse(
        headers=headers,
        row_count=row_count,
        suggested_mapping=suggested,
    )


async def start_import(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    redis: Redis,
    data: ImportStartRequest,
) -> ImportJobOut:
    job_id = str(uuid4())
    job_payload = {
        "job_id": job_id,
        "team_id": str(team_id),
        "user_id": str(user_id),
        "file_key": data.file_key,
        "mapping": [m.model_dump() for m in data.mapping],
        "entity_type": data.entity_type,
    }
    # Write initial status
    await redis.set(
        f"import:{job_id}:status",
        json.dumps({"status": "queued", "progress": 0, "processed": 0, "errors": []}),
        ex=86400,  # 24h TTL
    )
    # Enqueue arq job
    from arq.connections import ArqRedis, create_pool
    from app.core.config import settings

    arq_pool: ArqRedis = await create_pool(
        {"host": settings.redis_url.host or "redis",
         "port": settings.redis_url.port or 6379,
         "password": settings.redis_url.password}
    )
    await arq_pool.enqueue_job("process_csv_import", **job_payload)
    await arq_pool.aclose()

    return ImportJobOut(
        job_id=job_id,
        status="queued",
        entity_type=data.entity_type,
        progress=0,
    )


async def get_import_status(redis: Redis, job_id: str) -> ImportJobOut:
    raw = await redis.get(f"import:{job_id}:status")
    if raw is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Import job not found")
    data = json.loads(raw)
    return ImportJobOut(
        job_id=job_id,
        status=data.get("status", "unknown"),
        entity_type=data.get("entity_type", ""),
        progress=data.get("progress", 0),
        processed=data.get("processed"),
        error_count=data.get("error_count", 0),
        errors=data.get("errors", []),
    )


# ── Export ─────────────────────────────────────────────────────────────────────

async def export_contacts_csv(
    session: AsyncSession, team_id: UUID, filters: ExportFilters
) -> AsyncIterator[bytes]:
    from sqlalchemy import select
    from app.models.contact import Contact
    from app.models.account import Account

    # Left join accounts to include account name (company) when available
    stmt = (
        select(Contact, Account.name)
        .outerjoin(Account, Contact.account_id == Account.id)
        .where(Contact.team_id == team_id, Contact.deleted_at.is_(None))
    )
    if filters.owner_user_id:
        stmt = stmt.where(Contact.owner_user_id == filters.owner_user_id)
    rows = (await session.execute(stmt)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "first_name", "last_name", "email", "phone", "account_name",
                     "title", "type", "consent_sms", "consent_email", "created_at"])
    for contact, account_name in rows:
        writer.writerow([
            contact.id,
            contact.first_name,
            contact.last_name,
            contact.email,
            contact.phone,
            account_name or "",
            getattr(contact, "title", "") or "",
            contact.stage.value if getattr(contact, "stage", None) else "",
            getattr(contact, "consent_sms", False),
            getattr(contact, "consent_email", False),
            contact.created_at.isoformat(),
        ])
    yield output.getvalue().encode()


async def export_accounts_csv(
    session: AsyncSession, team_id: UUID, filters: ExportFilters
) -> AsyncIterator[bytes]:
    from app.models.account import Account
    from sqlalchemy import select
    stmt = select(Account).where(Account.team_id == team_id, Account.deleted_at.is_(None))
    rows = (await session.execute(stmt)).scalars().all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "name", "industry", "website", "phone", "annual_revenue",
                     "employee_count", "created_at"])
    for r in rows:
        writer.writerow([r.id, r.name, r.industry.value if r.industry else "",
                         r.website, r.phone, r.annual_revenue, r.employee_count,
                         r.created_at.isoformat()])
    yield output.getvalue().encode()


async def export_deals_csv(
    session: AsyncSession, team_id: UUID, filters: ExportFilters
) -> AsyncIterator[bytes]:
    from app.models.deal import Deal
    from sqlalchemy import select
    stmt = select(Deal).where(Deal.team_id == team_id, Deal.deleted_at.is_(None))
    rows = (await session.execute(stmt)).scalars().all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "name", "amount", "currency", "stage_id",
                     "expected_close_date", "probability", "created_at"])
    for r in rows:
        writer.writerow([r.id, r.name, r.amount, r.currency, r.stage_id,
                         r.expected_close_date, r.probability, r.created_at.isoformat()])
    yield output.getvalue().encode()


async def export_activities_csv(
    session: AsyncSession, team_id: UUID, filters: ExportFilters
) -> AsyncIterator[bytes]:
    from app.models.activity import Activity
    from sqlalchemy import select
    stmt = select(Activity).where(Activity.team_id == team_id, Activity.deleted_at.is_(None))
    rows = (await session.execute(stmt)).scalars().all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "type", "subject", "occurred_at",
                     "contact_id", "deal_id", "account_id", "created_at"])
    for r in rows:
        writer.writerow([r.id, r.type.value, r.subject, r.occurred_at,
                         r.contact_id, r.deal_id, r.account_id, r.created_at.isoformat()])
    yield output.getvalue().encode()


async def direct_import(
    session: AsyncSession,
    team_id: UUID,
    user_id: UUID,
    entity_type: str,
    file_contents: bytes,
) -> dict:
    """Directly parse CSV and insert rows synchronously."""
    # Normalize entity_type (frontend sends plural, e.g. "contacts")
    normalized = entity_type.rstrip("s") if entity_type.endswith("s") else entity_type
    if normalized not in SUPPORTED_ENTITY_TYPES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"Unsupported entity type: {entity_type}")

    text = file_contents.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        return {"created": 0, "errors": ["CSV is empty or has no rows"]}

    created = 0
    errors: list[str] = []

    if normalized == "contact":
        from app.models.contact import Contact, ContactStage
        for i, row in enumerate(rows):
            try:
                c = Contact(
                    id=uuid4(),
                    team_id=team_id,
                    owner_user_id=user_id,
                    first_name=(row.get("first_name") or row.get("First Name") or "").strip() or "Unknown",
                    last_name=(row.get("last_name") or row.get("Last Name") or "").strip() or "",
                    email=(row.get("email") or row.get("Email") or "").strip() or None,
                    phone=(row.get("phone") or row.get("Phone") or "").strip() or None,
                    title=(row.get("title") or row.get("Title") or row.get("job_title") or "").strip() or None,
                    stage=ContactStage.lead,
                )
                session.add(c)
                created += 1
            except Exception as e:
                errors.append(f"Row {i+2}: {str(e)}")
    elif normalized == "account":
        from app.models.account import Account
        for i, row in enumerate(rows):
            try:
                a = Account(
                    id=uuid4(),
                    team_id=team_id,
                    owner_user_id=user_id,
                    name=(row.get("name") or row.get("Name") or row.get("company") or row.get("Company") or "").strip() or "Unknown",
                    industry=(row.get("industry") or row.get("Industry") or "").strip() or None,
                    website=(row.get("website") or row.get("Website") or "").strip() or None,
                    phone=(row.get("phone") or row.get("Phone") or "").strip() or None,
                )
                session.add(a)
                created += 1
            except Exception as e:
                errors.append(f"Row {i+2}: {str(e)}")
    elif normalized == "deal":
        from app.models.deal import Deal, DealStage as DealStageModel
        from sqlalchemy import select as sa_select
        import decimal
        stage_result = await session.execute(
            sa_select(DealStageModel).where(DealStageModel.team_id == team_id).order_by(DealStageModel.position).limit(1)
        )
        first_stage = stage_result.scalars().first()
        if not first_stage:
            return {"created": 0, "errors": ["No deal stages configured for this team"]}
        for i, row in enumerate(rows):
            try:
                d = Deal(
                    id=uuid4(),
                    team_id=team_id,
                    owner_user_id=user_id,
                    name=(row.get("name") or row.get("Name") or row.get("deal_name") or "").strip() or "Untitled Deal",
                    amount=decimal.Decimal(str(row.get("amount") or row.get("Amount") or "0").replace(",", "") or "0"),
                    stage_id=first_stage.id,
                    probability=int(row.get("probability") or row.get("Probability") or first_stage.probability or 0),
                    currency="USD",
                )
                session.add(d)
                created += 1
            except Exception as e:
                errors.append(f"Row {i+2}: {str(e)}")

    if created > 0:
        await session.commit()

    return {"created": created, "errors": errors[:20]}
