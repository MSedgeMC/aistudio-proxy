"""
Integration tests for browser_utils/model_management.py and api_utils/model_switching.py.

These tests verify lock hierarchy and concurrent model switching behavior with REAL locks:
- Uses REAL asyncio.Lock from server_state
- Mocks ONLY external boundaries (browser, page)
- Verifies actual concurrency control and serialization

Focus: Ensure model_switching_lock serializes model switches and params_cache_lock is properly nested.
"""

import asyncio
from typing import cast
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from api_utils.context_types import RequestContext


@pytest.mark.integration
@pytest.mark.asyncio
async def test_concurrent_model_switches_serialized(real_server_state):
    """
    :
    : model_switching_lock
    """
    from api_utils.model_switching import handle_model_switching

    execution_order = []

    async def mock_switch_model(page, model_id, req_id):
        execution_order.append(f"start_{req_id}")
        await asyncio.sleep(0.1)
        execution_order.append(f"end_{req_id}")
        return True

    real_server_state.current_ai_studio_model_id = "gemini-1.5-pro"

    # #
    def create_context(model_id):
        return cast(
            RequestContext,
            {
                "needs_model_switching": True,
                "model_id_to_use": model_id,
                "page": AsyncMock(),
                "logger": MagicMock(),
                "model_switching_lock": real_server_state.model_switching_lock,
                "model_actually_switched": False,
                "current_ai_studio_model_id": "gemini-1.5-pro",
            },
        )

    context1 = create_context("gemini-2.0-flash")
    context2 = create_context("gemini-1.5-flash")

    with patch("browser_utils.switch_ai_studio_model", side_effect=mock_switch_model):
        task1 = asyncio.create_task(handle_model_switching("req1", context1))
        task2 = asyncio.create_task(handle_model_switching("req2", context2))
        await asyncio.gather(task1, task2)

    # #
    assert len(execution_order) == 4

    # #
    first_end_idx = min(
        execution_order.index("end_req1"), execution_order.index("end_req2")
    )
    first_end_req = execution_order[first_end_idx].split("_")[1]
    first_start_idx = execution_order.index(f"start_{first_end_req}")
    assert first_start_idx < first_end_idx

    # #
    second_req = "req2" if first_end_req == "req1" else "req1"
    second_start_idx = execution_order.index(f"start_{second_req}")
    assert second_start_idx >= first_end_idx

    # #
    assert context1["model_actually_switched"] is True
    assert context2["model_actually_switched"] is True


@pytest.mark.integration
@pytest.mark.asyncio
async def test_model_switch_invalidates_param_cache(real_server_state):
    """
    :
    : handle_parameter_cache
    """
    from api_utils.model_switching import handle_parameter_cache

    # #
    page_params_cache = {
        "last_known_model_id_for_params": "gemini-1.5-pro",
        "temperature": 0.7,
        "max_tokens": 1024,
    }

    context = cast(
        RequestContext,
        {
            "logger": MagicMock(),
            "params_cache_lock": real_server_state.params_cache_lock,
            "page_params_cache": page_params_cache,
            "current_ai_studio_model_id": "gemini-2.0-flash",
            "model_actually_switched": True,
        },
    )

    # #
    await handle_parameter_cache("req1", context)

    # #
    assert len(page_params_cache) == 1
    assert page_params_cache["last_known_model_id_for_params"] == "gemini-2.0-flash"
    assert "temperature" not in page_params_cache
    assert "max_tokens" not in page_params_cache


@pytest.mark.integration
@pytest.mark.asyncio
async def test_param_cache_waits_for_model_switch(real_server_state):
    """
    :
    : params_cache_lock  model_switching_lock

    : processing_lock > model_switching_lock > params_cache_lock
    """
    from api_utils.model_switching import handle_model_switching, handle_parameter_cache

    execution_order = []

    # Mock page #
    mock_page = AsyncMock()
    mock_logger = MagicMock()

    # Mock #
    async def mock_switch_model(page, model_id, req_id):
        execution_order.append("model_switch_start")
        await asyncio.sleep(0.1)
        execution_order.append("model_switch_end")
        return True

    # #
    real_server_state.current_ai_studio_model_id = "gemini-1.5-pro"

    # #
    switch_context = cast(
        RequestContext,
        {
            "needs_model_switching": True,
            "model_id_to_use": "gemini-2.0-flash",
            "page": mock_page,
            "logger": mock_logger,
            "model_switching_lock": real_server_state.model_switching_lock,
            "model_actually_switched": False,
            "current_ai_studio_model_id": "gemini-1.5-pro",
        },
    )

    cache_context = cast(
        RequestContext,
        {
            "logger": mock_logger,
            "params_cache_lock": real_server_state.params_cache_lock,
            "page_params_cache": {
                "last_known_model_id_for_params": "gemini-1.5-pro",
                "temperature": 0.7,
            },
            "current_ai_studio_model_id": "gemini-2.0-flash",
            "model_actually_switched": True,
        },
    )

    async def cache_handler():
        execution_order.append("cache_handler_start")
        await handle_parameter_cache("req1", cache_context)
        execution_order.append("cache_handler_end")

    with patch(
        "browser_utils.switch_ai_studio_model",
        side_effect=mock_switch_model,
    ):
        # #
        # #
        task1 = asyncio.create_task(handle_model_switching("req1", switch_context))

        # #
        await asyncio.sleep(0.01)
        task2 = asyncio.create_task(cache_handler())

        await asyncio.gather(task1, task2)

    # #
    # #
    # #
    assert (
        cache_context["page_params_cache"]["last_known_model_id_for_params"]
        == "gemini-2.0-flash"
    )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_model_switch_no_change_skips_operation(real_server_state):
    """
    :
    : model_switching_lock  switch_ai_studio_model
    """
    from api_utils.model_switching import handle_model_switching

    mock_page = AsyncMock()
    mock_logger = MagicMock()

    # #
    real_server_state.current_ai_studio_model_id = "gemini-1.5-pro"

    context = cast(
        RequestContext,
        {
            "needs_model_switching": True,
            "model_id_to_use": "gemini-1.5-pro",
            "page": mock_page,
            "logger": mock_logger,
            "model_switching_lock": real_server_state.model_switching_lock,
            "model_actually_switched": False,
            "current_ai_studio_model_id": "gemini-1.5-pro",
        },
    )

    with patch("browser_utils.switch_ai_studio_model") as mock_switch:
        await handle_model_switching("req1", context)

        # #
        mock_switch.assert_not_called()
        # #
        assert context["model_actually_switched"] is False


@pytest.mark.integration
@pytest.mark.asyncio
async def test_model_switch_failure_raises_error(real_server_state):
    """
    :  HTTP 422
    : switch_ai_studio_model  False
    """
    from api_utils.model_switching import handle_model_switching
    from models.exceptions import HTTPException

    mock_page = AsyncMock()
    mock_logger = MagicMock()

    real_server_state.current_ai_studio_model_id = "gemini-1.5-pro"

    context = cast(
        RequestContext,
        {
            "needs_model_switching": True,
            "model_id_to_use": "gemini-2.0-flash",
            "page": mock_page,
            "logger": mock_logger,
            "model_switching_lock": real_server_state.model_switching_lock,
            "model_actually_switched": False,
            "current_ai_studio_model_id": "gemini-1.5-pro",
        },
    )

    with patch("browser_utils.switch_ai_studio_model", return_value=False):
        # #
        with pytest.raises(HTTPException) as exc_info:
            await handle_model_switching("req1", context)

        assert exc_info.value.status_code == 422
        assert "gemini-2.0-flash" in exc_info.value.detail


@pytest.mark.integration
@pytest.mark.asyncio
async def test_three_concurrent_model_switches(real_server_state):
    """
    :
    : model_switching_lock
    """
    from api_utils.model_switching import handle_model_switching

    execution_log = []

    async def mock_switch(page, model_id, req_id):
        execution_log.append(f"{req_id}_start")
        await asyncio.sleep(0.05)
        execution_log.append(f"{req_id}_end")
        return True

    real_server_state.current_ai_studio_model_id = "base-model"

    contexts = [
        cast(
            RequestContext,
            {
                "needs_model_switching": True,
                "model_id_to_use": f"model-{i}",
                "page": AsyncMock(),
                "logger": MagicMock(),
                "model_switching_lock": real_server_state.model_switching_lock,
                "model_actually_switched": False,
                "current_ai_studio_model_id": "base-model",
            },
        )
        for i in range(1, 4)
    ]

    with patch("browser_utils.switch_ai_studio_model", side_effect=mock_switch):
        tasks = [
            asyncio.create_task(handle_model_switching(f"req{i}", contexts[i - 1]))
            for i in range(1, 4)
        ]

        await asyncio.gather(*tasks)

    # #
    assert len(execution_log) == 6

    # #
    for i in range(1, 4):
        start_idx = execution_log.index(f"req{i}_start")
        end_idx = execution_log.index(f"req{i}_end")
        assert start_idx < end_idx

        # #
        between_events = execution_log[start_idx + 1 : end_idx]
        other_req_events = [e for e in between_events if not e.startswith(f"req{i}")]
        assert len(other_req_events) == 0, f" req{i} "


@pytest.mark.integration
@pytest.mark.asyncio
async def test_param_cache_cleared_on_model_change_detection(real_server_state):
    """
    : ID model_actually_switched
    :
    """
    from api_utils.model_switching import handle_parameter_cache

    page_params_cache = {
        "last_known_model_id_for_params": "old-model",
        "temperature": 0.9,
        "top_p": 0.95,
    }

    context = cast(
        RequestContext,
        {
            "logger": MagicMock(),
            "params_cache_lock": real_server_state.params_cache_lock,
            "page_params_cache": page_params_cache,
            "current_ai_studio_model_id": "new-model",
            "model_actually_switched": False,
        },
    )

    await handle_parameter_cache("req1", context)

    # #
    assert page_params_cache["last_known_model_id_for_params"] == "new-model"
    assert "temperature" not in page_params_cache
    assert "top_p" not in page_params_cache


@pytest.mark.integration
@pytest.mark.asyncio
async def test_param_cache_preserved_when_model_unchanged(real_server_state):
    """
    :
    :
    """
    from api_utils.model_switching import handle_parameter_cache

    page_params_cache = {
        "last_known_model_id_for_params": "gemini-1.5-pro",
        "temperature": 0.7,
        "max_tokens": 2048,
    }

    context = cast(
        RequestContext,
        {
            "logger": MagicMock(),
            "params_cache_lock": real_server_state.params_cache_lock,
            "page_params_cache": page_params_cache,
            "current_ai_studio_model_id": "gemini-1.5-pro",
            "model_actually_switched": False,
        },
    )

    await handle_parameter_cache("req1", context)

    # #
    assert page_params_cache["last_known_model_id_for_params"] == "gemini-1.5-pro"
    assert page_params_cache["temperature"] == 0.7
    assert page_params_cache["max_tokens"] == 2048
    assert len(page_params_cache) == 3
