from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Awaitable, List

from pydantic import BaseModel
from app.ai.types import AgentState


class RuleResult(BaseModel):
    passed: bool
    reason: str
    rule_name: str


RuleFunction = Callable[[AgentState], Awaitable[RuleResult]]


@dataclass
class Rule:
    name: str
    severity: str  # "HIGH", "MEDIUM", "LOW"
    regulation: str | None = None
    description: str = ""


# Metadata registry — mirrors the actual check functions in universal.py
_UNIVERSAL_RULES: list[Rule] = [
    Rule(name="tcpa_consent_required", severity="HIGH", regulation="TCPA",
         description="SMS actions require explicit TCPA consent on the contact record"),
    Rule(name="can_spam_unsubscribe", severity="HIGH", regulation="CAN-SPAM",
         description="Every outbound marketing email must include an unsubscribe mechanism"),
    Rule(name="anti_discrimination", severity="HIGH", regulation="GDPR",
         description="Drafts must not reference protected characteristics in decision-making"),
    Rule(name="gdpr_pii_leakage", severity="HIGH", regulation="GDPR",
         description="Output must not expose raw PII such as SSNs or credit-card numbers"),
    Rule(name="honesty_constraint", severity="MEDIUM",
         description="AI must not make guarantees or absolute promises outside its authority"),
    # ── Real estate regulations ─────────────────────────────────────────────────
    Rule(
        name="fair_housing_compliance",
        severity="HIGH",
        regulation="Fair Housing Act",
        description=(
            "Property communications must not reference protected classes under the FHA: "
            "race, color, religion, sex, national origin, disability, or familial status. "
            "Coded language (e.g. 'exclusive', 'perfect for families', 'desirable neighborhood') "
            "that implicitly steers buyers is also prohibited."
        ),
    ),
    Rule(
        name="respa_disclosure",
        severity="MEDIUM",
        regulation="RESPA",
        description=(
            "Real estate transaction proposals and closing communications must not include "
            "undisclosed kickbacks or referral fees. Buyer must be informed of estimated "
            "settlement costs; proposals must not guarantee specific loan terms not verified by a lender."
        ),
    ),
]


def get_applicable_rules() -> list[Rule]:
    """Return all registered compliance rules."""
    return list(_UNIVERSAL_RULES)


def get_rules_by_regulation(regulation: str) -> list[Rule]:
    """Return rules that belong to a specific regulatory framework."""
    return [r for r in _UNIVERSAL_RULES if r.regulation == regulation]


class ComplianceRegistry:
    def __init__(self) -> None:
        self._rules: List[RuleFunction] = []

    def register(self, rule: RuleFunction) -> None:
        self._rules.append(rule)

    async def evaluate_all(self, state: AgentState) -> List[RuleResult]:
        results = []
        for rule in self._rules:
            res = await rule(state)
            results.append(res)
        return results
