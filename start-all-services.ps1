# Simple script to start all services with environment checks and auto-installation

Write-Host "Starting all services..."

# Set domestic mirror sources for mainland China
$pythonMirror = "https://mirrors.aliyun.com/pypi/simple/"
$npmMirror = "https://registry.npmmirror.com/"

# List of critical links to check for mainland China connectivity
$criticalLinks = @(
    "https://mirrors.aliyun.com/pypi/simple/",
    "https://registry.npmmirror.com/",
    "https://mirrors.huaweicloud.com/python/3.10.11/python-3.10.11-amd64.exe",
    "https://npmmirror.com/mirrors/node/v20.10.0/node-v20.10.0-x64.msi"
)

# Function: Check if command exists
function Test-Command {
    param(
        [string]$Command
    )
    $null -ne (Get-Command $Command -ErrorAction SilentlyContinue)
}

# Function: Download file
function Download-File {
    param(
        [string]$Url,
        [string]$OutFile
    )
    Write-Host "Downloading $Url to $OutFile..."
    Invoke-WebRequest -Uri $Url -OutFile $OutFile -UseBasicParsing
}

# Function: Test critical links connectivity
function Test-CriticalLinks {
    Write-Host "Testing critical network links..."
    Write-Host "=" * 60
    
    $allLinksAccessible = $true
    foreach ($link in $criticalLinks) {
        Write-Host "Testing $link..."
        try {
            # Use HEAD method with minimal timeout for fast connectivity check
            $response = Invoke-WebRequest -Uri $link -Method HEAD -UseBasicParsing -TimeoutSec 3 -MaximumRedirection 2
            Write-Host "OK: $link is accessible" -ForegroundColor Green
        } catch {
            Write-Host "ERROR: $link is not accessible" -ForegroundColor Red
            $allLinksAccessible = $false
        }
        Write-Host "-" * 60
    }
    
    if (-not $allLinksAccessible) {
        Write-Host "WARNING: Some critical links are not accessible!" -ForegroundColor Yellow
        Write-Host "Services may fail to start due to network connectivity issues." -ForegroundColor Yellow
        Write-Host "Please check your network connection and try again." -ForegroundColor Yellow
        
        # Ask user if they want to continue anyway
        $continue = Read-Host "Do you want to continue anyway? (Y/N)"
        if ($continue -notmatch "^[Yy]") {
            Write-Host "Exiting script." -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "All critical links are accessible. Continuing..." -ForegroundColor Green
    }
    Write-Host "=" * 60
}

# Test network connectivity first
Test-CriticalLinks

# 1. Check and install Python
Write-Host "Checking Python..."
if (-not (Test-Command "python")) {
    Write-Host "Python not found. Installing Python..."
    # Download Python installer from domestic mirror
    $pythonInstallerUrl = "https://mirrors.huaweicloud.com/python/3.10.11/python-3.10.11-amd64.exe"
    $pythonInstallerPath = "$env:TEMP\python-installer.exe"
    
    Download-File -Url $pythonInstallerUrl -OutFile $pythonInstallerPath
    
    # Silent install Python
    Write-Host "Installing Python..."
    Start-Process -FilePath $pythonInstallerPath -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait -NoNewWindow
    
    # Verify installation
    if (Test-Command "python") {
        Write-Host "Python installed successfully!"
    } else {
        Write-Host "Python installation failed. Please install Python manually." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "Python already installed."
    python --version
}

# 2. Check and install uv
Write-Host "Checking uv..."
$uvPath = "$env:LOCALAPPDATA\Programs\Python\Python310\Scripts\uv.exe"
if (-not (Test-Path $uvPath)) {
    $uvPath = "$env:USERPROFILE\.local\bin\uv.exe"
    if (-not (Test-Path $uvPath)) {
        Write-Host "uv not found. Installing uv..."
        # Install uv from domestic mirror using pip
        python -m pip install --upgrade pip --index-url $pythonMirror
        python -m pip install uv --index-url $pythonMirror
        
        # Update uvPath
        $uvPath = "$env:LOCALAPPDATA\Programs\Python\Python310\Scripts\uv.exe"
        if (-not (Test-Path $uvPath)) {
            $uvPath = "$env:USERPROFILE\.local\bin\uv.exe"
        }
        
        if (Test-Path $uvPath) {
            Write-Host "uv installed successfully!"
        } else {
            Write-Host "uv installation failed. Please install uv manually." -ForegroundColor Red
            exit 1
        }
    }
}
Write-Host "Using uv path: $uvPath"

# 3. Check and install Node.js
Write-Host "Checking Node.js..."
if (-not (Test-Command "node")) {
    Write-Host "Node.js not found. Installing Node.js..."
    # Download Node.js installer from domestic mirror
    $nodeInstallerUrl = "https://npmmirror.com/mirrors/node/v20.10.0/node-v20.10.0-x64.msi"
    $nodeInstallerPath = "$env:TEMP\node-installer.msi"
    
    Download-File -Url $nodeInstallerUrl -OutFile $nodeInstallerPath
    
    # Silent install Node.js
    Write-Host "Installing Node.js..."
    Start-Process -FilePath "msiexec.exe" -ArgumentList "/i $nodeInstallerPath /qn /norestart" -Wait -NoNewWindow
    
    # Verify installation
    if (Test-Command "node") {
        Write-Host "Node.js installed successfully!"
        # Set npm mirror source
        npm config set registry $npmMirror
    } else {
        Write-Host "Node.js installation failed. Please install Node.js manually." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "Node.js already installed."
    node --version
    # Set npm mirror source
    npm config set registry $npmMirror
}

# Get npm path
$npmPath = (Get-Command npm).Source

# Stop any existing node and uvicorn processes first
Write-Host "Stopping existing processes..."
Get-Process -Name node -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process -Name uvicorn -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue

# Wait for processes to terminate
Start-Sleep -Seconds 2

# Function to start a process with better logging
function Start-ServiceProcess {
    param(
        [string]$ServiceName,
        [string]$Command,
        [string]$WorkingDir,
        [string]$Port
    )
    
    Write-Host "Starting $ServiceName on port $Port..."
    Write-Host "Working directory: $WorkingDir"
    Write-Host "Command: $Command"
    
    # For npm commands, use a different approach to ensure execution
    if ($Command -like "*npm*run*dev*") {
        # Use cmd.exe /c to run the npm command directly
        $process = Start-Process -FilePath "cmd.exe" -ArgumentList "/c $Command" -WorkingDirectory $WorkingDir -WindowStyle Normal -PassThru
        Write-Host "$ServiceName process started with PID: $($process.Id)"
    } else {
        # Use cmd.exe /k for Python services to keep the window open
        $process = Start-Process -FilePath "cmd.exe" -ArgumentList "/k $Command" -WorkingDirectory $WorkingDir -WindowStyle Normal -PassThru
        Write-Host "$ServiceName process started with PID: $($process.Id)"
    }
    
    return $process
}

# Get current script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Current script directory: $ScriptDir"

# 1. Start my-react-app on port 80
Write-Host "Starting my-react-app on port 80..."
$myReactAppDir = "$ScriptDir\my-react-app"
Write-Host "Working directory: $myReactAppDir"
# Use direct npm call with explicit cmd.exe
$myReactAppProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/c cd /d $myReactAppDir && npm run dev" -WindowStyle Normal -PassThru
Write-Host "my-react-app process started with PID: $($myReactAppProcess.Id)"

# Wait a bit to ensure it starts
Start-Sleep -Seconds 2

# 2. Start inventory-dashboard on port 8080
Write-Host "Starting inventory-dashboard on port 8080..."
$inventoryDashboardDir = "$ScriptDir\inventory-dashboard"
Write-Host "Working directory: $inventoryDashboardDir"
# Use direct npm call with explicit cmd.exe
$inventoryDashboardProcess = Start-Process -FilePath "cmd.exe" -ArgumentList "/c cd /d $inventoryDashboardDir && npm run dev" -WindowStyle Normal -PassThru
Write-Host "inventory-dashboard process started with PID: $($inventoryDashboardProcess.Id)"

# Wait a bit to ensure it starts
Start-Sleep -Seconds 2

# 3. Start backend on port 3000
Start-ServiceProcess -ServiceName "backend" -Command "$uvPath run uvicorn main:app --host 0.0.0.0 --port 3000" -WorkingDir "$ScriptDir\backend" -Port 3000

# 4. Start inventory-backend on port 3001
Start-ServiceProcess -ServiceName "inventory-backend" -Command "$uvPath run uvicorn main:app --host 0.0.0.0 --port 3001" -WorkingDir "$ScriptDir\inventory-backend" -Port 3001

Write-Host ""
Write-Host "All services started successfully!"
Write-Host "========================================="
Write-Host "Service URLs:"
Write-Host "- Login Page: http://localhost:80"
Write-Host "- Inventory Dashboard: http://localhost:8080"
Write-Host "- Original Backend: http://localhost:3000"
Write-Host "- Inventory Backend: http://localhost:3001"
Write-Host "========================================="
Write-Host ""

# Wait a bit to ensure all services are fully running
Write-Host "Waiting 3 seconds for services to initialize..."
Start-Sleep -Seconds 3

# Open the default browser to the login page
Write-Host "Opening default browser to http://localhost/..."
Start-Process "http://localhost/"

Write-Host ""
Write-Host "To stop services, manually close the windows or use Task Manager."
