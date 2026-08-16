"""Tests for api_utils/routers/quota.py"""

import asyncio
import json

import pytest

from api_utils.routers import quota as quota_router_module
from api_utils.routers.quota import router


@pytest.fixture(autouse=True)
def _reset_state():
    from config.global_state import GlobalState

    GlobalState.current_profile_model_usage.clear()
    GlobalState.current_profile_exhausted_models.clear()
    GlobalState.IS_QUOTA_EXCEEDED = False
    GlobalState.NEEDS_ROTATION = False
    GlobalState.last_error_type = None
    yield
    GlobalState.current_profile_model_usage.clear()
    GlobalState.current_profile_exhausted_models.clear()
    GlobalState.IS_QUOTA_EXCEEDED = False
    GlobalState.NEEDS_ROTATION = False
    GlobalState.last_error_type = None


def test_router_prefix_and_tags():
    assert router.prefix == "/v1/quota"
    assert router.tags == ["quota"]


def test_quota_status_empty_state():
    async def run():
        response = await quota_router_module.quota_status()
        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["quota_exceeded"] is False
    assert data["needs_rotation"] is False
    assert data["models"] == []
    assert data["total_used_tokens"] == 0
    assert data["soft_limit_tokens"] > 0
    assert data["hard_limit_tokens"] > 0
    assert data["overall_percent"] == 0.0


def test_quota_status_with_model_usage():
    from config.global_state import GlobalState

    GlobalState.current_profile_model_usage["gemini-3.7-flash"] = 100000
    GlobalState.current_profile_model_usage["gemini-3.5-flash"] = 50000

    async def run():
        response = await quota_router_module.quota_status()
        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["total_used_tokens"] == 150000
    assert len(data["models"]) == 2
    by_model = {m["model"]: m for m in data["models"]}
    flash = by_model["gemini-3.7-flash"]
    assert flash["used_tokens"] == 100000
    assert flash["limit_tokens"] > 0
    assert flash["percent"] > 0


def test_quota_status_reflects_exceeded_flag():
    from config.global_state import GlobalState

    GlobalState.IS_QUOTA_EXCEEDED = True
    GlobalState.NEEDS_ROTATION = True
    GlobalState.last_error_type = "QUOTA_EXCEEDED"

    async def run():
        response = await quota_router_module.quota_status()
        return json.loads(response.body)

    data = asyncio.run(run())
    assert data["quota_exceeded"] is True
    assert data["needs_rotation"] is True
    assert data["last_error_type"] == "QUOTA_EXCEEDED"


def test_quota_percent_math():
    from config.global_state import GlobalState

    GlobalState.current_profile_model_usage["model-x"] = 400000

    async def run():
        response = await quota_router_module.quota_status()
        return json.loads(response.body)

    data = asyncio.run(run())
    model = data["models"][0]
    expected = round(400000 / model["limit_tokens"] * 100, 2)
    assert model["percent"] == expected


def test_quota_status_handles_missing_profile():
    from api_utils.server_state import state

    original = getattr(state, "current_auth_profile_path", None)
    state.current_auth_profile_path = None

    async def run():
        response = await quota_router_module.quota_status()
        return json.loads(response.body)

    try:
        data = asyncio.run(run())
        assert data["active_profile"] is None
        assert data["active_profile_usage_tokens"] == 0
    finally:
        state.current_auth_profile_path = original
