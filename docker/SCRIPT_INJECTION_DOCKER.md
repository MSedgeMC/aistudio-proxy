# Script Injection Configuration (Docker)

## Overview

This guide explains how to configure script injection (Tampermonkey-style userscripts) when running aistudio-proxy in Docker.

## Quick Start

### 1. Basic Configuration

```bash
# Enter the docker directory
cd docker

# Copy the config template
cp .env.docker .env

# Edit the config file
nano .env
```

Enable script injection:

```bash
SCRIPT_INJECTION_ENABLED=true
```

The default script is used (model data is parsed directly from the script).

### 2. Start the Container

```bash
docker compose up -d

# Check logs to confirm script injection status
docker compose logs -f
```

## Custom Configuration

### Method 1: Edit the default script (requires rebuild)

1. Edit the default script file (`browser_utils/more_models.js`)
2. Rebuild and restart the container:

```bash
docker compose build
docker compose up -d
```

### Method 2: Mount a custom script

1. Create your custom script file (e.g., `browser_utils/my_script.js`)
2. Edit `docker-compose.yml`, uncomment and modify the volumes section:

```yaml
volumes:
  - ../browser_utils/my_script.js:/app/browser_utils/more_models.js:ro
```

3. Restart the service:

```bash
docker compose restart
```

### Method 3: Environment variable configuration

1. Change the path in `.env`:

```bash
USERSCRIPT_PATH=browser_utils/custom_script.js
```

2. Create the corresponding script file in `browser_utils/`
3. Restart the container to apply changes

## Verifying Script Injection

### Check logs

```bash
docker compose logs ai-studio-proxy | grep -i inject
docker compose logs -f
```

### Check inside the container

```bash
docker compose exec ai-studio-proxy /bin/bash
ls -la /app/browser_utils/*.js
exit
```

## Troubleshooting

### Script injection fails

- Check the log output for injection-related errors
- Verify the script file path is correct and the file is readable inside the container

### Script file invalid

- Validate JavaScript syntax on the host before mounting:

```bash
node --check browser_utils/my_script.js
```

### Disable script injection

```bash
# In docker/.env
SCRIPT_INJECTION_ENABLED=false

# Restart the container
docker compose restart
```

## Advanced Configuration

### Multi-environment configuration

```bash
# Development
cp .env.docker .env.dev
nano .env.dev

# Production
cp .env.docker .env.prod
nano .env.prod
```

Start with a specific environment file:

```bash
docker compose --env-file .env.dev up -d
```

## Notes

- The default userscript is `browser_utils/more_models.js`
- Model data is parsed directly from the userscript file; no separate model config file is needed
- Changes to `.env` or mounted scripts require a container restart (or rebuild for baked-in changes)
