from __future__ import annotations

import asyncio
from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import AgentState
from app.ai.llm import LLMClient
from app.ai.memory import MemoryService

# Replaced at startup by init_pg_checkpointer(); falls back to MemorySaver for tests
_checkpointer: object = MemorySaver()
_pg_pool: object | None = None


async def init_pg_checkpointer(db_url: str) -> None:
    """Create an AsyncPostgresSaver backed by a persistent connection pool.

    Must be called once during application lifespan startup.
    Converts SQLAlchemy driver URLs (postgresql+asyncpg://) to plain psycopg format.
    """
    global _checkpointer, _pg_pool
    from psycopg_pool import AsyncConnectionPool
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

    import psycopg
    from psycopg.rows import dict_row

    conninfo = (
        db_url.replace("postgresql+asyncpg://", "postgresql://")
              .replace("postgresql+psycopg://", "postgresql://")
    )
    # Run setup() on a standalone autocommit connection so CONCURRENTLY indexes work
    async with await psycopg.AsyncConnection.connect(
        conninfo, autocommit=True, prepare_threshold=0, row_factory=dict_row
    ) as setup_conn:
        setup_saver = AsyncPostgresSaver(setup_conn)
        await setup_saver.setup()

    pool = AsyncConnectionPool(conninfo=conninfo, max_size=5, open=False,
                               kwargs={"autocommit": True, "prepare_threshold": 0,
                                       "row_factory": dict_row})
    await pool.open()
    saver = AsyncPostgresSaver(pool)
    _pg_pool = pool
    _checkpointer = saver


async def close_pg_checkpointer() -> None:
    """Close the postgres connection pool — called on app shutdown."""
    global _pg_pool
    if _pg_pool is not None:
        from psycopg_pool import AsyncConnectionPool
        if isinstance(_pg_pool, AsyncConnectionPool):
            await _pg_pool.close()
        _pg_pool = None

# Import all native modular agents
from app.ai.agents.lead_qualifier import LeadQualifierAgent
from app.ai.agents.researcher import ResearcherAgent
from app.ai.agents.nurturer import NurturerAgent
from app.ai.agents.opportunity_watch import OpportunityWatchAgent
from app.ai.agents.proposal import ProposalAgent
from app.ai.agents.deal_orchestrator import DealOrchestratorAgent
from app.ai.agents.scheduler import SchedulerAgent

_AGENT_HINT_MAP = {
    "lead_qualifier": "lead_qualifier",
    "researcher": "researcher",
    "nurturer": "nurturer",
    "opportunity_watch": "opportunity_watch",
    "proposal": "proposal",
    "deal_orchestrator": "deal_orchestrator",
    "scheduler": "scheduler",
}

def supervisor_node(state: AgentState) -> AgentState:
    state.iteration_count += 1

    # If we already routed once or hit iteration limit, send to compliance
    if state.current_agent or state.iteration_count > 3:
        state.current_agent = "end"
        return state

    # Prefer explicit agent_hint from context (set by frontend trigger)
    hint = (state.context or {}).get("agent_hint", "")
    if hint in _AGENT_HINT_MAP:
        state.current_agent = _AGENT_HINT_MAP[hint]
        return state

    # Fallback: keyword routing on goal
    goal = state.goal.lower()
    if "qualify" in goal or "bant" in goal or "meddic" in goal:
        state.current_agent = "lead_qualifier"
    elif "research" in goal or "enrich" in goal:
        state.current_agent = "researcher"
    elif "nurture" in goal or "outreach" in goal or "follow" in goal:
        state.current_agent = "nurturer"
    elif "watch" in goal or "monitor" in goal or "signal" in goal:
        state.current_agent = "opportunity_watch"
    elif "proposal" in goal or "quote" in goal:
        state.current_agent = "proposal"
    elif "orchestrate" in goal or "stall" in goal or "milestone" in goal:
        state.current_agent = "deal_orchestrator"
    elif "schedule" in goal or "meeting" in goal or "calendar" in goal:
        state.current_agent = "scheduler"
    else:
        state.current_agent = "end"
    return state

def route_from_supervisor(state: AgentState) -> str:
    if state.current_agent == "end":
        return "compliance_check"
    return state.current_agent or "compliance_check"

from app.ai.compliance import get_compliance_registry

async def compliance_check_node(state: AgentState) -> AgentState:
    """BLOCKING compliance gate — every output must pass before reaching HITL or execution."""
    registry = get_compliance_registry()
    results = await registry.evaluate_all(state)

    failed = [res for res in results if not res.passed]
    if failed:
        state.status = "failed"
        state.scratchpad.append({
            "agent": "compliance",
            "action": "blocked",
            "error": "Compliance violations detected",
            "violations": [f.reason for f in failed],
        })
    else:
        state.scratchpad.append({
            "agent": "compliance",
            "action": "passed",
            "output": f"All {len(results)} compliance rules passed.",
        })
    return state

def route_from_compliance(state: AgentState) -> str:
    if state.proposed_actions:
        return "hitl"
    return "completion"

async def hitl_node(state: AgentState) -> AgentState:
    if state.proposed_actions:
        state.status = "awaiting_approval"
    return state

async def completion_node(state: AgentState) -> AgentState:
    """Terminal node when there are no proposed actions to review."""
    if state.status not in ("failed", "awaiting_approval"):
        state.status = "complete"
    return state


async def execution_node(state: AgentState) -> AgentState:
    """Placeholder — all agent actions now go through AgentApproval DB records (Approvals page)."""
    state.status = "complete"
    return state

def create_swarm_graph(llm: LLMClient, db: AsyncSession, memory_service: MemoryService):
    workflow = StateGraph(AgentState)
    
    # 1. Instantiate the authentic agents natively injecting capabilities
    agents = {
        "lead_qualifier": LeadQualifierAgent(llm, db, memory_service),
        "researcher": ResearcherAgent(llm, db, memory_service),
        "nurturer": NurturerAgent(llm, db, memory_service),
        "opportunity_watch": OpportunityWatchAgent(llm, db, memory_service),
        "proposal": ProposalAgent(llm, db, memory_service),
        "deal_orchestrator": DealOrchestratorAgent(llm, db, memory_service),
        "scheduler": SchedulerAgent(llm, db, memory_service)
    }
    
    workflow.add_node("supervisor", supervisor_node)
    
    # 2. Add natively imported agent.run() methods as execution nodes
    for name, agent_instance in agents.items():
        workflow.add_node(name, agent_instance.run)
        workflow.add_edge(name, "supervisor") # Loop back to Supervisor after execution
        
    workflow.add_node("compliance_check", compliance_check_node)
    workflow.add_node("hitl", hitl_node)
    workflow.add_node("execution", execution_node)
    workflow.add_node("completion", completion_node)
    
    workflow.set_entry_point("supervisor")
    
    # 3. Route matching
    route_map = {name: name for name in agents.keys()}
    route_map["compliance_check"] = "compliance_check"
    
    workflow.add_conditional_edges("supervisor", route_from_supervisor, route_map)
        
    workflow.add_conditional_edges("compliance_check", route_from_compliance, {
        "hitl": "hitl",
        "completion": "completion",
    })
    workflow.add_edge("completion", END)
    
    workflow.add_edge("hitl", "execution")
    workflow.add_edge("execution", END)
    
    return workflow.compile(checkpointer=_checkpointer, interrupt_before=["execution"])
