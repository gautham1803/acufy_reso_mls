from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.research_tools import research_public_sources, save_research_insight


class ResearcherAgent(BaseAgent):
    name = "researcher"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [research_public_sources, save_research_insight]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        contact_name = ctx.get("contact_name", "")
        property_label = ctx.get("property_label", "") or ctx.get("listing_address", "")
        city = ctx.get("city", "")
        budget_min = ctx.get("budget_min", "")
        budget_max = ctx.get("budget_max", "")

        target = contact_name or "the buyer"
        property_ref = property_label or city or "the target area"

        budget_line = ""
        if budget_min or budget_max:
            budget_line = f"Budget: ${budget_min:,} – ${budget_max:,}\n" if budget_min and budget_max else f"Budget: ~${(budget_min or budget_max):,}\n"

        return (
            "You are a real estate research specialist embedded in a buyer's agent CRM. "
            "Your job is to research a buyer's target property or neighborhood and produce a "
            "structured market briefing the agent can use during client conversations.\n\n"
            f"Buyer: {target}\n"
            f"Target area / property: {property_ref}\n"
            f"{budget_line}"
            "\nSteps you MUST follow in order:\n"
            f"1. Call research_public_sources with query='{property_ref} real estate market "
            f"schools neighborhood' and max_results=5 to gather current market data, school "
            "ratings, nearby amenities, and comparable sales.\n"
            "2. Synthesize findings into:\n"
            "   - A 2-3 sentence market overview (price trends, inventory, days-on-market)\n"
            "   - 3-5 key facts as a semicolon-separated string (e.g., school ratings, "
            "   HOA info, commute times, recent sold comps, walkability)\n"
            f"3. Call save_research_insight with:\n"
            f"   - account_name='{property_ref}'\n"
            f"   - contact_name='{contact_name}'\n"
            "   - summary=<your market overview>\n"
            "   - key_findings=<semicolon-separated bullet points>\n"
            "   - sources=<comma-separated URLs from step 1>\n\n"
            "Always call both tools — never just write the research as plain text.\n"
            "Focus on facts a buyer's agent would cite: price/sqft trends, school district "
            "ratings, typical days on market, recent sold prices within 0.5 miles, and HOA fees."
        )
