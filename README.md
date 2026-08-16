# aistudio-proxy

aistudio-proxy turns Google AI Studio's web interface into an OpenAI-compatible API. It drives the browser with Camoufox (an anti-fingerprinting Firefox build) and Playwright, so you can use Google's free Gemini models from any OpenAI-compatible client.

## Features

- **OpenAI-compatible API** — `/v1/chat/completions` and `/v1/models` endpoints work with OpenAI SDKs, Open WebUI, and other tools
- **Streaming and non-streaming** — SSE streaming with a dedicated low-latency streaming proxy
- **All free Gemini models** — Gemini 3.7 Flash, 3.6 Flash, 3.5 Flash, 3.5 Flash Lite, 3 Flash Preview, 3.1 Pro Preview, and 3.1 Flash Lite
- **Thinking level control** — pass `thinking_level` for Gemini 3.x models (e.g. `minimal`, `low`, `medium`, `high`)
- **Native function calling** — OpenAI-style `tools`/`tool_calls` via AI Studio's built-in function calling
- **Reliable automation** — automatic model switching with retries, page recovery when the browser session wedges, hardened dialog handling, and auth profile rotation on quota limits
- **Anti-fingerprinting** — Camoufox reduces the chance of the browser session being flagged as automated
- **Usage analytics dashboard** — built-in web dashboard at `/` with per-model token charts, request timelines, and recent request history
- **Real-time quota meter** — live token usage tracking against configurable soft/hard limits per model, exposed via `/v1/quota`
- **Proactive profile rotation** — optional round-robin rotation across auth profiles every N requests, independent of quota events
- **Configurable** — everything from the allowed model list to timeouts is set in a single `.env` file
- **Web UI and GUI launcher** — a built-in chat interface at the API root, plus a desktop launcher for configuration and process management
- **Optional API key auth** — OpenAI-compatible Bearer token authentication
- **Docker support** — deployment via Docker Compose on x86_64 and ARM64

## Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.9 | 3.10 / 3.11 |
| Memory | 2 GB | 4 GB |
| OS | Windows / macOS / Linux | — |
| Network | Stable internet access to Google AI Studio | — |
| Tools | [Poetry](https://python-poetry.org/) | Latest |

## Quick Start

### 1. Install and configure

```bash
git clone https://github.com/MSedgeMC/aistudio-proxy.git
cd aistudio-proxy
poetry install
cp .env.example .env
```

Edit `.env` to taste. The default configuration works out of the box; set `AUTO_SAVE_AUTH=true` to persist your AI Studio authentication.

### 2. Install the browser

```bash
poetry shell
playwright install firefox
camoufox fetch
```

### 3. Authenticate and start

```bash
poetry run python launch_camoufox.py --debug
```

Log in to Google in the opened browser window. After authentication, move the generated profile from `auth_profiles/saved/*.json` to `auth_profiles/active/`, then run headless:

```bash
poetry run python launch_camoufox.py --headless
```

### 4. Test the API

```bash
# Health check
curl http://127.0.0.1:2048/health

# Model list
curl http://127.0.0.1:2048/v1/models

# Chat completion (non-streaming)
curl -X POST http://127.0.0.1:2048/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gemini-3.7-flash","messages":[{"role":"user","content":"Hello"}]}'

# Streaming
curl -X POST http://127.0.0.1:2048/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gemini-3.7-flash","messages":[{"role":"user","content":"Tell me a story"}],"stream":true}' \
  --no-buffer
```

Open `http://127.0.0.1:2048/` in a browser for the built-in web chat interface.

### One-click install scripts

**Windows (PowerShell)**

```powershell
iwr -useb https://raw.githubusercontent.com/MSedgeMC/aistudio-proxy/main/scripts/install.ps1 | iex
```

**macOS / Linux**

```bash
curl -sSL https://raw.githubusercontent.com/MSedgeMC/aistudio-proxy/main/scripts/install.sh | bash
```

## Running Modes

| Command | Description |
|---------|-------------|
| `python simple_launcher.py` | GUI launcher |
| `python launch_camoufox.py --headless` | Headless mode for daily use |
| `python launch_camoufox.py` | Normal mode (shows the browser window) |
| `python launch_camoufox.py --debug` | Debug mode for first-time authentication |
| `python launch_camoufox.py --virtual-display` | Virtual display for headless Linux servers |

## Supported Models

All models below are free-tier Gemini models served through AI Studio:

| Model | Thinking Levels |
|-------|-----------------|
| Gemini 3.7 Flash | `minimal`, `low`, `medium`, `high` |
| Gemini 3.6 Flash | `minimal`, `low`, `medium`, `high` |
| Gemini 3.5 Flash | `minimal`, `low`, `medium`, `high` |
| Gemini 3.5 Flash Lite | `minimal`, `low`, `medium`, `high` |
| Gemini 3 Flash Preview | `minimal`, `low`, `medium`, `high` |
| Gemini 3.1 Pro Preview | `low`, `high` |
| Gemini 3.1 Flash Lite | `minimal`, `low`, `medium`, `high` |

To restrict which models are exposed, set `ALLOWED_MODELS` in `.env` (comma-separated). Leave it empty to allow all.

## Configuration

Configuration lives in `.env`. See `.env.example` for the complete list of options with descriptions. Key settings:

| Setting | Description |
|---------|-------------|
| `PORT` | FastAPI service port (default `2048`) |
| `STREAM_PORT` | Streaming proxy port (default `3120`, `0` disables) |
| `UNIFIED_PROXY_CONFIG` | HTTP/HTTPS proxy for accessing AI Studio |
| `ALLOWED_MODELS` | Comma-separated model whitelist |
| `DEFAULT_TEMPERATURE` / `DEFAULT_MAX_OUTPUT_TOKENS` | Default generation parameters |
| `DEFAULT_THINKING_LEVEL_PRO` / `DEFAULT_THINKING_LEVEL_FLASH` | Default thinking levels |
| `FUNCTION_CALLING_MODE` | `auto`, `native`, or `emulated` |
| `AUTO_ROTATE_AUTH_PROFILE` | Rotate auth profiles on quota issues |
| `MODEL_SWITCH_TIMEOUT_SECONDS` | Model switch timeout (default `90`) |
| `AUTO_SAVE_AUTH` | Persist authentication profiles |

## Docker Deployment

```bash
cd docker
cp .env.docker .env
docker compose up -d
docker compose logs -f
```

See [docker/README.md](docker/README.md) and [docker/README-Docker.md](docker/README-Docker.md) for details.

## Using With OpenAI-Compatible Clients

Example with **Open WebUI**:

1. Open Open WebUI and go to Settings → Connection
2. Click "Add Model"
3. **Model Name**: any name, e.g. `aistudio-gemini`
4. **API Base URL**: `http://127.0.0.1:2048/v1`
5. **API Key**: empty or any value
6. Save and start chatting

## How It Works

```
OpenAI-compatible client
        │
        ▼
FastAPI server (port 2048) ──► streaming proxy (port 3120)
        │                              │
        ▼                              ▼
Playwright + Camoufox browser ──► Google AI Studio (web session)
```

The FastAPI server accepts OpenAI-style requests, translates them into AI Studio web actions driven by Playwright, and relays responses back over the streaming proxy. Camoufox provides a hardened, anti-fingerprinting Firefox profile for the session.

## Project Layout

| Path | Purpose |
|------|---------|
| `api_utils/` | FastAPI app, request processing, auth |
| `browser_utils/` | Browser control, script injection, model management |
| `config/` | Shared constants and configuration |
| `stream/` | Streaming proxy server |
| `launcher/` | Launch helpers and port utilities |
| `gui/` | Desktop launcher UI |
| `static/frontend/` | Built-in React web interface |
| `scripts/` | One-click installers |
| `docker/` | Docker Compose deployment |
| `tests/` | Test suite |

## About Camoufox

[Camoufox](https://camoufox.com/) is a Firefox-based browser engineered for anti-fingerprinting, helping the automation session blend in with normal traffic.

## License

[MIT](LICENSE) — Copyright (c) 2026 MSedgeMC. You are free to use, modify, and distribute this software, provided you keep the copyright notice and license text in copies or substantial portions of the code.
