import pytest
import uuid
from app.ai.types import AgentState
from app.ai.graph import create_swarm_graph
from app.ai.llm import LLMClient
from app.ai.memory import MemoryService
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
@pytest.mark.parametrize("goal, expected_agent", [
    ("Please qualify this lead", "lead_qualifier"),
    ("I need you to research this account", "researcher"),
    ("draft some outreach outreach for this guy", "nurturer"),
    ("monitor these opportunities for stales", "opportunity_watch"),
    ("generate a business proposal", "proposal"),
    ("find similar deals we won to orchestrate this new one", "deal_orchestrator"),
    ("schedule a meeting with him", "scheduler")
])
async def test_agent_routing_from_supervisor(goal, expected_agent):
    """
    Test that the supervisor correctly parses language intent and routes perfectly 
    across all the agents dynamically instantiated.
    """
    mock_llm = MagicMock(spec=LLMClient)
    # Mock LLM chat return — must be LLMResponse (Pydantic), not Message (TypedDict/dict)
    from app.ai.types import LLMResponse
    mock_llm.chat = AsyncMock(return_value=LLMResponse(role="assistant", content="Mock response"))
    
    mock_db = MagicMock()
    mock_memory = MagicMock(spec=MemoryService)

    # Create the graph
    app = create_swarm_graph(llm=mock_llm, db=mock_db, memory_service=mock_memory)
    
    # Base state inputs
    initial_state = AgentState(
        team_id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        run_id=uuid.uuid4(),
        goal=goal,
        trigger_event="test_event",
        context={}
    )
    
    config = {"configurable": {"thread_id": str(initial_state.run_id)}}
    
    result = await app.ainvoke(initial_state.model_dump(), config=config)
    assert result is not None
    assert result["current_agent"] == "end" or result["current_agent"] is None
    
    # Check the scratchpad to ensure the correct agent actually executed
    executed_agents = [entry.get("agent") for entry in result.get("scratchpad", []) if "agent" in entry]
    
    assert expected_agent in executed_agents, f"Expected {expected_agent} to execute, but got {executed_agents}"
