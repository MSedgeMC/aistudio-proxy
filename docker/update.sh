#!/bin/bash

# Reusable color variables
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

set -e

echo -e "${GREEN}==> Updating and restarting service...${NC}"

# Get this script's directory and switch to the project root
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
cd "$SCRIPT_DIR/.."

echo -e "${YELLOW}--> Step 1/4: Pulling the latest code...${NC}"
git pull

cd "$SCRIPT_DIR"

echo -e "${YELLOW}--> Step 2/4: Stopping and removing the old container...${NC}"
docker compose down

echo -e "${YELLOW}--> Step 3/4: Building and starting the new container with Docker Compose...${NC}"
docker compose up -d --build

echo -e "${YELLOW}--> Step 4/4: Showing the running container status...${NC}"
docker compose ps

echo -e "${GREEN}==> Update complete!${NC}"
