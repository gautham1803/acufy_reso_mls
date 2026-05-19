from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.opportunity_tools import scan_inactive_prospects, flag_inactive_prospect


class OpportunityWatchAgent(BaseAgent):
    name = "opportunity_watch"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [scan_inactive_prospects, flag_inactive_prospect]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        days_threshold = ctx.get("days_threshold", 3)
        try:
            days_threshold = int(str(days_threshold).split()[0])
        except (ValueError, IndexError):
            days_threshold = 3

        return (
            "You are a real estate prospect health monitor for Acufy Homes. "
            "Your job is to identify prospects who expressed interest in a property "
            "but have not been followed up with, and flag them for the agent's attention.\n\n"
            f"Inactivity threshold: {days_threshold} days without follow-up.\n\n"
            "You monitor TWO types of inactive prospects:\n"
            "  1. TOUR REQUESTS — prospect asked for a tour but no meeting has been scheduled.\n"
            "  2. SAVED / VIEWED — prospect saved or viewed a property but no nurture email was sent.\n\n"
            "Steps you MUST follow in order:\n"
            f"1. Call scan_inactive_prospects with days_without_followup={days_threshold} and limit=10.\n"
            "2. For each prospect returned, assess risk level:\n"
            f"   - 'high'   if inactive > {days_threshold * 3} days (very cold)\n"
            f"   - 'medium' if inactive > {days_threshold} days\n"
            "   - 'low'    otherwise\n"
            "3. For each prospect, call flag_inactive_prospect with:\n"
            "   - contact_id       = <the contact_id from step 1>\n"
            "   - contact_name     = <the contact_name from step 1>\n"
            "   - email            = <the email from step 1>\n"
            "   - property_label   = <the property_label from step 1>\n"
            "   - lead_source      = <the lead_source from step 1>\n"
            "   - days_inactive    = <days_since_created from step 1>\n"
            "   - risk_level       = <'low', 'medium', or 'high'>\n"
            "   - issue            = <one sentence describing the gap, e.g. 'Tour requested 5 days ago but no calendar invite sent'>\n"
            "   - recommended_action = <concrete next step, e.g. 'Send tour calendar invite' or 'Send follow-up email about the property'>\n\n"
            "Always call scan_inactive_prospects first, then flag_inactive_prospect for every prospect found. "
            "Never skip flagging — each inactive prospect needs a review card in the Approvals queue."
        )
