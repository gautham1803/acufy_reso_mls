"""Unit tests — compliance rule registry."""
from __future__ import annotations

import pytest

from app.ai.compliance.registry import get_applicable_rules, get_rules_by_regulation
from app.ai.compliance.universal import UniversalRulePack


@pytest.mark.unit
def test_universal_rules_loaded() -> None:
    """All universal rules should be present in the registry."""
    rules = get_applicable_rules()
    assert len(rules) > 0


@pytest.mark.unit
def test_tcpa_rules_present() -> None:
    tcpa_rules = get_rules_by_regulation("TCPA")
    assert any(r.name == "tcpa_consent_required" for r in tcpa_rules)


@pytest.mark.unit
def test_gdpr_rules_present() -> None:
    gdpr_rules = get_rules_by_regulation("GDPR")
    assert any("gdpr" in r.name for r in gdpr_rules)


@pytest.mark.unit
def test_all_rules_have_severity() -> None:
    for rule in get_applicable_rules():
        assert rule.severity in {"HIGH", "MEDIUM", "LOW"}, f"Invalid severity on {rule.name}"


@pytest.mark.unit
def test_stub_messaging_send_sms() -> None:
    """StubMessagingProvider should log and return a stub ID."""
    import asyncio

    from app.providers.messaging.stub import StubMessagingProvider

    provider = StubMessagingProvider()
    provider.clear()
    result = asyncio.run(provider.send_sms("+15551234567", "Hello"))
    assert result.provider_message_id.startswith("stub-sms-")
    assert len(provider._sms_log) == 1
