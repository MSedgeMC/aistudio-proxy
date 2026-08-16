# aistudio-proxy one-click install script (Windows PowerShell)
# Uses Poetry for dependency management

# Strict error handling
$ErrorActionPreference = "Stop"

# Color output helpers
function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

function Log-Info {
    param([string]$Message)
    Write-ColorOutput "[INFO] $Message" "Blue"
}

function Log-Success {
    param([string]$Message)
    Write-ColorOutput "[SUCCESS] $Message" "Green"
}

function Log-Warning {
    param([string]$Message)
    Write-ColorOutput "[WARNING] $Message" "Yellow"
}

function Log-Error {
    param([string]$Message)
    Write-ColorOutput "[ERROR] $Message" "Red"
}

# Check whether a command exists
function Test-Command {
    param([string]$Command)
    try {
        Get-Command $Command -ErrorAction Stop | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# Check the Python version
function Test-Python {
    Log-Info "Checking Python version..."
    
    $pythonCmd = $null
    if (Test-Command "python") {
        $pythonCmd = "python"
    }
    elseif (Test-Command "py") {
        $pythonCmd = "py"
    }
    else {
        Log-Error "Python not found. Please install Python 3.9+ first"
        exit 1
    }
    
    try {
        $pythonVersion = & $pythonCmd --version 2>&1
        $versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
        
        if ($versionMatch) {
            $major = [int]$matches[1]
            $minor = [int]$matches[2]
            
            if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 9)) {
                Log-Error "Python version too old: $pythonVersion. Python 3.9+ is required"
                exit 1
            }
            
            Log-Success "Python version: $pythonVersion"
            return $pythonCmd
        }
        else {
            Log-Error "Could not parse Python version"
            exit 1
        }
    }
    catch {
        Log-Error "Python version check failed: $_"
        exit 1
    }
}

# Install Poetry
function Install-Poetry {
    if (Test-Command "poetry") {
        Log-Success "Poetry is already installed"
        return
    }
    
    Log-Info "Installing Poetry..."
    try {
        (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
        
        # Refresh environment variables
        $env:PATH = [System.Environment]::GetEnvironmentVariable("PATH", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH", "User")
        
        if (Test-Command "poetry") {
            Log-Success "Poetry installed successfully"
        }
        else {
            Log-Error "Poetry installation failed. Please install Poetry manually"
            exit 1
        }
    }
    catch {
        Log-Error "Poetry installation failed: $_"
        exit 1
    }
}

# Clone the project
function Clone-Project {
    Log-Info "Cloning the project..."
    
    if (Test-Path "aistudio-proxy") {
        Log-Warning "Project directory already exists, skipping clone"
        Set-Location "aistudio-proxy"
    }
    else {
        try {
            git clone https://github.com/MSedgeMC/aistudio-proxy.git
            Set-Location "aistudio-proxy"
            Log-Success "Project cloned successfully"
        }
        catch {
            Log-Error "Project clone failed: $_"
            exit 1
        }
    }
}

# Install dependencies
function Install-Dependencies {
    Log-Info "Installing project dependencies..."
    try {
        poetry install
        Log-Success "Dependencies installed successfully"
    }
    catch {
        Log-Error "Dependency installation failed: $_"
        exit 1
    }
}

# Download Camoufox
function Download-Camoufox {
    Log-Info "Downloading Camoufox browser..."
    try {
        poetry run camoufox fetch
        Log-Success "Camoufox downloaded successfully"
    }
    catch {
        Log-Warning "Camoufox download failed, core functionality may be affected: $_"
    }
}

# Install Playwright dependencies
function Install-PlaywrightDeps {
    Log-Info "Installing Playwright dependencies..."
    try {
        poetry run playwright install-deps firefox
    }
    catch {
        Log-Warning "Playwright dependency installation failed, core functionality may be affected"
    }
}

# Create the config file
function Create-Config {
    Log-Info "Creating the config file..."
    
    if (!(Test-Path ".env") -and (Test-Path ".env.example")) {
        Copy-Item ".env.example" ".env"
        Log-Success "Config file created successfully"
        Log-Info "Edit the .env file for personal configuration"
    }
    else {
        Log-Warning "Config file already exists or template is missing"
    }
}

# Verify the installation
function Test-Installation {
    Log-Info "Verifying installation..."
    
    try {
        # Check the Poetry environment
        poetry env info | Out-Null
        
        # Check key dependencies
        poetry run python -c "import fastapi, playwright, camoufox"
        
        Log-Success "Installation verified successfully"
    }
    catch {
        Log-Error "Installation verification failed: $_"
        exit 1
    }
}

# Show next steps
function Show-NextSteps {
    Write-Host ""
    Log-Success "Installation complete!"
    Write-Host ""
    Write-Host "Next steps:"
    Write-Host "1. Enter the project directory: cd aistudio-proxy"
    Write-Host "2. Activate the virtual environment: poetry env activate"
    Write-Host "3. Configure environment variables: notepad .env"
    Write-Host "4. First-time auth setup: poetry run python launch_camoufox.py --debug"
    Write-Host "5. Daily run: poetry run python launch_camoufox.py --headless"
    Write-Host ""
}

# Main entry point
function Main {
    Write-Host "aistudio-proxy one-click install script"
    Write-Host "Modern dependency management with Poetry"
    Write-Host ""

    $pythonCmd = Test-Python
    Install-Poetry
    Clone-Project
    Install-Dependencies
    Download-Camoufox
    Install-PlaywrightDeps
    Create-Config
    Test-Installation
    Show-NextSteps
}

# Run the main function
try {
    Main
}
catch {
    Log-Error "An error occurred during installation: $_"
    exit 1
}
