"""Tests for health / ops endpoints."""
import pytest


@pytest.mark.asyncio
async def test_live(client):
    r = await client.get("/live")
    assert r.status_code == 200
    assert r.json() == {"status": "live"}


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_ready_db_up(client):
    """With in-memory SQLite, DB should be reachable."""
    r = await client.get("/ready")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ready"
    assert data["db"] == "ok"
