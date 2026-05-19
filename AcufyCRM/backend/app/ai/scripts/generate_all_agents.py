import os

agents_data = {
    "researcher": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message
from app.ai.tools.research_tools import research_public_sources

class ResearcherAgent(BaseAgent):
    name = "researcher"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "gathering public research"})
        
        # In a real run, this agent formulates a prompt for the LLM with tool definitions
        # then executes them. Here we structure the tool call logic structurally:
        prompt = f"B2B research specialist. Find info about: {state.context.get('account_name', 'Unknown')}"
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        
        state.scratchpad.append({"agent": self.name, "response": response.content})
        state.current_agent = self.name
        return state
""",
    "nurturer": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, ProposedAction, Message
import uuid
import datetime

class NurturerAgent(BaseAgent):
    name = "nurturer"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "drafting personalized outreach"})
        
        prompt = f"Expert sales copywriter. Write personalized outreach for {state.context.get('contact_name', 'Unknown')}."
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        
        state.scratchpad.append({"agent": self.name, "response": response.content})
        
        # Nurturer always drafts communication requiring HITL
        action = ProposedAction(
            id=uuid.uuid4(),
            type="draft_email",
            content={"to": state.context.get("contact_email", ""), "subject": "Following up", "body_text": response.content or "Draft text"},
            status="pending",
            expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24)
        )
        state.proposed_actions.append(action)
        state.current_agent = self.name
        return state
""",
    "opportunity_watch": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message

class OpportunityWatchAgent(BaseAgent):
    name = "opportunity_watch"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "monitoring deals and public signals"})
        prompt = "Sales intelligence analyst. Find buying signals."
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        state.scratchpad.append({"agent": self.name, "response": response.content})
        state.current_agent = self.name
        return state
""",
    "proposal": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message

class ProposalAgent(BaseAgent):
    name = "proposal"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "generating structural proposal"})
        prompt = "B2B proposal specialist. Generate professional proposals from deal data."
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        state.scratchpad.append({"agent": self.name, "response": response.content})
        state.current_agent = self.name
        return state
""",
    "deal_orchestrator": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message

class DealOrchestratorAgent(BaseAgent):
    name = "deal_orchestrator"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "analyzing deal progression"})
        prompt = "Senior sales manager. Identify deal risks, propose next steps."
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        state.scratchpad.append({"agent": self.name, "response": response.content})
        state.current_agent = self.name
        return state
""",
    "scheduler": """from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState, Message, ProposedAction
import uuid
import datetime

class SchedulerAgent(BaseAgent):
    name = "scheduler"

    async def run(self, state: AgentState) -> AgentState:
        state.scratchpad.append({"agent": self.name, "action": "finding meeting times"})
        prompt = "Scheduling assistant. Find mutual availability."
        response = await self.llm.chat(
            messages=[Message(role="system", content=prompt, name=self.name, tool_calls=None, tool_call_id=None)],
            team_id=state.team_id,
            user_id=state.user_id,
            run_id=state.run_id,
            agent_name=self.name
        )
        state.scratchpad.append({"agent": self.name, "response": response.content})
        
        # Creates a HITL blocking schedule action
        action = ProposedAction(
            id=uuid.uuid4(),
            type="propose_calendar_event",
            content={"title": "Follow-up Meeting", "start_options": []},
            status="pending",
            expires_at=datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24)
        )
        state.proposed_actions.append(action)
        state.current_agent = self.name
        return state
"""
}

for k, v in agents_data.items():
    with open(f"backend/app/ai/agents/{k}.py", "w") as f:
        f.write(v)

