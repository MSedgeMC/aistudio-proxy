"""Tests for browser_utils/auth_rotation.py round-robin selection."""

import os
import time
from datetime import datetime, timedelta

import pytest
from unittest.mock import patch

from browser_utils import auth_rotation


@pytest.fixture(autouse=True)
def _isolate_state(tmp_path):
    """Isolate cooldown state and profile dirs."""
    base = str(tmp_path / "auth_profiles")
    with patch("browser_utils.auth_rotation._COOLDOWN_PROFILES", {}), patch(
        "browser_utils.auth_rotation.SAVED_AUTH_DIR", os.path.join(base, "saved")
    ), patch(
        "browser_utils.auth_rotation.ACTIVE_AUTH_DIR", os.path.join(base, "active")
    ):
        yield


def _write_profile(directory: str, name: str, content: str = "{}") -> str:
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return os.path.abspath(path)


def _reset_state_profile():
    from api_utils.server_state import state

    state.current_auth_profile_path = None


class TestRoundRobinSelection:
    def test_selects_next_profile_in_sorted_order(self, tmp_path):
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        _write_profile(saved_dir, "alpha.json")
        _write_profile(saved_dir, "bravo.json")
        _write_profile(saved_dir, "charlie.json")

        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = os.path.join(
                saved_dir, "alpha.json"
            )
            with patch(
                "browser_utils.auth_rotation.get_profile_usage", return_value=0
            ):
                selected = auth_rotation._get_next_profile_round_robin()
                assert os.path.basename(selected) == "bravo.json"

    def test_cycles_past_current_to_later_profiles(self, tmp_path):
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        _write_profile(saved_dir, "alpha.json")
        _write_profile(saved_dir, "bravo.json")
        _write_profile(saved_dir, "charlie.json")

        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = os.path.join(
                saved_dir, "bravo.json"
            )
            selected = auth_rotation._get_next_profile_round_robin()
            assert os.path.basename(selected) == "charlie.json"

    def test_skips_current_profile(self, tmp_path):
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        _write_profile(saved_dir, "alpha.json")
        _write_profile(saved_dir, "bravo.json")

        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = os.path.join(
                saved_dir, "alpha.json"
            )
            selected = auth_rotation._get_next_profile_round_robin()
            assert os.path.basename(selected) == "bravo.json"
            assert os.path.basename(selected) != "alpha.json"

    def test_returns_none_when_no_profiles(self, tmp_path):
        _reset_state_profile()
        empty_dir = os.path.join(str(tmp_path / "empty"))
        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = None
            with patch(
                "browser_utils.auth_rotation.glob.glob", return_value=[]
            ):
                assert auth_rotation._get_next_profile_round_robin() is None

    def test_falls_back_to_smart_when_only_current_exists(self, tmp_path):
        """With only the current profile present, smart selection fallback is used."""
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        current = _write_profile(saved_dir, "alpha.json")

        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = current
            with patch(
                "browser_utils.auth_rotation._get_next_profile",
                return_value=current,
            ):
                selected = auth_rotation._get_next_profile_round_robin()
                assert selected == current

    def test_skips_profiles_in_cooldown(self, tmp_path):
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        alpha = _write_profile(saved_dir, "alpha.json")
        _write_profile(saved_dir, "bravo.json")
        _write_profile(saved_dir, "charlie.json")

        future_ts = (datetime.now() + timedelta(minutes=30)).timestamp()
        cooldown = {alpha: {"global": future_ts}}

        with patch(
            "browser_utils.auth_rotation._COOLDOWN_PROFILES", cooldown
        ):
            with patch("browser_utils.auth_rotation.state") as mock_state:
                mock_state.current_auth_profile_path = None
                selected = auth_rotation._get_next_profile_round_robin()
                assert os.path.basename(selected) in ("bravo.json", "charlie.json")
                assert os.path.basename(selected) != "alpha.json"

    def test_ignores_expired_cooldowns(self, tmp_path):
        _reset_state_profile()
        saved_dir = os.path.join(str(tmp_path / "auth_profiles" / "saved"))
        alpha = _write_profile(saved_dir, "alpha.json")

        past_ts = (datetime.now() - timedelta(minutes=30)).timestamp()
        cooldown = {alpha: {"global": past_ts}}

        with patch(
            "browser_utils.auth_rotation._COOLDOWN_PROFILES", cooldown
        ):
            with patch("browser_utils.auth_rotation.state") as mock_state:
                mock_state.current_auth_profile_path = None
                selected = auth_rotation._get_next_profile_round_robin()
                assert os.path.basename(selected) == "alpha.json"

    def test_scan_orders_saved_then_active_then_emergency(self, tmp_path):
        _reset_state_profile()
        base = str(tmp_path / "auth_profiles")
        _write_profile(os.path.join(base, "saved"), "saved_a.json")
        _write_profile(os.path.join(base, "active"), "active_a.json")
        _write_profile(os.path.join(base, "emergency"), "emerg_a.json")

        with patch("browser_utils.auth_rotation.state") as mock_state:
            mock_state.current_auth_profile_path = None
            selected = auth_rotation._get_next_profile_round_robin()
            assert os.path.basename(selected) == "active_a.json"
