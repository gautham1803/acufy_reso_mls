from __future__ import annotations

from decimal import Decimal

from sqlalchemy import or_, select

from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.models.contact import Contact, ContactStage

# Minimum score to advance a lead → prospect
_QUALIFICATION_THRESHOLD = 30


def _score_contact(contact: Contact) -> tuple[int, dict]:
    """Real-estate lead scoring. Returns (total_score, criteria_breakdown)."""
    score = 0
    criteria: dict[str, bool | int] = {}

    # Both phone and email on file (+15)
    has_phone_and_email = bool(contact.phone and contact.email)
    if has_phone_and_email:
        score += 15
    criteria["has_phone_and_email"] = has_phone_and_email

    # SMS consent (+10)
    if contact.consent_sms:
        score += 10
    criteria["consent_sms"] = bool(contact.consent_sms)

    # Lead source: tour_request (+30), saved_property (+15)
    lead_source = contact.lead_source or ""
    if lead_source == "tour_request":
        score += 30
        criteria["lead_source"] = "tour_request (+30)"
    elif lead_source == "saved_property":
        score += 15
        criteria["lead_source"] = "saved_property (+15)"
    else:
        criteria["lead_source"] = lead_source or "none"

    # 3+ views of the same property in viewed_properties JSONB (+20)
    viewed = contact.viewed_properties or []
    has_repeat_views = any(
        (v.get("view_count") or 0) >= 3
        for v in viewed
        if isinstance(v, dict)
    )
    if has_repeat_views:
        score += 20
    criteria["has_repeat_property_views"] = has_repeat_views

    # Timeline urgency
    months = contact.timeline_months
    if months is not None:
        if months <= 6:
            score += 20
            criteria["timeline"] = f"{months} months (+20)"
        elif months <= 12:
            score += 10
            criteria["timeline"] = f"{months} months (+10)"
        else:
            criteria["timeline"] = f"{months} months (+0)"
    else:
        criteria["timeline"] = "unknown"

    # Budget match against source property price (+25)
    # Only awarded when lead has budget AND an associated source property with a known price
    budget_match = False
    if contact.budget_min is not None and contact.budget_max is not None:
        # If we have source_property_id we'll award optimistically when budget is set;
        # the full DB lookup happens in the run() method which patches the score.
        budget_match = True  # tentative — overridden after property price lookup
    criteria["has_budget"] = bool(contact.budget_min is not None or contact.budget_max is not None)
    criteria["_budget_match_pending"] = budget_match

    return score, criteria


class LeadQualifierAgent(BaseAgent):
    name = "lead_qualifier"

    async def run(self, state: AgentState) -> AgentState:
        contact_identifier = (state.context or {}).get("contact", "")

        if not contact_identifier:
            state.scratchpad.append({
                "agent": self.name,
                "status": "skipped",
                "reason": "No contact identifier provided in context.",
            })
            state.current_agent = self.name
            return state

        try:
            identifier = contact_identifier.strip()
            stmt = (
                select(Contact)
                .where(
                    Contact.team_id == state.team_id,
                    Contact.deleted_at.is_(None),
                    or_(
                        Contact.email.ilike(identifier),
                        Contact.first_name.ilike(f"%{identifier}%"),
                        (Contact.first_name + " " + Contact.last_name).ilike(f"%{identifier}%"),
                    ),
                )
                .limit(1)
            )
            result = await self.db.execute(stmt)
            contact = result.scalar_one_or_none()

            if not contact:
                state.scratchpad.append({
                    "agent": self.name,
                    "status": "not_found",
                    "contact_identifier": identifier,
                    "reason": f"No contact found matching '{identifier}'.",
                })
                state.current_agent = self.name
                return state

            score, criteria = _score_contact(contact)

            # Budget-vs-property-price check (+25): requires DB lookup of source property
            budget_match_awarded = False
            if criteria.pop("_budget_match_pending", False) and contact.source_property_id:
                try:
                    from app.models.property import Property
                    prop_row = await self.db.execute(
                        select(Property).where(Property.id == contact.source_property_id)
                    )
                    prop = prop_row.scalar_one_or_none()
                    if prop and prop.list_price and contact.budget_min is not None and contact.budget_max is not None:
                        price = Decimal(str(prop.list_price))
                        if contact.budget_min <= price <= contact.budget_max:
                            score += 25
                            budget_match_awarded = True
                except Exception:
                    pass
            criteria["budget_matches_property_price"] = budget_match_awarded

            qualified = score >= _QUALIFICATION_THRESHOLD
            previous_stage = contact.stage.value

            new_score = max(contact.lead_score, score)
            contact.lead_score = new_score
            if qualified and contact.stage == ContactStage.lead:
                contact.stage = ContactStage.prospect

            await self.db.commit()
            await self.db.refresh(contact)

            state.scratchpad.append({
                "agent": self.name,
                "status": "qualified" if qualified else "not_qualified",
                "contact_id": str(contact.id),
                "contact_name": f"{contact.first_name} {contact.last_name}",
                "contact_email": contact.email,
                "qualification_score": score,
                "lead_score_updated": new_score,
                "previous_stage": previous_stage,
                "new_stage": contact.stage.value,
                "criteria": criteria,
            })

        except Exception as exc:
            state.scratchpad.append({
                "agent": self.name,
                "status": "error",
                "error": str(exc),
            })

        state.current_agent = self.name
        return state
