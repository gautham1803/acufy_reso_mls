from typing import List, Callable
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
