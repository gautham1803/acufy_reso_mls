from .registry import ComplianceRegistry, RuleResult
from .universal import (
    check_tcpa_consent,
    check_can_spam,
    check_anti_discrimination,
    check_pii_leakage,
    check_honesty_constraints,
)


def get_compliance_registry() -> ComplianceRegistry:
    registry = ComplianceRegistry()
    registry.register(check_tcpa_consent)
    registry.register(check_can_spam)
    registry.register(check_anti_discrimination)
    registry.register(check_pii_leakage)
    registry.register(check_honesty_constraints)
    return registry
