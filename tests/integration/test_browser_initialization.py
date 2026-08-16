"""
Integration tests for browser_utils/initialization/core.py.

These tests verify real browser initialization logic with minimal mocking:
- Uses REAL temp files for auth (no os.path.exists mocking)
- Uses REAL file I/O (storage state selection logic executes)
- Mocks ONLY external I/O (browser.new_context, page.goto, page.locator)

Focus: Test that storage state selection, page discovery, and readiness checks
work correctly with real files and real logic.
"""

import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_storage_state_explicit_exists(temp_auth_file):
    """
    :
    :
    """
    from browser_utils.initialization.core import initialize_page_logic

    # #
    assert temp_auth_file.exists()
    assert os.path.exists(str(temp_auth_file))

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    # Mock #
    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Gemini 1.5 Pro")
    mock_page.locator = MagicMock(return_value=mock_locator)

    # Mock expect_async
    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        # #
        await initialize_page_logic(
            mock_browser, storage_state_path=str(temp_auth_file)
        )

        # #
        call_args = mock_browser.new_context.call_args
        assert call_args is not None
        assert "storage_state" in call_args[1]
        assert call_args[1]["storage_state"] == str(temp_auth_file)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_storage_state_explicit_missing(temp_auth_file_missing):
    """
    :
    :  RuntimeError
    """
    from browser_utils.initialization.core import initialize_page_logic

    # #
    assert not temp_auth_file_missing.exists()
    assert not os.path.exists(str(temp_auth_file_missing))

    mock_browser = AsyncMock()

    with patch.dict("sys.modules", {"server": MagicMock()}):
        # #
        with pytest.raises(RuntimeError, match="Specified auth file does not exist"):
            await initialize_page_logic(
                mock_browser, storage_state_path=str(temp_auth_file_missing)
            )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_headless_auth_exists(temp_auth_file):
    """
    : ACTIVE_AUTH_JSON_PATH
    :
    """
    from browser_utils.initialization.core import initialize_page_logic

    assert temp_auth_file.exists()

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Gemini 2.0 Flash")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict(
            "os.environ",
            {
                "LAUNCH_MODE": "headless",
                "ACTIVE_AUTH_JSON_PATH": str(temp_auth_file),
                "AUTO_AUTH_ROTATION_ON_STARTUP": "false",
            },
        ),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        await initialize_page_logic(mock_browser)

        # #
        call_args = mock_browser.new_context.call_args
        assert call_args[1]["storage_state"] == str(temp_auth_file)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_debug_auth_exists(temp_auth_file):
    """
    : ACTIVE_AUTH_JSON_PATH
    :
    """
    from browser_utils.initialization.core import initialize_page_logic

    assert temp_auth_file.exists()

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict(
            "os.environ",
            {"LAUNCH_MODE": "debug", "ACTIVE_AUTH_JSON_PATH": str(temp_auth_file)},
        ),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        await initialize_page_logic(mock_browser)

        call_args = mock_browser.new_context.call_args
        assert call_args[1]["storage_state"] == str(temp_auth_file)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_debug_auth_missing_falls_back(temp_auth_file_missing):
    """
    : ACTIVE_AUTH_JSON_PATH
    :
    """
    from browser_utils.initialization.core import initialize_page_logic

    assert not temp_auth_file_missing.exists()

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict(
            "os.environ",
            {
                "LAUNCH_MODE": "debug",
                "ACTIVE_AUTH_JSON_PATH": str(temp_auth_file_missing),
            },
        ),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        await initialize_page_logic(mock_browser)

        # #
        call_args = mock_browser.new_context.call_args
        assert "storage_state" not in call_args[1]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_proxy_settings_applied():
    """
    :
    : Mock browser I/O proxy
    """
    from browser_utils.initialization.core import initialize_page_logic

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    proxy_config = {"server": "http://127.0.0.1:8080"}

    # Create mock server state with proper proxy settings

    with (
        patch.dict("os.environ", {"LAUNCH_MODE": "debug"}),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch("api_utils.server_state.state") as mock_state,
    ):
        mock_state.PLAYWRIGHT_PROXY_SETTINGS = proxy_config
        await initialize_page_logic(mock_browser)

        # #
        call_args = mock_browser.new_context.call_args
        assert call_args[1]["proxy"] == proxy_config


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_page_discovery_existing_page():
    """
    :
    : Mock browser I/O
    """
    from browser_utils.initialization.core import initialize_page_logic

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)

    # #
    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_context.pages = [mock_page]

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict("os.environ", {"LAUNCH_MODE": "debug"}),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        page, _ = await initialize_page_logic(mock_browser)

        # #
        assert page is mock_page
        # #
        mock_context.new_page.assert_not_called()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_login_url_transition():
    """
    :  URL  AI Studio URL
    : Mock page.url  URL
    """
    from unittest.mock import PropertyMock

    from browser_utils.initialization.core import initialize_page_logic

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    # #
    type(mock_page).url = PropertyMock(
        side_effect=[
            "https://accounts.google.com/signin",
            "https://aistudio.google.com/prompts/new_chat",
            "https://aistudio.google.com/prompts/new_chat",
            "https://aistudio.google.com/prompts/new_chat",
        ]
    )

    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()
    mock_page.wait_for_url = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict("os.environ", {"LAUNCH_MODE": "debug", "SUPPRESS_LOGIN_WAIT": "0"}),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.core.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch("builtins.input", return_value=""),
        patch("builtins.print"),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        await initialize_page_logic(mock_browser)

        # #
        mock_page.wait_for_url.assert_called()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_model_name_extraction():
    """
    :
    : Mock page.locator
    """
    from browser_utils.initialization.core import initialize_page_logic

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Mock #
    model_name = "Gemini 1.5 Pro Experimental"
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value=model_name)
    mock_page.locator = MagicMock(return_value=mock_locator)

    mock_expect = MagicMock()
    mock_expect.return_value.to_be_visible = AsyncMock()

    with (
        patch.dict("os.environ", {"LAUNCH_MODE": "debug"}),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None
        state.current_ai_studio_model_id = None

        _, is_new_page = await initialize_page_logic(mock_browser)

        # #
        mock_page.locator.assert_called()
        # #
        # ( #


@pytest.mark.integration
@pytest.mark.asyncio
async def test_init_page_readiness_verification():
    """
    :
    : Mock expect_async
    """
    from browser_utils.initialization.core import initialize_page_logic

    mock_browser = AsyncMock()
    mock_context = AsyncMock()
    mock_page = AsyncMock()

    mock_browser.new_context = AsyncMock(return_value=mock_context)
    mock_context.pages = []
    mock_context.new_page = AsyncMock(return_value=mock_page)

    mock_page.url = "https://aistudio.google.com/prompts/new_chat"
    mock_page.is_closed = MagicMock(return_value=False)
    mock_page.goto = AsyncMock()

    # Create locator mock with count() support
    mock_locator = MagicMock()
    mock_locator.count = AsyncMock(return_value=1)  # Element exists
    mock_locator.first = MagicMock()
    mock_locator.first.inner_text = AsyncMock(return_value="Model")
    mock_page.locator = MagicMock(return_value=mock_locator)

    # Mock expect_async #
    mock_expect = MagicMock()
    mock_assertion = MagicMock()
    mock_assertion.to_be_visible = AsyncMock()
    mock_expect.return_value = mock_assertion

    with (
        patch.dict("os.environ", {"LAUNCH_MODE": "debug"}),
        patch("browser_utils.initialization.core.expect_async", mock_expect),
        patch("playwright.async_api.expect", mock_expect),
        patch(
            "browser_utils.initialization.core.setup_network_interception_and_scripts",
            new_callable=AsyncMock,
        ),
        patch("browser_utils.initialization.core.setup_debug_listeners"),
        patch(
            "browser_utils.initialization.auth.wait_for_model_list_and_handle_auth_save",
            new_callable=AsyncMock,
        ),
        patch.dict("sys.modules", {"server": MagicMock()}),
    ):
        from api_utils.server_state import state

        state.PLAYWRIGHT_PROXY_SETTINGS = None

        await initialize_page_logic(mock_browser)

        # #
        mock_expect.assert_called()
        # #
        mock_assertion.to_be_visible.assert_called()
