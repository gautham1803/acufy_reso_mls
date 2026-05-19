from typing import Any, Literal, Protocol
from dataclasses import dataclass
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.team import Team
from app.ai.types import ProposedAction, ComplianceCheck, AgentState
from app.ai.llm import LLMClient

class ComplianceContext(BaseModel):
    team_id: str
    user_id: str
    run_id: str
    contact_id: str | None = None
    account_id: str | None = None
    deal_id: str | None = None

@dataclass
class RuleResult:
    rule_id: str
    passed: bool
    block_type: Literal["hard", "soft"]
    message: str
    suggestion: str | None = None

class ComplianceRule(Protocol):
    id: str
    version: str
    description: str
    
    async def check(
        self,
        action: ProposedAction,
        context: ComplianceContext,
        *,
        db: AsyncSession,
        llm: LLMClient
    ) -> RuleResult:
        ...

class RulePack(Protocol):
    id: str
    version: str
    rules: list[ComplianceRule]
    applies_to: Literal["all"] | list[Literal["email", "sms", "document", "calendar_invite"]]
