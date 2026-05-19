import os

agents_dir = "backend/app/ai/agents"

researcher = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.research_tools import research_public_sources

class ResearcherAgent(BaseAgent):
    name = "researcher"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [research_public_sources]

    def system_prompt(self, state: AgentState) -> str:
        return f"You are a B2B research specialist. Find info about: {state.context.get('account_name', 'Unknown')}"
"""

nurturer = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.messaging_tools import draft_email

class NurturerAgent(BaseAgent):
    name = "nurturer"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [draft_email]

    def system_prompt(self, state: AgentState) -> str:
        return "You are an expert sales nurturer. Draft tailored outreach emails."
"""

scheduler = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.calendar_tools import propose_times

class SchedulerAgent(BaseAgent):
    name = "scheduler"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [propose_times]

    def system_prompt(self, state: AgentState) -> str:
        return "You are a specialized scheduling assistant. Propose meeting times."
"""

proposal = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.generate_proposal_draft import generate_proposal

class ProposalAgent(BaseAgent):
    name = "proposal"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [generate_proposal]

    def system_prompt(self, state: AgentState) -> str:
        return "You are a deal closing specialist. Build robust business proposals based on context."
"""

leadqualifier = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.crm_reads import get_contact
from app.ai.tools.crm_writes import update_contact_status

class LeadQualifierAgent(BaseAgent):
    name = "leadqualifier"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [get_contact, update_contact_status]

    def system_prompt(self, state: AgentState) -> str:
        return "You are a lead qualification agent. Analyze context and qualify the lead."
"""

deal_orchestrator = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.memory_tools import search_similar_deals

class DealOrchestratorAgent(BaseAgent):
    name = "deal_orchestrator"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [search_similar_deals]

    def system_prompt(self, state: AgentState) -> str:
        return "You orchestrate deal strategy. Find similar historical deals and apply insights."
"""

opportunity_watch = """from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.crm_reads import get_opportunity

class OpportunityWatchAgent(BaseAgent):
    name = "opportunity_watch"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [get_opportunity]

    def system_prompt(self, state: AgentState) -> str:
        return "You monitor pipeline health and opportunity staleness."
"""

files = {
    "researcher.py": researcher,
    "nurturer.py": nurturer,
    "scheduler.py": scheduler,
    "proposal.py": proposal,
    "leadqualifier.py": leadqualifier,
    "deal_orchestrator.py": deal_orchestrator,
    "opportunity_watch.py": opportunity_watch,
}

for fname, content in files.items():
    with open(os.path.join(agents_dir, fname), "w") as f:
        f.write(content)

print("Agents updated to use BaseAgent tool bindings directly")
