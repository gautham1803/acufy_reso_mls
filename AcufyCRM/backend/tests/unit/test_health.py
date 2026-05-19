"""Unit tests — health endpoint."""
from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.unit
async def test_health_returns_ok(client: AsyncClient) -> None:
    """GET /health should return 200 with status: ok."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


@pytest.mark.unit
async def test_health_env_field(client: AsyncClient) -> None:
    """GET /health should include the env field."""
    response = await client.get("/health")
    assert "env" in response.json()
