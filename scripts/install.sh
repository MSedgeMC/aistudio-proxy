#!/bin/bash

# aistudio-proxy one-click install script (macOS/Linux)
# Uses Poetry for dependency management

set -e

# Color definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Log functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check whether a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check the Python version
check_python() {
    log_info "Checking Python version..."
    
    if command_exists python3; then
        PYTHON_CMD="python3"
    elif command_exists python; then
        PYTHON_CMD="python"
    else
        log_error "Python not found. Please install Python 3.9+ first"
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 9 ]); then
        log_error "Python version too old: $PYTHON_VERSION. Python 3.9+ is required"
        exit 1
    fi
    
    log_success "Python version: $PYTHON_VERSION"
}

# Install Poetry
install_poetry() {
    if command_exists poetry; then
        log_success "Poetry is already installed"
        return
    fi
    
    log_info "Installing Poetry..."
    curl -sSL https://install.python-poetry.org | $PYTHON_CMD -
    
    # Add Poetry to PATH
    export PATH="$HOME/.local/bin:$PATH"
    
    if command_exists poetry; then
        log_success "Poetry installed successfully"
    else
        log_error "Poetry installation failed. Please install Poetry manually"
        exit 1
    fi
}

# Clone the project
clone_project() {
    log_info "Cloning the project..."
    
    if [ -d "aistudio-proxy" ]; then
        log_warning "Project directory already exists, skipping clone"
        cd aistudio-proxy
    else
        git clone https://github.com/MSedgeMC/aistudio-proxy.git
        cd aistudio-proxy
        log_success "Project cloned successfully"
    fi
}

# Install dependencies
install_dependencies() {
    log_info "Installing project dependencies..."
    poetry install
    log_success "Dependencies installed successfully"
}

# Download Camoufox
download_camoufox() {
    log_info "Downloading Camoufox browser..."
    poetry run camoufox fetch
    log_success "Camoufox downloaded successfully"
}

# Install Playwright dependencies
install_playwright_deps() {
    log_info "Installing Playwright dependencies..."
    poetry run playwright install-deps firefox || {
        log_warning "Playwright dependency installation failed, core functionality may be affected"
    }
}

# Create the config file
create_config() {
    log_info "Creating the config file..."
    
    if [ ! -f ".env" ] && [ -f ".env.example" ]; then
        cp .env.example .env
        log_success "Config file created successfully"
        log_info "Edit the .env file for personal configuration"
    else
        log_warning "Config file already exists or template is missing"
    fi
}

# Verify the installation
verify_installation() {
    log_info "Verifying installation..."
    
    # Check the Poetry environment
    poetry env info >/dev/null 2>&1 || {
        log_error "Poetry environment verification failed"
        exit 1
    }
    
    # Check key dependencies
    poetry run python -c "import fastapi, playwright, camoufox" || {
        log_error "Key dependency verification failed"
        exit 1
    }
    
    log_success "Installation verified successfully"
}

# Show next steps
show_next_steps() {
    echo
    log_success "Installation complete!"
    echo
    echo "Next steps:"
    echo "1. Enter the project directory: cd aistudio-proxy"
    echo "2. Activate the virtual environment: poetry env activate"
    echo "3. Configure environment variables: nano .env"
    echo "4. First-time auth setup: python launch_camoufox.py --debug"
    echo "5. Daily run: python launch_camoufox.py --headless"
    echo
}

# Main entry point
main() {
    echo "aistudio-proxy one-click install script"
    echo "Modern dependency management with Poetry"
    echo

    check_python
    install_poetry
    clone_project
    install_dependencies
    download_camoufox
    install_playwright_deps
    create_config
    verify_installation
    show_next_steps
}

# Run the main function
main "$@"
