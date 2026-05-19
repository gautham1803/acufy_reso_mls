from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid

class AIRunStart(BaseModel):
    goal: str = Field(description="The natural language objective for the Swarm")
    trigger_event: str = Field(description="The event that caused this task, e.g. lead.created")
    context: Dict[str, Any] = Field(default_factory=dict, description="Metadata for the Swarm to operate on")

class HitlApproval(BaseModel):
    approved: bool = Field(description="True if the user approved the proposed action")
    feedback: Optional[str] = Field(default=None, description="Optional feedback guiding the next steps on rejection")

class AIRunResponse(BaseModel):
    run_id: uuid.UUID
    status: str
    goal: Optional[str] = None
    trigger_event: Optional[str] = None
    current_agent: Optional[str] = None
    scratchpad: List[Dict[str, Any]] = []
    proposed_actions: List[Dict[str, Any]] = []
    cost: Optional[float] = None
    created_at: Optional[str] = None
    completed_at: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class AIPauseStateResponse(BaseModel):
    run_id: uuid.UUID
    status: str
    pending_actions: List[Dict[str, Any]]
