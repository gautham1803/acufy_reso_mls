import pytest
import uuid
from unittest.mock import MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.types import AgentState
from app.ai.graph import create_swarm_graph
from app.ai.llm import LLMClient
from app.ai.memory import MemoryService

@pytest.mark.asyncio
async def test_compile_graph_with_modules():
    # Mock authentic injected architecture parameters
    mock_llm = MagicMock(spec=LLMClient)
    mock_db = MagicMock(spec=AsyncSession)
    mock_memory = MagicMock(spec=MemoryService)

    # The swarm explicitly resolves those mocked interfaces and initiates the REAL agents
    app = create_swarm_graph(llm=mock_llm, db=mock_db, memory_service=mock_memory)
    
    # Send a prompt to test modular execution dynamically
    initial_state = AgentState(
        team_id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        run_id=uuid.uuid4(),
        goal="Qualify new contact john.doe@acme.com",
        trigger_event="lead.created",
        context={"contact_description": "Fintech CTO seeking secure scalable solutions."}
    )
    
    config = {"configurable": {"thread_id": str(initial_state.run_id)}}
    
    result = await app.ainvoke(initial_state.model_dump(), config=config)
    assert result is not None
    # Since goal = "Qualify ...", our LeadQualifierAgent's specific .run logic updates the scratchpad:
    assert len(result["scratchpad"]) > 0
    assert result["scratchpad"][0]["agent"] == "lead_qualifier"
