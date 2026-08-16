"""Tests for api_utils/routers/usage.py"""

import asyncio

import pytest
from fastapi.responses import JSONResponse

from api_utils.routers import usage as usage_router_module
from api_utils.routers.usage import router


@pytest.fixture(autouse=True)
def _isolate_db(monkeypatch, tmp_path):
    """Point the usage DB at a temp file for each test."""
    import os

    from api_utils.utils_ext import usage_db

    db_path = str(tmp_path / "usage.db")
    monkeypatch.setattr(usage_db, "USAGE_DB_PATH", db_path)
    yield db_path
    for suffix in ("", "-wal", "-shm"):
        p = f"{db_path}{suffix}"
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass


@pytest.fixture(autouse=True)
def _seed_data():
    from api_utils.utils_ext import usage_db

    async def seed():
        await usage_db.log_request(
            req_id="seed1",
            model="gemini-3.7-flash",
            stream=True,
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
        )
        await usage_db.log_request(
            req_id="seed2",
            model="gemini-3.5-flash",
            stream=False,
            prompt_tokens=5,
            completion_tokens=5,
            total_tokens=10,
        )

    asyncio.run(seed())
    yield


def _response_content(response: JSONResponse) -> dict:
    return response.body.decode() if hasattr(response, "body") else {}


def test_router_prefix_and_tags():
    assert router.prefix == "/v1/usage"
    assert router.tags == ["usage"]


def test_summary_endpoint_registered():
    routes = {r.path for r in router.routes}
    assert "/v1/usage/summary" in routes
    assert "/v1/usage/models" in routes
    assert "/v1/usage/timeline" in routes
    assert "/v1/usage/recent" in routes


def test_summary_returns_aggregates():
    async def run():
        response = await usage_router_module.usage_summary(hours=24)
        import json

        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["total_requests"] == 2
    assert data["total_tokens"] == 40
    assert data["streaming_requests"] == 1


def test_usage_by_model_groups_models():
    async def run():
        import json

        response = await usage_router_module.usage_by_model(days=7)
        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["days"] == 7
    assert len(data["models"]) == 2


def test_timeline_returns_buckets():
    async def run():
        import json

        response = await usage_router_module.usage_timeline(
            hours=24, bucket_minutes=60
        )
        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["bucket_minutes"] == 60
    assert len(data["buckets"]) == 25
    total_requests = sum(b["requests"] for b in data["buckets"])
    assert total_requests == 2


def test_recent_returns_records():
    async def run():
        import json

        response = await usage_router_module.usage_recent(limit=10)
        return json.loads(response.body)

    data = asyncio.run(run())
    assert len(data["recent"]) == 2
    assert data["recent"][0]["req_id"] in ("seed1", "seed2")


def test_clear_endpoint_removes_data():
    async def run():
        import json

        response = await usage_router_module.usage_clear()
        cleared = json.loads(response.body)
        after = await usage_router_module.usage_summary(hours=24)
        return cleared, json.loads(after.body)

    cleared, after = asyncio.run(run())
    assert cleared["success"] is True
    assert cleared["deleted_rows"] == 2
    assert after["total_requests"] == 0
