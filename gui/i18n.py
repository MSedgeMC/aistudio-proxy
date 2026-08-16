"""
GUI Launcher Internationalization (i18n)

Contains all translations (English).
"""

from typing import Dict

# Current language setting (module-level state)
_current_language = "en"


def get_language() -> str:
    """Get current language code."""
    return _current_language


def set_language(lang_code: str) -> None:
    """Set current language code."""
    global _current_language
    if lang_code == "en":
        _current_language = lang_code


def get_text(key: str, **kwargs) -> str:
    """Get translated text for the given key."""
    try:
        text = TRANSLATIONS[key]
        if kwargs:
            return text.format(**kwargs)
        return text
    except KeyError:
        return f"<{key}>"


# =============================================================================
# All Translations
# =============================================================================
TRANSLATIONS: Dict[str, str] = {
    # Window title
    "title": "🚀 aistudio-proxy",
    # Status messages
    "status_ready": "⚪ Ready",
    "status_running": "🟢 Running",
    "status_stopping": "🟡 Stopping...",
    "status_stopped": "⚪ Stopped",
    "status_error": "🔴 Error",
    # Tabs
    "tab_control": "🎮 Control",
    "tab_accounts": "👤 Accounts",
    "tab_settings": "⚙️ Settings",
    "tab_logs": "📋 Logs",
    # Control tab
    "quick_start": "⚡ Quick Start",
    "account_label": "Account:",
    "mode_label": "Mode:",
    "mode_headless": "Headless",
    "mode_visible": "Visible",
    "btn_start": "▶️ START",
    "btn_stop": "⏹️ STOP",
    "api_info": "🌐 API Info",
    "btn_test": "🔍 Test",
    "btn_open_browser": "🌐 Open in Browser",
    "status_card": "📊 Status",
    "service_stopped": "Service is stopped",
    "service_started": "Service started",
    "pid_label": "PID:",
    # Account tab
    "saved_accounts": "📋 Saved Accounts",
    "btn_add_account": "➕ Add New Account",
    "btn_delete_account": "🗑️ Delete Selected",
    "btn_refresh": "🔄 Refresh",
    "account_details": "ℹ️ Account Details",
    "select_account_hint": "Select an account to see details",
    "file_label": "📁 File:",
    "last_modified": "📅 Last modified:",
    "size_label": "📊 Size:",
    # Settings tab
    "port_settings": "🔌 Port Settings",
    "fastapi_port": "FastAPI Port:",
    "stream_port": "Stream Port:",
    "proxy_settings": "🌍 Proxy Settings",
    "use_proxy": "Use Proxy",
    "proxy_address": "Address:",
    "proxy_example": "Example: http://127.0.0.1:7890",
    "language_settings": "🌐 Language",
    "btn_save_settings": "💾 Save Settings",
    "btn_reset_default": "🔄 Reset to Default",
    # Logs tab
    "btn_clear_logs": "🗑️ Clear",
    "btn_save_logs": "💾 Save to File",
    "btn_open_log_folder": "📂 Open Log File",
    # Dialog messages
    "new_account_title": "New Account",
    "new_account_prompt": "Enter a name for the account\n(e.g.: my_gmail_account):",
    "invalid_filename": "Only letters, numbers, - and _ are allowed!",
    "confirm_delete": "Are you sure you want to delete '{name}'?",
    "confirm_title": "Confirm",
    "warning_title": "Warning",
    "error_title": "Error",
    "success_title": "Success",
    "select_account_warning": "Please select an account to delete",
    "select_account_error": "Please select an account!",
    "service_already_running": "Service is already running!",
    "api_running": "API is running! ✅",
    "api_not_responding": "Could not connect to API.\nIs the service running?",
    "settings_saved": "Settings saved!",
    "reset_confirm": "All settings will be reset to default. Continue?",
    "exit_confirm": "Service is running. Stop and exit?",
    "logs_saved": "Logs saved:",
    "logs_save_error": "Logs could not be saved:",
    "folder_open_error": "Folder could not be opened:",
    "account_delete_error": "Account could not be deleted:",
    "start_error": "Could not start:",
    # Log messages
    "log_ready": "🚀 aistudio-proxy Launcher ready",
    "log_accounts_loaded": "✅ {count} account(s) loaded",
    "log_no_accounts": "⚠️ No saved accounts found",
    "log_adding_account": "🔐 Adding new account: {name}",
    "log_browser_login": "📌 Browser will open, log in to your Google account",
    "log_auto_save": "📌 After logging in, account will be saved automatically",
    "log_account_deleted": "🗑️ Account deleted: {name}",
    "log_testing_api": "🔍 Testing API: {url}",
    "log_api_running": "✅ API is running!",
    "log_api_status": "⚠️ API responded but status code: {code}",
    "log_api_error": "❌ Could not connect to API. Service may not be running.",
    "log_api_test_error": "❌ API test error: {error}",
    "log_settings_saved": "💾 Settings saved",
    "log_settings_reset": "🔄 Settings reset to default",
    "log_checking_ports": "🔍 Checking ports...",
    "log_port_in_use": "🔍 Port {port} is in use, cleaning...",
    "log_pid_terminated": "   ✅ PID {pid} terminated",
    "log_pid_error": "   ❌ PID {pid}: {error}",
    "log_port_still_in_use": "   ❌ Port {port} is still in use!",
    "log_starting": "🚀 Starting: {mode} mode",
    "log_service_started": "✅ Service started (PID: {pid})",
    "log_stopping": "🛑 Stopping...",
    "log_force_closing": "⚠️ Force closing...",
    "log_stopped": "✅ Stopped",
    "log_stop_error": "❌ Stop error: {error}",
    "log_service_ended": "✅ Service ended normally",
    "log_service_error": "⚠️ Service stopped with error: {code}",
    "log_minimized": "📌 Minimized to system tray",
    "log_accounts_refreshed": "🔄 Account list refreshed",
    "log_language_changed": "🌐 Language changed to English",
    "log_config_load_error": "⚠️ Configuration could not be loaded: {error}",
    "log_config_save_error": "⚠️ Configuration could not be saved: {error}",
    "log_logs_saved": "✅ Logs saved: {name}",
    "log_port_pid_error": "⚠️ Could not find port PID: {error}",
    "log_user_cancelled": "❌ User cancelled",
    "log_port_clean_warning": "Some ports could not be cleaned. Continue?",
    # API status
    "api_active": "✅ API is active and responding",
    "api_not_active": "❌ API is not responding",
    # Menu bar
    "menu_file": "File",
    "menu_start_service": "Start Service",
    "menu_stop_service": "Stop Service",
    "menu_exit": "Exit",
    "menu_help": "Help",
    "menu_about": "About",
    "menu_documentation": "Documentation",
    "menu_github": "GitHub Repository",
    # About dialog
    "about_title": "About aistudio-proxy",
    "about_version": "Version:",
    "about_description": "A proxy server that converts Google AI Studio's web interface into an OpenAI-compatible API.",
    "about_credits": "Credits:",
    # Tooltips
    "tooltip_account": "Select the Google account to use for authentication",
    "tooltip_headless": "Run browser in background (no visible window)",
    "tooltip_visible": "Show browser window (useful for debugging)",
    "tooltip_start": "Start the proxy service (Ctrl+S)",
    "tooltip_stop": "Stop the running service (Ctrl+X)",
    "tooltip_test_api": "Test if API is responding",
    "tooltip_copy_url": "Copy API URL to clipboard",
    "tooltip_add_account": "Open browser to log in with a new Google account",
    "tooltip_delete_account": "Delete the selected account",
    "tooltip_fastapi_port": "Port for the OpenAI-compatible API (default: 2048)",
    "tooltip_stream_port": "Port for streaming proxy (default: 3120)",
    "tooltip_proxy": "HTTP proxy for accessing Google (e.g., http://127.0.0.1:7890)",
    # Status bar
    "statusbar_ready": "Ready",
    "statusbar_running": "Running",
    "statusbar_uptime": "Uptime:",
    "statusbar_port": "Port:",
    # Copy
    "copied_to_clipboard": "Copied to clipboard!",
    "btn_copy": "📋 Copy",
    # Empty states
    "no_accounts_title": "No Accounts Found",
    "no_accounts_hint": "Click '➕ Add New Account' to get started",
    # Validation
    "invalid_port": "Invalid port number. Must be between 1 and 65535.",
    "port_conflict": "FastAPI and Stream ports cannot be the same.",
    # Theme settings
    "theme_settings": "🎨 Appearance",
    "theme_mode": "Theme Mode:",
    "theme_dark": "🌙 Dark",
    "theme_light": "☀️ Light",
    "theme_system": "💻 System",
    "log_theme_changed": "🎨 Theme changed to {mode}",
    "tooltip_theme": "Choose your preferred appearance mode",
    # =========================================================================
    # Advanced Settings
    # =========================================================================
    "advanced_settings": "🔧 Advanced Settings",
    "advanced_settings_hint": "Configure .env file settings (click to expand/collapse)",
    "show_advanced": "▶ Show Advanced Settings",
    "hide_advanced": "▼ Hide Advanced Settings",
    # Category names
    "cat_server": "🖥️ Server Configuration",
    "cat_logging": "📝 Logging & Debugging",
    "cat_auth": "🔐 Authentication",
    "cat_cookie": "🍪 Cookie Refresh",
    "cat_browser": "🌐 Browser & Model",
    "cat_api": "⚡ API Defaults",
    "cat_function_calling": "🔧 Function Calling",
    "cat_timeouts": "⏱️ Timeouts",
    "cat_misc": "📦 Miscellaneous",
    # Action buttons
    "btn_apply_env": "💾 Apply Changes",
    "btn_reload_env": "🔄 Reload from File",
    "btn_reset_env": "⚙️ Reset to Defaults",
    "btn_hot_reload": "🔥 Hot Reload",
    # Status messages
    "env_saved": "Environment settings saved to .env",
    "env_save_error": "Failed to save .env file",
    "env_reloaded": "Settings reloaded from .env file",
    "env_reset_confirm": "Reset all advanced settings to defaults? This cannot be undone.",
    "env_reset_done": "Settings reset to defaults",
    "env_unsaved_changes": "You have unsaved changes. Save before continuing?",
    "env_hot_reload_success": "Settings applied via hot reload",
    "env_hot_reload_warning": "Proxy is running. Some settings require restart to take effect.",
    "env_hot_reload_confirm": "Apply settings to running proxy? Some changes may require restart.",
    "env_modified_indicator": "(modified)",
    "env_file_not_found": ".env file not found. Created from template.",
    # Tooltips for settings
    "tooltip_env_port": "Main API server port (default: 2048)",
    "tooltip_env_stream_port": "Streaming proxy port. Set to 0 to disable (default: 3120)",
    "tooltip_env_log_level": "Server log verbosity level",
    "tooltip_env_temperature": "Default sampling temperature (0.0-2.0)",
    "tooltip_env_max_tokens": "Maximum output tokens per request",
    "tooltip_env_auto_rotate": "Automatically switch auth profile when quota exceeded",
    "tooltip_env_quota_soft": "Token count that triggers rotation pending state",
    "tooltip_env_quota_hard": "Token count that triggers immediate rotation",
    "tooltip_env_fc_mode": "Function calling mode: auto (recommended), native, or emulated",
    "tooltip_env_hot_reload": "Apply settings immediately without restart (some settings require restart)",
    # Log messages for advanced settings
    "log_env_loaded": "📁 Advanced settings loaded from .env",
    "log_env_saved": "💾 Advanced settings saved to .env",
    "log_env_hot_reload": "🔥 Hot reload applied: {count} setting(s) updated",
    "log_env_reset": "⚙️ Advanced settings reset to defaults",
}
