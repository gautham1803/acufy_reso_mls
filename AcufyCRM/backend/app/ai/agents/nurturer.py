from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.messaging_tools import draft_nurture


class NurturerAgent(BaseAgent):
    name = "nurturer"

    async def run(self, state: AgentState) -> AgentState:
        """Resolve real contact details from DB before running so agent never hallucinates."""
        ctx = state.context or {}
        contact_id = ctx.get("contact_id")
        contact_email_hint = ctx.get("contact_email", "")
        contact_name_hint = ctx.get("contact_name", "")

        needs_lookup = not contact_id or not ctx.get("contact_phone") or not ctx.get("contact_email")

        if needs_lookup:
            try:
                from uuid import UUID
                from sqlalchemy import select, and_
                from app.models.contact import Contact

                base = select(
                    Contact.id,
                    Contact.first_name,
                    Contact.last_name,
                    Contact.email,
                    Contact.phone,
                    Contact.consent_sms,
                ).where(
                    Contact.team_id == state.team_id,
                    Contact.deleted_at.is_(None),
                )

                stmt = None
                if contact_id:
                    stmt = base.where(Contact.id == UUID(contact_id))
                elif contact_email_hint and contact_name_hint:
                    # Split name into first/last for a tighter match when email is shared
                    parts = contact_name_hint.strip().split(None, 1)
                    first, last = parts[0], parts[1] if len(parts) > 1 else ""
                    stmt = base.where(
                        Contact.email == contact_email_hint,
                        Contact.first_name.ilike(first),
                        Contact.last_name.ilike(last) if last else True,
                    ).limit(1)
                elif contact_email_hint:
                    stmt = base.where(Contact.email == contact_email_hint).limit(1)

                if stmt is not None:
                    # Use first() so duplicate emails never raise MultipleResultsFound
                    row = (await self.db.execute(stmt)).first()
                    if row:
                        state.context = {
                            **ctx,
                            "contact_id": str(row.id),
                            "contact_name": f"{row.first_name} {row.last_name}".strip(),
                            "contact_email": row.email or "",
                            "contact_phone": row.phone or "",
                            "consent_sms": bool(row.consent_sms),
                        }
            except Exception:
                pass  # Non-fatal — system prompt will instruct agent not to invent details

        # Enrich context with real estate fields if not already set
        ctx = state.context or {}
        if not ctx.get("property_label"):
            contact_id_str = ctx.get("contact_id")
            if contact_id_str:
                try:
                    from uuid import UUID
                    from sqlalchemy import select
                    from app.models.contact import Contact

                    c_row = (await self.db.execute(
                        select(
                            Contact.property_label,
                            Contact.budget_min,
                            Contact.budget_max,
                            Contact.timeline_months,
                        ).where(Contact.id == UUID(contact_id_str))
                    )).first()
                    if c_row:
                        state.context = {
                            **ctx,
                            "property_label": c_row.property_label or "",
                            "budget_min": str(c_row.budget_min) if c_row.budget_min else "",
                            "budget_max": str(c_row.budget_max) if c_row.budget_max else "",
                            "timeline_months": c_row.timeline_months or "",
                        }
                except Exception:
                    pass

        return await super().run(state)

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [draft_nurture]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        contact_name = ctx.get("contact_name", "")
        contact_email = ctx.get("contact_email", "")
        contact_phone = ctx.get("contact_phone", "")
        segment = ctx.get("segment", "")
        property_label = ctx.get("property_label", "")
        budget_min = ctx.get("budget_min", "")
        budget_max = ctx.get("budget_max", "")
        timeline_months = ctx.get("timeline_months", "")

        # Hard stop — if we have no real contact details, refuse to draft
        if not contact_email:
            return (
                "You are a real estate sales nurturer. "
                "IMPORTANT: You have not been given a verified contact email address. "
                "Do NOT invent, guess, or hallucinate any email address or phone number. "
                "Respond by appending to the scratchpad that contact details are missing and you cannot draft a message."
            )

        who = f"{contact_name} ({contact_email})" if contact_name else contact_email
        sms_line = (
            f"Phone: {contact_phone}"
            if contact_phone
            else "No phone number on file — set sms_to to empty string."
        )
        context_note = f"\nAdditional context: {segment}" if segment else ""

        property_section = ""
        if property_label:
            property_section = f"\nProperty of interest: {property_label}"
        budget_section = ""
        if budget_min or budget_max:
            budget_section = f"\nBuyer's budget: {budget_min or '?'} – {budget_max or '?'} USD"
        timeline_section = ""
        if timeline_months:
            timeline_section = f"\nBuying timeline: {timeline_months} months"

        return (
            "You are an expert real estate sales nurturer.\n"
            f"Draft a warm, personalised follow-up message for BOTH email and SMS.{context_note}\n"
            f"{property_section}{budget_section}{timeline_section}\n\n"
            f"Contact: {who}\n"
            f"{sms_line}\n\n"
            "IMPORTANT — Fair Housing Act compliance:\n"
            "  • NEVER reference race, color, religion, sex, national origin, disability, "
            "or familial status in any message.\n"
            "  • NEVER describe a neighborhood using coded discriminatory language "
            "(e.g. 'exclusive', 'up-and-coming', 'diverse', 'good schools' as a proxy for demographics).\n"
            "  • Focus only on property features, price, and the buyer's stated preferences.\n\n"
            + (f"Reference the property '{property_label}' naturally in the message body.\n" if property_label else "")
            + "Call draft_nurture with ALL of the following:\n"
            f"  contact_name = \"{contact_name or 'Contact'}\"\n"
            f"  email_to = \"{contact_email}\"  ← exact, never change\n"
            "  email_subject = a relevant subject line mentioning the property or next step\n"
            "  email_body_html = HTML body (include 'Unsubscribe: https://example.com/unsubscribe' at the bottom)\n"
            "  email_body_text = plain-text version of the email\n"
            f"  sms_to = \"{contact_phone}\"  ← exact number; empty string if no phone\n"
            "  sms_body = short friendly message referencing the property (max 160 chars)\n\n"
            "NEVER invent or change the email or phone values above.\n"
            "Always call draft_nurture — never just write the message as text.\n"
            "The reviewer will choose whether to send via email or SMS."
        )
