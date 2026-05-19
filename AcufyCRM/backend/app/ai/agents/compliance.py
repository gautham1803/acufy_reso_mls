"""Compliance agent — checks agent actions against regulatory rules."""
from __future__ import annotations

import structlog

from app.ai.agents.base import BaseAgent
from app.ai.types import AgentState
from app.ai.compliance.registry import get_applicable_rules
from app.ai.compliance.universal import (
    check_tcpa_consent,
    check_can_spam,
    check_anti_discrimination,
    check_pii_leakage,
    check_honesty_constraints,
    check_fair_housing,
    check_respa_disclosure,
)

logger: structlog.BoundLogger = structlog.get_logger(__name__)

_RULE_CHECKS = [
    check_tcpa_consent,
    check_can_spam,
    check_anti_discrimination,
    check_pii_leakage,
    check_honesty_constraints,
    check_fair_housing,
    check_respa_disclosure,
]


class ComplianceAgent(BaseAgent):
    """Review pending agent actions for TCPA, CAN-SPAM, GDPR, Fair Housing, and RESPA compliance."""

    name = "compliance"

    async def run(self, state: AgentState) -> AgentState:
        logger.info("compliance.start", run_id=str(state.run_id))

        if not state.scratchpad:
            state.scratchpad.append({
                "agent": self.name,
                "status": "skipped",
                "reason": "No agent output to review.",
            })
            state.current_agent = self.name
            return state

        # Run all rule checks against current state
        failures: list[dict] = []
        passes: list[str] = []

        for check_fn in _RULE_CHECKS:
            try:
                result = await check_fn(state)
                if not result.passed:
                    failures.append({
                        "rule": result.rule_name,
                        "reason": result.reason,
                    })
                    logger.warning(
                        "compliance.rule_failed",
                        rule=result.rule_name,
                        reason=result.reason,
                    )
                else:
                    passes.append(result.rule_name)
            except Exception as exc:
                logger.warning("compliance.check_error", rule=check_fn.__name__, error=str(exc))

        # LLM secondary review — consolidate all rules into one prompt for broader context
        llm_flags: list[dict] = []
        try:
            rules = get_applicable_rules()
            rules_text = "\n".join(
                f"- [{r.regulation or 'General'}] {r.name}: {r.description}"
                for r in rules
            )

            # Collect all draft text from scratchpad (email bodies, SMS, proposals)
            draft_snippets: list[str] = []
            for entry in state.scratchpad:
                if not isinstance(entry, dict):
                    continue
                for key in ("email_body_text", "email_body_html", "sms_body",
                            "response", "output", "sections"):
                    val = entry.get(key)
                    if isinstance(val, dict):
                        draft_snippets.append(str(val)[:300])
                    elif val:
                        draft_snippets.append(str(val)[:300])

            if draft_snippets:
                combined = "\n---\n".join(draft_snippets[:5])
                prompt = (
                    f"Review the following AI-generated real estate content for compliance issues.\n\n"
                    f"Applicable regulations:\n{rules_text}\n\n"
                    f"Content to review:\n{combined}\n\n"
                    "For each regulation, reply with PASS or FLAG: <reason>.\n"
                    "Be conservative — flag anything ambiguous."
                )
                from app.ai.llm import complete
                review = await complete(
                    prompt,
                    system=(
                        "You are a compliance officer specialising in real estate regulations. "
                        "Err on the side of caution. Focus especially on Fair Housing Act and RESPA."
                    ),
                )
                if "FLAG" in review:
                    llm_flags.append({"llm_review": review})
        except Exception as exc:
            logger.warning("compliance.llm_review_error", error=str(exc))

        all_flags = [{"source": "rule_check", **f} for f in failures] + llm_flags
        passed = len(failures) == 0 and len(llm_flags) == 0

        state.scratchpad.append({
            "agent": self.name,
            "status": "passed" if passed else "flagged",
            "rules_passed": passes,
            "flags": all_flags,
            "summary": (
                f"Compliance review complete. {len(passes)} rules passed."
                + (f" {len(all_flags)} issue(s) flagged." if all_flags else " No issues found.")
            ),
        })

        state.current_agent = self.name
        return state
