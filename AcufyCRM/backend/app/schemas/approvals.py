from __future__ import annotations

from typing import Any, Optional
from datetime import datetime
from pydantic import BaseModel
import uuid


class ApprovalOut(BaseModel):
    id: uuid.UUID
    run_id: uuid.UUID
    agent_name: str
    action_type: str
    draft_content: dict[str, Any]
    agent_reasoning: str
    compliance_results: dict[str, Any]
    status: str
    decided_by: Optional[uuid.UUID] = None
    decided_at: Optional[datetime] = None
    expires_at: datetime


class ApprovalDecision(BaseModel):
    approved: bool
    feedback: Optional[str] = None
    selected_channel: Optional[str] = None  # "email" or "sms" for send_nurture approvals
    # Reviewer-edited content merged into draft_content before sending
    edited_content: Optional[dict[str, Any]] = None
