import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select

from app.core.auth.dependencies import AuthUser, TenantDB
from app.schemas.ai import AIRunStart, AIRunResponse, HitlApproval, AIPauseStateResponse
from app.models.agent import AgentRun, AgentRunStatus

# Import Swarm graph & dependencies
from langfuse import Langfuse
from app.ai.graph import create_swarm_graph, _checkpointer
from app.ai.types import AgentState
from app.ai.llm import LLMClient
from app.ai.memory import MemoryService
from app.core.config import settings as _settings

router = APIRouter(prefix="/ai", tags=["AI Swarm"])


def _serialize_for_jsonb(obj: Any) -> Any:
    """Recursively make graph state JSON-serializable for JSONB storage."""
    if isinstance(obj, dict):
        return {k: _serialize_for_jsonb(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_serialize_for_jsonb(i) for i in obj]
    elif hasattr(obj, "model_dump"):
        return _serialize_for_jsonb(obj.model_dump(mode="json"))
    elif isinstance(obj, UUID):
        return str(obj)
    elif isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    return obj


@router.get("/runs", response_model=List[AIRunResponse])
async def list_ai_runs(
    user: AuthUser,
    db: TenantDB,
    limit: int = Query(default=50, le=200),
    agent_hint: str | None = Query(default=None),
):
    """List AI runs for the current team, optionally filtered by agent_hint."""
    query = (
        select(AgentRun)
        .where(AgentRun.team_id == user.team_id)
        .order_by(AgentRun.started_at.desc())
        .limit(limit)
    )
    result = await db.execute(query)
    runs = result.scalars().all()

    # Server-side filter by agent_hint when requested
    if agent_hint:
        runs = [r for r in runs if (r.context or {}).get("agent_hint") == agent_hint]

    return [
        AIRunResponse(
            run_id=r.id,
            status=r.status.value if hasattr(r.status, 'value') else r.status,
            goal=r.goal,
            trigger_event="manual",
            current_agent=r.context.get("_current_agent") if r.context else None,
            scratchpad=r.context.get("_scratchpad", []) if r.context else [],
            proposed_actions=r.context.get("_proposed_actions", []) if r.context else [],
            cost=float(r.total_cost_usd) if r.total_cost_usd else 0.0,
            created_at=r.started_at.isoformat() if r.started_at else None,
            completed_at=r.completed_at.isoformat() if r.completed_at else None,
            context=r.context,
        )
        for r in runs
    ]

# For MVP, we instantiate LLM lazily
def get_llm() -> LLMClient:
    try:
        lf = Langfuse()
    except Exception:
        lf = None  # type: ignore[assignment]
    return LLMClient(settings=_settings, langfuse=lf)

@router.post("/runs", response_model=AIRunResponse, status_code=201)
async def start_ai_run(
    payload: AIRunStart,
    user: AuthUser,
    db: TenantDB,
):
    """
    Start a new AI Swarm task natively powered by LangGraph.
    """
    run_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    # Persist run record immediately
    run_record = AgentRun(
        id=run_id,
        team_id=user.team_id,
        user_id=user.user_id,
        goal=payload.goal,
        context=payload.context or {},
        status=AgentRunStatus.running,
        started_at=now,
        total_cost_usd=Decimal("0"),
    )
    db.add(run_record)
    await db.commit()

    try:
        llm = get_llm()
        memory = MemoryService(db, llm)
        app_graph = create_swarm_graph(llm, db, memory)

        initial_state = AgentState(
            team_id=user.team_id,
            user_id=user.user_id,
            run_id=run_id,
            goal=payload.goal,
            trigger_event=payload.trigger_event,
            context=payload.context or {}
        )
        config = {"configurable": {"thread_id": str(run_id)}}
        result = await app_graph.ainvoke(initial_state.model_dump(), config=config)

        final_status = result.get("status", "complete")
        proposed_actions = result.get("proposed_actions", [])
        scratchpad = result.get("scratchpad", [])

        # Persist state so list/get endpoints can serve it without needing the checkpointer
        run_record.status = AgentRunStatus(final_status) if final_status in AgentRunStatus.__members__ else AgentRunStatus.complete
        if final_status in ("complete", "failed"):
            run_record.completed_at = datetime.now(timezone.utc)
        run_record.total_cost_usd = Decimal(str(result.get("total_cost_usd", 0)))
        run_record.context = {
            **(run_record.context or {}),
            "_proposed_actions": _serialize_for_jsonb(proposed_actions),
            "_scratchpad": _serialize_for_jsonb(scratchpad),
            "_current_agent": result.get("current_agent"),
        }
        await db.commit()

        return AIRunResponse(
            run_id=run_id,
            status=final_status,
            goal=payload.goal,
            trigger_event=payload.trigger_event,
            current_agent=result.get("current_agent"),
            scratchpad=_serialize_for_jsonb(scratchpad),
            proposed_actions=_serialize_for_jsonb(proposed_actions),
            created_at=now.isoformat(),
        )
    except Exception as e:
        run_record.status = AgentRunStatus.failed
        run_record.error = str(e)
        run_record.completed_at = datetime.now(timezone.utc)
        await db.commit()
        from app.ai.llm import BudgetExceededError
        if isinstance(e, BudgetExceededError):
            raise HTTPException(status_code=402, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/runs/{run_id}", response_model=AIRunResponse)
async def get_ai_run(
    run_id: uuid.UUID,
    user: AuthUser,
    db: TenantDB,
):
    """Retrieve the current state of an AI run — first tries live graph checkpoint, falls back to DB."""
    # 1. Try live checkpoint (works within same process lifetime)
    try:
        llm = get_llm()
        memory = MemoryService(db, llm)
        app_graph = create_swarm_graph(llm, db, memory)
        config = {"configurable": {"thread_id": str(run_id)}}
        graph_state = app_graph.get_state(config)
        if graph_state and graph_state.values:
            values = graph_state.values
            return AIRunResponse(
                run_id=run_id,
                status=values.get("status", "unknown"),
                goal=values.get("goal"),
                trigger_event=values.get("trigger_event", "manual"),
                current_agent=values.get("current_agent"),
                scratchpad=_serialize_for_jsonb(values.get("scratchpad", [])),
                proposed_actions=_serialize_for_jsonb(values.get("proposed_actions", [])),
            )
    except Exception:
        pass

    # 2. Fall back to DB record
    result = await db.execute(
        select(AgentRun).where(AgentRun.id == run_id, AgentRun.team_id == user.team_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found.")
    return AIRunResponse(
        run_id=run.id,
        status=run.status.value if hasattr(run.status, "value") else run.status,
        goal=run.goal,
        trigger_event="manual",
        current_agent=run.context.get("_current_agent") if run.context else None,
        scratchpad=run.context.get("_scratchpad", []) if run.context else [],
        proposed_actions=run.context.get("_proposed_actions", []) if run.context else [],
        cost=float(run.total_cost_usd) if run.total_cost_usd else 0.0,
        created_at=run.started_at.isoformat() if run.started_at else None,
    )


@router.post("/runs/{run_id}/approve", response_model=AIRunResponse)
async def approve_ai_action(
    run_id: uuid.UUID,
    payload: HitlApproval,
    user: AuthUser,
    db: TenantDB,
):
    """Approve or reject HITL proposed actions and resume graph execution."""
    # Verify run exists and belongs to team
    db_result = await db.execute(
        select(AgentRun).where(AgentRun.id == run_id, AgentRun.team_id == user.team_id)
    )
    run_record = db_result.scalar_one_or_none()
    if not run_record:
        raise HTTPException(status_code=404, detail="Run not found.")
    if run_record.status != AgentRunStatus.awaiting_approval:
        raise HTTPException(status_code=400, detail="Run is not awaiting approval.")

    llm = get_llm()
    memory = MemoryService(db, llm)
    app_graph = create_swarm_graph(llm, db, memory)
    config = {"configurable": {"thread_id": str(run_id)}}

    # Get live checkpoint state
    graph_state = app_graph.get_state(config)
    if not graph_state or not graph_state.values:
        raise HTTPException(status_code=404, detail="Run checkpoint not found (server may have restarted).")

    values = dict(graph_state.values)
    proposed_actions = values.get("proposed_actions", [])
    scratchpad = list(values.get("scratchpad", []))

    # Mark each pending action as approved or rejected
    new_status = "approved" if payload.approved else "rejected"
    updated_actions = []
    for action in proposed_actions:
        if isinstance(action, dict):
            updated_actions.append({**action, "status": new_status
                                    if action.get("status") == "pending" else action.get("status")})
        else:
            # Pydantic ProposedAction object
            if action.status == "pending":
                action.status = new_status
            updated_actions.append(action)

    scratchpad.append({
        "agent": "human",
        "action": "approved" if payload.approved else "rejected",
        "feedback": payload.feedback or "",
    })

    # Inject updated state back into checkpoint
    app_graph.update_state(config, {
        "proposed_actions": updated_actions,
        "scratchpad": scratchpad,
        "status": "running",
    })

    # Resume graph — execution_node will now run with approved actions
    try:
        result = await app_graph.ainvoke(None, config=config)
    except Exception as exc:
        run_record.status = AgentRunStatus.failed
        run_record.error = str(exc)
        run_record.completed_at = datetime.now(timezone.utc)
        await db.commit()
        raise HTTPException(status_code=500, detail=str(exc))

    final_status = result.get("status", "complete")
    run_record.status = AgentRunStatus(final_status) if final_status in AgentRunStatus.__members__ else AgentRunStatus.complete
    run_record.completed_at = datetime.now(timezone.utc)
    run_record.context = {
        **(run_record.context or {}),
        "_proposed_actions": _serialize_for_jsonb(result.get("proposed_actions", [])),
        "_scratchpad": _serialize_for_jsonb(result.get("scratchpad", [])),
        "_current_agent": result.get("current_agent"),
    }
    await db.commit()

    return AIRunResponse(
        run_id=run_id,
        status=final_status,
        goal=run_record.goal,
        trigger_event="manual",
        current_agent=result.get("current_agent"),
        scratchpad=_serialize_for_jsonb(result.get("scratchpad", [])),
        proposed_actions=_serialize_for_jsonb(result.get("proposed_actions", [])),
    )


# ── AI Insights ───────────────────────────────────────────────────────────────

@router.get("/insights")
async def get_ai_insights(
    user: AuthUser,
    db: TenantDB,
    contact_id: uuid.UUID | None = Query(default=None),
    account_id: uuid.UUID | None = Query(default=None),
    deal_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
) -> List[Dict[str, Any]]:
    """Return AI-generated memory chunks (research insights) for a contact, account, or deal."""
    from app.models.memory import MemoryChunk
    from sqlalchemy import and_

    filters = [
        MemoryChunk.team_id == user.team_id,
        MemoryChunk.deleted_at.is_(None),
    ]
    if contact_id:
        filters.append(MemoryChunk.contact_id == contact_id)
    if account_id:
        filters.append(MemoryChunk.account_id == account_id)
    if deal_id:
        filters.append(MemoryChunk.deal_id == deal_id)

    result = await db.execute(
        select(MemoryChunk)
        .where(and_(*filters))
        .order_by(MemoryChunk.created_at.desc())
        .limit(limit)
    )
    chunks = result.scalars().all()
    return [
        {
            "id": str(c.id),
            "content": c.content,
            "source_agent": c.source,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in chunks
    ]
