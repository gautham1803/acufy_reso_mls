"""Unit tests — arq WorkerSettings structure (no DB, no Redis required)."""
from __future__ import annotations

import pytest


@pytest.mark.unit
def test_worker_settings_has_functions():
    from app.workers.main import WorkerSettings

    names = [f.__name__ for f in WorkerSettings.functions]
    expected = {
        "enrich_contact",
        "process_document",
        "nurture_sweep",
        "calendar_sync",
        "send_approved_message",
        "process_consent_revocation",
        "process_csv_import",
        "pipeline_sweep",
    }
    assert set(names) == expected


@pytest.mark.unit
def test_worker_settings_redis_settings_is_instance():
    """arq reads redis_settings as a class attribute — must NOT be a property."""
    from arq.connections import RedisSettings
    from app.workers.main import WorkerSettings

    rs = WorkerSettings.redis_settings
    assert isinstance(rs, RedisSettings), (
        f"redis_settings must be a RedisSettings instance, got {type(rs)}"
    )


@pytest.mark.unit
def test_worker_settings_queue_name_set():
    from app.workers.main import WorkerSettings
    from app.core.config import settings

    assert WorkerSettings.queue_name == settings.arq_queue_name
    assert isinstance(WorkerSettings.queue_name, str)
    assert len(WorkerSettings.queue_name) > 0


@pytest.mark.unit
def test_worker_settings_max_jobs_positive():
    from app.workers.main import WorkerSettings

    assert isinstance(WorkerSettings.max_jobs, int)
    assert WorkerSettings.max_jobs > 0


@pytest.mark.unit
def test_worker_settings_has_startup_shutdown():
    from app.workers.main import WorkerSettings
    import asyncio

    assert callable(WorkerSettings.on_startup)
    assert callable(WorkerSettings.on_shutdown)
    assert asyncio.iscoroutinefunction(WorkerSettings.on_startup)
    assert asyncio.iscoroutinefunction(WorkerSettings.on_shutdown)


@pytest.mark.unit
def test_all_job_functions_are_coroutines():
    import asyncio
    from app.workers.main import WorkerSettings

    for fn in WorkerSettings.functions:
        assert asyncio.iscoroutinefunction(fn), f"{fn.__name__} must be async"


@pytest.mark.unit
def test_send_approved_message_uses_agent_model():
    """Ensure send_approved_message imports AgentApproval, not a non-existent model."""
    import inspect
    from app.workers.jobs import send_approved_message

    src = inspect.getsource(send_approved_message)
    assert "AgentApproval" in src
    assert "MessageApproval" not in src
    assert "draft_content" in src
    assert "action_type" in src
    assert "expires_at" in src
