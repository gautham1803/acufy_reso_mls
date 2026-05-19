import os

base_code = """from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.llm import LLMClient
from app.ai.types import AgentState, Message
from app.ai.memory import MemoryService

class BaseAgent:
    name: str = "base"
    
    def __init__(self, llm: LLMClient, db: AsyncSession, memory_service: MemoryService):
        self.llm = llm
        self.db = db
        self.memory_service = memory_service

    async def run(self, state: AgentState) -> AgentState:
        raise NotImplementedError()
"""

agents = {
    "lead_qualifier": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message

class LeadQualifierAgent(BaseAgent):
    name = "lead_qualifier"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Checked similar contacts to deduplicate."})
        state.current_agent = self.name
        return state
""",
    "researcher": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState

class ResearcherAgent(BaseAgent):
    name = "researcher"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Researched public sources and stored memory."})
        state.current_agent = self.name
        return state
""",
    "nurturer": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, ProposedAction
import uuid
import datetime

class NurturerAgent(BaseAgent):
    name = "nurturer"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Drafted personalized outreach."})
        state.current_agent = self.name
        # Add a mock proposed action
        action = ProposedAction(
            id=uuid.uuid4(),
            type="draft_email",
            content={"to": "test@example.com", "subject": "Hello", "body_text": "Following up..."}
        )
        state.proposed_actions.append(action)
        return state
""",
    "opportunity_watch": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState

class OpportunityWatchAgent(BaseAgent):
    name = "opportunity_watch"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Monitored signals, created task."})
        state.current_agent = self.name
        return state
""",
    "proposal": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState

class ProposalAgent(BaseAgent):
    name = "proposal"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Generated proposal draft based on won deals."})
        state.current_agent = self.name
        return state
""",
    "deal_orchestrator": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState

class DealOrchestratorAgent(BaseAgent):
    name = "deal_orchestrator"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Analyzed deal velocity and proposed next steps."})
        state.current_agent = self.name
        return state
""",
    "scheduler": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, ProposedAction
import uuid

class SchedulerAgent(BaseAgent):
    name = "scheduler"
    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "note": "Proposed mutual availability."})
        state.current_agent = self.name
        action = ProposedAction(
            id=uuid.uuid4(),
            type="propose_calendar_event",
            content={"title": "Sync"}
        )
        state.proposed_actions.append(action)
        return state
"""
}

with open("backend/app/ai/agents/base.py", "w") as f:
    f.write(base_code)

for k, v in agents.items():
    with open(f"backend/app/ai/agents/{k}.py", "w") as f:
        f.write(v)

graph_code = """from typing import Literal
from langgraph.graph import StateGraph, END
from app.ai.types import AgentState

# Import all agents (simulated)
from app.ai.agents.lead_qualifier import LeadQualifierAgent
from app.ai.agents.researcher import ResearcherAgent
from app.ai.agents.nurturer import NurturerAgent
from app.ai.agents.opportunity_watch import OpportunityWatchAgent
from app.ai.agents.proposal import ProposalAgent
from app.ai.agents.deal_orchestrator import DealOrchestratorAgent
from app.ai.agents.scheduler import SchedulerAgent

def supervisor_node(state: AgentState) -> AgentState:
    state.iteration_count += 1
    # Simple routing logic for demonstration based on goal
    goal = state.goal.lower()
    
    # If we already processed an agent or hit iteration limits, end it
    if state.current_agent or state.iteration_count > 3:
        state.current_agent = "end"
        return state
        
    if "qualify" in goal:
        state.current_agent = "lead_qualifier"
    elif "research" in goal:
        state.current_agent = "researcher"
    elif "nurture" in goal or "outreach" in goal:
        state.current_agent = "nurturer"
    else:
        state.current_agent = "end"
    return state

def route_from_supervisor(state: AgentState) -> str:
    if state.current_agent == "end":
        return "compliance_check"
    return state.current_agent or "compliance_check"

async def compliance_check_node(state: AgentState) -> AgentState:
    # Here we would invoke ComplianceRegistry.check_all()
    # If blocked, we update actions
    return state

def route_from_compliance(state: AgentState) -> str:
    if state.proposed_actions:
        return "hitl"
    return END

async def hitl_node(state: AgentState) -> AgentState:
    if state.proposed_actions:
        state.status = "awaiting_approval"
    return state

async def execution_node(state: AgentState) -> AgentState:
    state.status = "complete"
    return state

# Node wrappers
async def run_agent(state: AgentState) -> AgentState:
    # Normally we'd call the instantiated agent's run()
    # Here we simulate the effect for testing
    return state

def create_swarm_graph():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("supervisor", supervisor_node)
    
    # Add agent nodes (Mocking direct state returns for simplicity in setup)
    agent_names = ["lead_qualifier", "researcher", "nurturer", "opportunity_watch", "proposal", "deal_orchestrator", "scheduler"]
    for agent in agent_names:
        workflow.add_node(agent, run_agent)
        
    workflow.add_node("compliance_check", compliance_check_node)
    workflow.add_node("hitl", hitl_node)
    workflow.add_node("execution", execution_node)
    
    workflow.set_entry_point("supervisor")
    
    workflow.add_conditional_edges("supervisor", route_from_supervisor, {
        "lead_qualifier": "lead_qualifier",
        "researcher": "researcher",
        "nurturer": "nurturer",
        "opportunity_watch": "opportunity_watch",
        "proposal": "proposal",
        "deal_orchestrator": "deal_orchestrator",
        "scheduler": "scheduler",
        "compliance_check": "compliance_check"
    })
    
    for agent in agent_names:
        workflow.add_edge(agent, "supervisor")
        
    workflow.add_conditional_edges("compliance_check", route_from_compliance, {
        "hitl": "hitl",
        END: END
    })
    
    workflow.add_edge("hitl", "execution")
    workflow.add_edge("execution", END)
    
    return workflow.compile()
"""
with open("backend/app/ai/graph.py", "w") as f:
    f.write(graph_code)
