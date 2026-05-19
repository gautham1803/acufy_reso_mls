from typing import List, Callable
from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.tools.calendar_tools import propose_times


class SchedulerAgent(BaseAgent):
    name = "scheduler"

    def get_tools(self, state: AgentState) -> List[Callable]:
        return [propose_times]

    def system_prompt(self, state: AgentState) -> str:
        ctx = state.context or {}
        contact = ctx.get("contact", "")
        contact_email = ctx.get("contact_email", contact)
        property_label = ctx.get("property_label", "")
        property_address = ctx.get("property_address", property_label)
        duration = ctx.get("duration", "60")
        notes = ctx.get("tour_notes", "")
        is_virtual = bool(ctx.get("is_virtual", False))
        tour_type = ctx.get("tour_type", "in-person")
        preferred_time = ctx.get("preferred_time", "")

        try:
            duration_min = int(str(duration).split()[0])
        except (ValueError, IndexError):
            duration_min = 60

        if is_virtual:
            title = (
                f"Virtual Property Tour — {property_label}" if property_label
                else "Virtual Property Tour"
            )
            location = "Virtual (Google Meet — link shared in invite)"
            tour_kind_note = (
                "This is a VIRTUAL tour. Set location to 'Virtual (Google Meet — link shared in invite)'. "
                "In the notes, mention that a Google Meet link will be included in the calendar confirmation."
            )
        else:
            title = (
                f"Property Tour — {property_label}" if property_label
                else "Property Tour"
            )
            location = property_address or property_label or ""
            tour_kind_note = (
                f"This is an IN-PERSON tour at the property. "
                f"Set location to the property address: '{property_address or property_label}'."
            )

        address_line = (
            f"Property address: {property_address}." if property_address
            else "Property address not specified."
        )
        preferred_note = (
            f"The prospect indicated a preference for: {preferred_time}. "
            "Try to include a slot close to this time among the 4 proposals."
            if preferred_time else ""
        )
        notes_line = (
            f"Pre-fill notes with: \"{notes}\"" if notes
            else "Leave notes as a brief description of the tour."
        )

        return (
            f"You are a real estate scheduling assistant arranging property tours.\n"
            f"Schedule a tour with: '{contact_email}'.\n"
            f"{address_line}\n"
            f"Duration: {duration_min} minutes.\n"
            f"{tour_kind_note}\n"
            f"{preferred_note}\n"
            f"{notes_line}\n\n"
            "Call propose_times with:\n"
            f"  emails = \"{contact_email}\"\n"
            f"  duration_minutes = {duration_min}\n"
            f"  title = \"{title}\"\n"
            f"  property_address = \"{property_address or property_label}\"\n"
            f"  location = \"{location}\"\n"
            "  notes = a brief note for the buyer about what to expect\n"
            "  slot_count = 4\n\n"
            "The result will include 4 selectable time slots and a fully editable calendar invite "
            "(title, location, description, attendees) that the reviewer can adjust before approving.\n"
            "Always call propose_times — never describe times as plain text."
        )
