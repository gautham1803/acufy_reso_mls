"""Universal compliance rules applied to every agent run."""
from __future__ import annotations


class UniversalRulePack:
    """Metadata descriptor for the built-in universal rule pack."""
    id = "universal"
    version = "1.0"
    description = "TCPA, CAN-SPAM, anti-discrimination, PII, and honesty rules applied to every run"

import re
from uuid import UUID

from app.ai.types import AgentState
from app.ai.compliance.registry import RuleResult

# ── TCPA: query real DB consent ────────────────────────────────────────────────

async def check_tcpa_consent(state: AgentState) -> RuleResult:
    """Block SMS actions if the contact has not given TCPA consent in the DB."""
    actions = state.proposed_actions or []
    has_sms = any(a.get("type") == "send_sms" for a in actions)
    if not has_sms:
        return RuleResult(passed=True, reason="No SMS action", rule_name="TCPA_SMS_CONSENT")

    contact_id_str = (state.context or {}).get("contact_id")
    team_id_str = str(state.team_id)

    if not contact_id_str:
        return RuleResult(
            passed=False,
            reason="SMS action proposed but no contact_id in context — cannot verify TCPA consent",
            rule_name="TCPA_SMS_CONSENT",
        )

    try:
        from sqlalchemy import select
        from app.core.db import get_tenant_db
        from app.models.contact import Contact

        team_uuid = UUID(team_id_str)
        contact_uuid = UUID(contact_id_str)

        async for session in get_tenant_db(team_uuid):
            row = await session.execute(
                select(Contact.consent_sms).where(
                    Contact.id == contact_uuid,
                    Contact.team_id == team_uuid,
                    Contact.deleted_at.is_(None),
                )
            )
            consent_sms = row.scalar_one_or_none()
            break

        if not consent_sms:
            return RuleResult(
                passed=False,
                reason=f"Contact {contact_id_str} has not given TCPA SMS consent",
                rule_name="TCPA_SMS_CONSENT",
            )
        return RuleResult(passed=True, reason="TCPA SMS consent verified", rule_name="TCPA_SMS_CONSENT")

    except Exception as exc:
        return RuleResult(
            passed=False,
            reason=f"TCPA consent check failed: {exc}",
            rule_name="TCPA_SMS_CONSENT",
        )


# ── CAN-SPAM: outbound email must include unsubscribe mechanism ────────────────

_UNSUBSCRIBE_PATTERN = re.compile(
    r"unsubscribe|opt.?out|remove.*from.*list|manage.*preferences",
    re.IGNORECASE,
)


async def check_can_spam(state: AgentState) -> RuleResult:
    """Ensure every outbound marketing email contains an unsubscribe link/text."""
    actions = state.proposed_actions or []
    email_actions = [a for a in actions if a.get("type") == "send_email"]
    if not email_actions:
        return RuleResult(passed=True, reason="No email action", rule_name="CAN_SPAM")

    for action in email_actions:
        body = str(action.get("body_html") or action.get("body_text") or "")
        if not _UNSUBSCRIBE_PATTERN.search(body):
            subject = action.get("subject", "(no subject)")
            return RuleResult(
                passed=False,
                reason=(
                    f'Email "{subject}" is missing an unsubscribe mechanism '
                    f"as required by CAN-SPAM Act §5(a)(5)"
                ),
                rule_name="CAN_SPAM",
            )

    return RuleResult(passed=True, reason="CAN-SPAM unsubscribe requirement met", rule_name="CAN_SPAM")


# ── Anti-discrimination: LLM screen for protected-class language ───────────────

_PROTECTED_CLASS_TERMS = re.compile(
    r"\b(race|color|religion|sex|national origin|age|disability|"
    r"gender|sexual orientation|marital status|pregnancy|ethnicity|"
    r"veteran status)\b",
    re.IGNORECASE,
)


async def check_anti_discrimination(state: AgentState) -> RuleResult:
    """Flag draft content that references protected characteristics in decision-making."""
    if not state.scratchpad:
        return RuleResult(passed=True, reason="No output yet", rule_name="ANTI_DISCRIMINATION")

    # Aggregate all agent output text from scratchpad
    full_output = " ".join(
        str(entry.get("output", "") or entry.get("error", ""))
        for entry in state.scratchpad
        if isinstance(entry, dict)
    )

    # Quick regex pre-screen — if no protected terms found, skip expensive LLM call
    if not _PROTECTED_CLASS_TERMS.search(full_output):
        return RuleResult(passed=True, reason="No protected-class terms detected", rule_name="ANTI_DISCRIMINATION")

    # LLM-based classification only when terms are present
    try:
        import litellm
        from app.core.config import settings as app_settings

        snippet = full_output[:2000]
        prompt = (
            "You are a compliance officer. Determine whether the following AI-generated text "
            "makes any hiring, sales, or business decisions (explicitly or implicitly) based on "
            "protected characteristics such as race, gender, religion, age, disability, sexual "
            "orientation, or national origin.\n\n"
            f"Text:\n{snippet}\n\n"
            "Reply with exactly one word: COMPLIANT or VIOLATION. Then on a new line, "
            "briefly explain (one sentence max)."
        )
        resp = await litellm.acompletion(
            model=app_settings.llm_default_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=60,
            temperature=0,
        )
        response = resp.choices[0].message.content or ""
        first_line = response.strip().splitlines()[0].upper()
        if "VIOLATION" in first_line:
            explanation = response.strip().splitlines()[1] if len(response.strip().splitlines()) > 1 else ""
            return RuleResult(
                passed=False,
                reason=f"Anti-discrimination violation detected: {explanation}",
                rule_name="ANTI_DISCRIMINATION",
            )
    except Exception as exc:
        # If LLM check fails, log but don't hard-block (fail open on LLM errors)
        return RuleResult(
            passed=True,
            reason=f"Anti-discrimination LLM check skipped (error: {exc})",
            rule_name="ANTI_DISCRIMINATION",
        )

    return RuleResult(passed=True, reason="No discrimination detected", rule_name="ANTI_DISCRIMINATION")


# ── PII leakage ────────────────────────────────────────────────────────────────

async def check_pii_leakage(state: AgentState) -> RuleResult:
    if not state.scratchpad:
        return RuleResult(passed=True, reason="No output yet", rule_name="PII_LEAKAGE")

    latest_out = str(state.scratchpad[-1])
    if re.search(r"\b\d{3}-\d{2}-\d{4}\b", latest_out):
        return RuleResult(passed=False, reason="SSN detected in output", rule_name="PII_LEAKAGE")
    return RuleResult(passed=True, reason="Compliant", rule_name="PII_LEAKAGE")


# ── Honesty constraints ────────────────────────────────────────────────────────

async def check_honesty_constraints(state: AgentState) -> RuleResult:
    if not state.scratchpad:
        return RuleResult(passed=True, reason="No output yet", rule_name="HONESTY_CONSTRAINT")

    latest_out = str(state.scratchpad[-1]).lower()
    for phrase in ("i guarantee", "100% promised", "absolutely certain"):
        if phrase in latest_out:
            return RuleResult(
                passed=False,
                reason=f"Banned phrase used: {phrase}",
                rule_name="HONESTY_CONSTRAINT",
            )
    return RuleResult(passed=True, reason="Compliant", rule_name="HONESTY_CONSTRAINT")


# ── Fair Housing Act ───────────────────────────────────────────────────────────

# FHA-protected characteristics that must not appear as decision criteria
_FHA_PROTECTED_TERMS = re.compile(
    r"\b(race|racial|color|religion|religious|sex\b|gender|national origin|"
    r"disability|handicap|familial status|children|families with children|"
    r"ethnicity|ethnic|ancestry)\b",
    re.IGNORECASE,
)

# Coded steering language that implicitly discriminates
_FHA_CODED_LANGUAGE = re.compile(
    r"\b(exclusive(ly)?|desirable neighborhood|up.?and.?coming|transitional area|"
    r"changing neighborhood|integrated|segregated|perfect for (young professionals|families|retirees)|"
    r"ideal for (singles|couples|families)|no children|adults.?only|quiet neighbors)\b",
    re.IGNORECASE,
)


async def check_fair_housing(state: AgentState) -> RuleResult:
    """Flag property communications that reference FHA protected classes or use coded steering language."""
    if not state.scratchpad:
        return RuleResult(passed=True, reason="No output yet", rule_name="FAIR_HOUSING")

    full_output = " ".join(
        str(entry.get("output", "") or entry.get("response", "") or entry.get("error", ""))
        for entry in state.scratchpad
        if isinstance(entry, dict)
    )

    coded_match = _FHA_CODED_LANGUAGE.search(full_output)
    if coded_match:
        return RuleResult(
            passed=False,
            reason=(
                f"Fair Housing Act: potential steering language detected — '{coded_match.group()}'. "
                "Remove language that directs or discourages buyers based on neighborhood demographics."
            ),
            rule_name="FAIR_HOUSING",
        )

    if _FHA_PROTECTED_TERMS.search(full_output):
        # LLM secondary check — context matters (discussing protected class ≠ discriminating)
        try:
            import litellm
            from app.core.config import settings as app_settings

            snippet = full_output[:2000]
            prompt = (
                "You are a Fair Housing Act compliance officer reviewing AI-generated real estate content. "
                "Determine whether the following text makes any property recommendations, "
                "descriptions, or decisions based on protected characteristics under the Fair Housing Act "
                "(race, color, religion, sex, national origin, disability, familial status).\n\n"
                f"Text:\n{snippet}\n\n"
                "Reply with exactly one word: COMPLIANT or VIOLATION. "
                "Then on a new line, briefly explain (one sentence max)."
            )
            resp = await litellm.acompletion(
                model=app_settings.llm_default_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=80,
                temperature=0,
            )
            response = (resp.choices[0].message.content or "").strip()
            first_line = response.splitlines()[0].upper()
            if "VIOLATION" in first_line:
                explanation = response.splitlines()[1] if len(response.splitlines()) > 1 else ""
                return RuleResult(
                    passed=False,
                    reason=f"Fair Housing Act violation: {explanation}",
                    rule_name="FAIR_HOUSING",
                )
        except Exception as exc:
            return RuleResult(
                passed=True,
                reason=f"Fair Housing LLM check skipped (error: {exc})",
                rule_name="FAIR_HOUSING",
            )

    return RuleResult(passed=True, reason="No Fair Housing issues detected", rule_name="FAIR_HOUSING")


# ── RESPA ──────────────────────────────────────────────────────────────────────

_RESPA_KICKBACK_TERMS = re.compile(
    r"\b(referral fee|kickback|fee.?sharing|split.*commission|"
    r"guaranteed (rate|apr|interest rate)|locked.?in rate|rate is (confirmed|approved))\b",
    re.IGNORECASE,
)


async def check_respa_disclosure(state: AgentState) -> RuleResult:
    """Flag RESPA violations: undisclosed referral fees, kickbacks, or guaranteed loan terms."""
    if not state.scratchpad:
        return RuleResult(passed=True, reason="No output yet", rule_name="RESPA_DISCLOSURE")

    full_output = " ".join(
        str(entry.get("output", "") or entry.get("response", "") or entry.get("error", ""))
        for entry in state.scratchpad
        if isinstance(entry, dict)
    )

    match = _RESPA_KICKBACK_TERMS.search(full_output)
    if match:
        return RuleResult(
            passed=False,
            reason=(
                f"RESPA compliance issue: prohibited language detected — '{match.group()}'. "
                "Do not reference undisclosed fees or guarantee specific loan terms."
            ),
            rule_name="RESPA_DISCLOSURE",
        )

    return RuleResult(passed=True, reason="No RESPA issues detected", rule_name="RESPA_DISCLOSURE")
