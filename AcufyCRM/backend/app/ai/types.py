import datetime
from uuid import UUID
from typing import Any, Literal, TypedDict
from pydantic import BaseModel, Field

class ProposedAction(BaseModel):
    id: UUID
    type: str # e.g., "draft_email", "draft_sms", "propose_calendar_event"
    content: dict[str, Any]
    status: Literal["pending", "approved", "rejected", "compliance_blocked"] = "pending"
    expires_at: datetime.datetime | None = None
    override_required: bool = False
    details: list[dict[str, Any]] | None = None

class ComplianceCheck(BaseModel):
    rule_id: str
    passed: bool
    block_type: Literal["hard", "soft"]
    message: str
    suggestion: str | None = None

class AgentState(BaseModel):
    team_id: UUID
    user_id: UUID
    run_id: UUID
    goal: str
    trigger_event: str
    context: dict[str, Any]
    scratchpad: list[dict[str, Any]] = Field(default_factory=list)
    proposed_actions: list[ProposedAction] = Field(default_factory=list)
    compliance_results: list[ComplianceCheck] = Field(default_factory=list)
    pending_approvals: list[UUID] = Field(default_factory=list)
    current_agent: str | None = None
    iteration_count: int = 0
    status: Literal["running", "awaiting_approval", "complete", "failed", "cancelled"] = "running"
    error: str | None = None
    total_cost_usd: float = 0.0

class Message(TypedDict):
    role: Literal["system", "user", "assistant", "tool"]
    content: str
    name: str | None
    tool_calls: list[dict[str, Any]] | None
    tool_call_id: str | None

class LLMResponse(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    content: str | None = None
    role: str
    tool_calls: list[Any] | None = None
    cost: float = 0.0
