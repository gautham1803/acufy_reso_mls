import asyncio
import datetime
import random
from typing import Any

import httpx
from bs4 import BeautifulSoup

from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.types import AgentState

# Mock company profiles used as fallback when live scraping is unavailable
_MOCK_PROFILES: dict[str, dict[str, Any]] = {
    "default": {
        "overview": "A fast-growing B2B SaaS company focused on workflow automation for mid-market teams.",
        "funding": "Series B — $28M raised (lead: Accel Partners, 2024).",
        "headcount": "~180 employees, growing 30% YoY.",
        "tech_stack": "AWS, React, Python, PostgreSQL.",
        "recent_news": "Launched new API marketplace; expanding into APAC in Q3 2026.",
        "pain_points": "Integrations are fragmented; manual reporting is a known bottleneck.",
        "key_people": "CEO: Jordan Miles (ex-Salesforce); CTO: Priya Nair (ex-Stripe).",
    },
    "acme": {
        "overview": "Acme Corp provides enterprise data analytics for the retail sector.",
        "funding": "Bootstrapped, profitable since 2022.",
        "headcount": "~60 employees.",
        "tech_stack": "Azure, Vue.js, .NET.",
        "recent_news": "Won a $2M retail contract with a top-10 US grocer.",
        "pain_points": "Lacks real-time dashboarding; struggles with data silos.",
        "key_people": "CEO: Sam Turner; VP Sales: Lisa Huang.",
    },
    "techwave": {
        "overview": "TechWave builds AI-powered marketing attribution tools for DTC brands.",
        "funding": "Seed — $4M (2023).",
        "headcount": "~25 employees.",
        "tech_stack": "GCP, Next.js, FastAPI.",
        "recent_news": "Partnership announced with Shopify Plus ecosystem.",
        "pain_points": "Attribution model accuracy under scrutiny; churn from mid-tier accounts.",
        "key_people": "Founder/CEO: Anika Patel.",
    },
}


def _get_mock_profile(account_name: str) -> dict[str, Any]:
    key = account_name.lower().split()[0] if account_name else "default"
    return _MOCK_PROFILES.get(key, _MOCK_PROFILES["default"])


async def research_public_sources(
    query: str,
    max_results: int = 5,
) -> list[dict[str, str]]:
    """Search public sources for information about a company or person.

    Args:
        query: The search query string (e.g. company name, person name).
        max_results: Maximum number of results to return (default 5).

    Returns:
        List of dicts with url, title, and snippet fields.
    """
    results: list[dict[str, str]] = []

    try:
        url = "https://lite.duckduckgo.com/lite/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        async with httpx.AsyncClient(headers=headers, timeout=8.0) as client:
            resp = await client.post(url, data={"q": query})
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tr in soup.find_all("tr"):
                td = tr.find("td", class_="result-snippet")
                if td:
                    snippet = td.get_text(strip=True)
                    a = tr.previous_sibling.find("a", class_="result-url") if tr.previous_sibling else None
                    href = a["href"] if a else ""
                    title = a.get_text(strip=True) if a else ""
                    results.append({"url": href, "title": title, "snippet": snippet})
                    if len(results) >= max_results:
                        break
        await asyncio.sleep(1.0)

    except Exception:
        # Scraping unavailable (Docker / rate-limit) — return structured mock data
        mock = _get_mock_profile(query)
        results = [
            {"url": f"https://mock-research/{query.replace(' ', '-')}", "title": f"{query} — Company Overview", "snippet": mock["overview"]},
            {"url": f"https://mock-research/{query.replace(' ', '-')}/funding", "title": f"{query} — Funding", "snippet": mock["funding"]},
            {"url": f"https://mock-research/{query.replace(' ', '-')}/team", "title": f"{query} — Team & Headcount", "snippet": mock["headcount"]},
            {"url": f"https://mock-research/{query.replace(' ', '-')}/news", "title": f"{query} — Recent News", "snippet": mock["recent_news"]},
            {"url": f"https://mock-research/{query.replace(' ', '-')}/tech", "title": f"{query} — Tech Stack", "snippet": mock["tech_stack"]},
        ][:max_results]

    return results


async def save_research_insight(
    account_name: str,
    summary: str,
    key_findings: str = "",
    contact_name: str = "",
    sources: str = "",
    *,
    db: AsyncSession,
    state: AgentState,
    memory_service,
) -> dict[str, Any]:
    """Save a research briefing to memory and queue it for human review.

    Args:
        account_name: Name of the company that was researched.
        summary: One-paragraph executive summary of findings.
        key_findings: Bullet-point findings separated by semicolons (e.g. 'Series B funded; 180 employees; expanding APAC').
        contact_name: Name of the primary contact at this account (optional).
        sources: Comma-separated list of source URLs used (optional).

    Returns:
        Dict with approval_id and memory_chunk_id.
    """
    from app.models.agent import AgentApproval, ApprovalActionType, ApprovalStatus

    full_content = (
        f"Research briefing for {account_name}"
        + (f" (contact: {contact_name})" if contact_name else "")
        + f".\n\nSummary: {summary}"
        + (f"\n\nKey findings: {key_findings}" if key_findings else "")
        + (f"\n\nSources: {sources}" if sources else "")
    )

    # Persist to memory so future agents (Nurturer, Proposal) can read it
    chunk = await memory_service.store(
        full_content,
        team_id=state.team_id,
        source_agent="researcher",
    )

    approval = AgentApproval(
        team_id=state.team_id,
        run_id=state.run_id,
        agent_name=state.current_agent or "researcher",
        action_type=ApprovalActionType.research_insight,
        draft_content={
            "account_name": account_name,
            "contact_name": contact_name,
            "summary": summary,
            "key_findings": key_findings,
            "sources": sources,
            "memory_chunk_id": str(chunk.id),
        },
        agent_reasoning=f"Researched {account_name}: {summary[:300]}",
        compliance_results={},
        status=ApprovalStatus.pending,
        expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=7),
    )
    db.add(approval)
    await db.flush()

    return {
        "status": "queued_for_review",
        "account_name": account_name,
        "approval_id": str(approval.id),
        "memory_chunk_id": str(chunk.id),
        "message": f"Research briefing for '{account_name}' saved to memory and sent to Approvals queue.",
    }
