from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.generate_proposal_draft import generate_proposal


class ProposalAgent(BaseAgent):
    name = "proposal"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [generate_proposal]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        deal_ref = ctx.get("deal", "")
        property_label = ctx.get("property_label", "")
        offered_price = ctx.get("offered_price", "")
        buyer_name = ctx.get("contact_name", "the buyer")

        property_line = (
            f"Property: {property_label}." if property_label
            else "Property label not specified — use the deal's property_label."
        )
        price_line = (
            f"Buyer's offered price: {offered_price}." if offered_price
            else "Offered price not specified — use the deal's sale_price or list_price."
        )

        return (
            "You are a real estate transaction specialist drafting a purchase proposal.\n"
            f"{property_line}\n"
            f"Deal reference: '{deal_ref}' (pass this exact value as deal_id).\n"
            f"Buyer: {buyer_name}.\n"
            f"{price_line}\n\n"
            "Call generate_proposal with:\n"
            "  deal_id = the deal reference above\n"
            "  context = a brief note on the buyer's situation and any special contingencies\n"
            "  offered_price = the buyer's offer price (leave blank to use deal default)\n\n"
            "The draft will include a full financial breakdown (mortgage, down payment, closing costs, "
            "monthly payment estimate) and narrative sections — all editable in Approvals before sending.\n"
            "Always call generate_proposal — never write the proposal as plain text."
        )
