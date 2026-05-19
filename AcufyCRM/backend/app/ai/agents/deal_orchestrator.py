from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.memory_tools import search_similar_deals
from app.ai.tools.deal_tools import propose_deal_advance

_RE_STAGES = (
    "New Lead → Qualified → Toured → Offer Made → Under Contract → Closed Won / Closed Lost"
)


class DealOrchestratorAgent(BaseAgent):
    name = "deal_orchestrator"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [search_similar_deals, propose_deal_advance]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        deal_ref = ctx.get("deal", "")
        property_label = ctx.get("property_label", "")
        current_stage = ctx.get("current_stage", "")

        property_line = (
            f"Property: {property_label}." if property_label else ""
        )
        stage_line = (
            f"Current pipeline stage: {current_stage}." if current_stage else ""
        )

        return (
            "You are a real estate deal orchestration specialist.\n"
            f"Real estate pipeline stages (in order): {_RE_STAGES}.\n"
            f"Deal reference: '{deal_ref}' (use this exact value as deal_id).\n"
            f"{property_line}\n"
            f"{stage_line}\n\n"
            "Step 1: Call search_similar_deals with deal_id to find comparable deals and gauge "
            "what stage they reached at a similar point in the pipeline.\n"
            "Step 2: Call propose_deal_advance with:\n"
            "  deal_id = the deal reference above\n"
            "  recommended_stage = the next logical real estate stage from the pipeline above\n"
            "  reasoning = why this deal is ready to advance (cite activities: tour completed, "
            "offer submitted, financing confirmed, inspection passed, etc.)\n"
            "  next_steps = concrete agent actions to take at the next stage "
            "(e.g. 'Schedule inspection', 'Draft purchase agreement', 'Confirm mortgage approval')\n\n"
            "Always call both tools in sequence — never just describe insights as text."
        )
