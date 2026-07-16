# ========================================================================
# Boiler Automation System - PowerShell Startup Script
# ========================================================================
# This script starts all required Python services in separate terminals
# Usage: powershell -ExecutionPolicy Bypass -File .\START_ALL_SERVICES.ps1
# ========================================================================

param(
    [switch]$SkipDatabase = $false,
    [switch]$IncludeDeepLearning = $false,
    [switch]$NoWait = $false
)

# Set error action preference
$ErrorActionPreference = "Stop"

# Project configuration
$ProjectDir = "e:\6th Semester\Emmbedded system\Boiler Automation system"
$PythonExe = (Get-Command python).Source

# Colors for console output
function Write-Success { Write-Host $args -ForegroundColor Green }
function Write-Error { Write-Host $args -ForegroundColor Red }
function Write-Warning { Write-Host $args -ForegroundColor Yellow }
function Write-Info { Write-Host $args -ForegroundColor Cyan }

# ========================================================================
# HEADER
# ========================================================================
Clear-Host
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  [BOILER SYSTEM] Boiler Automation System - Startup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# ========================================================================
# PRE-FLIGHT CHECKS
# ========================================================================
Write-Info "[INFO] Running Pre-Flight Checks..."
Write-Host ""

# Check project directory
if (!(Test-Path $ProjectDir)) {
    Write-Error "[ERROR] Project directory not found: $ProjectDir"
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Success "[OK] Project directory found"

# Check Python
try {
    $PythonVersion = & python --version 2>&1
    Write-Success "[OK] Python installed: $PythonVersion"
} catch {
    Write-Error "[ERROR] Python not found. Please install Python 3.8+"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check requirements
Write-Host ""
Write-Info "[INFO] Checking Python dependencies..."
$RequiredPackages = @(
    "paho.mqtt",
    "flask",
    "streamlit",
    "tensorflow",
    "pandas",
    "numpy",
    "joblib"
)

$MissingPackages = @()
foreach ($package in $RequiredPackages) {
    try {
        & python -c "import $package" 2>$null
        Write-Host "  [OK] $package" -ForegroundColor Green
    } catch {
        Write-Host "  [MISSING] $package" -ForegroundColor Red
        $MissingPackages += $package
    }
}

if ($MissingPackages.Count -gt 0) {
    Write-Warning "[WARN] Installing missing packages..."
    & pip install -q -r "$ProjectDir\requirements.txt"
    Write-Success "[OK] Dependencies installed"
}

Write-Host ""
Write-Success "[OK] All pre-flight checks passed!"

# ========================================================================
# SERVICE STARTUP
# ========================================================================
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  [SYSTEM] Starting Services" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Function to start a service in a new terminal
function Start-Service {
    param(
        [string]$Name,
        [string]$Command,
        [int]$DelaySeconds = 2
    )
    
    Write-Info "Starting: $Name"
    
    # Create PowerShell command that keeps terminal open after script ends
    $FullCommand = "cd '$ProjectDir'; $Command; Read-Host 'Press Enter to close this window'"
    
    $ArgumentList = @(
        "-NoExit",
        "-Command",
        $FullCommand
    )
    
    Start-Process powershell.exe -ArgumentList $ArgumentList -WindowStyle Normal
    
    if ($DelaySeconds -gt 0 -and !$NoWait) {
        Write-Host "  [WAIT] Waiting $DelaySeconds seconds..." -ForegroundColor Gray
        Start-Sleep -Seconds $DelaySeconds
    }
    
    Write-Success "[OK] $Name started in new terminal"
    Write-Host ""
}

# 1. Database initialization
if (!$SkipDatabase) {
    Start-Service -Name "Database Initialization" `
                  -Command "python server/database.py" `
                  -DelaySeconds 3
}

# 2. MQTT Server
Start-Service -Name "MQTT Server (AI Predictions)" `
              -Command "python server/mqtt_server.py" `
              -DelaySeconds 2

# 3. Flask REST API
Start-Service -Name "Flask REST API Server" `
              -Command "python server/app.py" `
              -DelaySeconds 2

# 4. Deep Learning Monitor (Optional)
if ($IncludeDeepLearning) {
    Start-Service -Name "Live Monitoring (Deep Learning)" `
                  -Command "python ai_monitoring/live_monitoring.py" `
                  -DelaySeconds 2
}

# 5. Streamlit Dashboard (Main UI)
Start-Service -Name "Streamlit Dashboard (Main UI)" `
              -Command "streamlit run dashboard/app_frontend.py" `
              -DelaySeconds 1

# ========================================================================
# POST-STARTUP INFO
# ========================================================================
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  [SUCCESS] All Services Started Successfully!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""

Write-Host "Dashboard URL:" -ForegroundColor Cyan
Write-Host "   http://localhost:8501" -ForegroundColor Yellow
Write-Host ""

Write-Host "REST API Endpoints:" -ForegroundColor Cyan
Write-Host "   Status:  http://127.0.0.1:5000/api/status" -ForegroundColor Yellow
Write-Host "   History: http://127.0.0.1:5000/api/history" -ForegroundColor Yellow
Write-Host ""

Write-Host "MQTT Configuration:" -ForegroundColor Cyan
Write-Host "   Broker:  broker.hivemq.com (Port 1883)" -ForegroundColor Yellow
Write-Host "   Topic:   ejaz_boiler_sys_737/sensors" -ForegroundColor Yellow
Write-Host ""

Write-Warning "[WARN] IMPORTANT REQUIREMENTS:"
Write-Host "   - WiFi Hotspot 'Ejaz' (Password: 123456789) must be ACTIVE" -ForegroundColor Yellow
Write-Host "   - ESP32-S3 must be powered ON and connected via USB" -ForegroundColor Yellow
Write-Host "   - Check Serial Monitor for firmware status (Baud: 115200)" -ForegroundColor Yellow
Write-Host ""

Write-Info "[INFO] QUICK GUIDE:"
Write-Host "   1. Open Dashboard: http://localhost:8501" -ForegroundColor Yellow
Write-Host "   2. Rotate potentiometer to generate sensor data" -ForegroundColor Yellow
Write-Host "   3. Extreme values will trigger fault alerts & buzzer" -ForegroundColor Yellow
Write-Host "   4. Check MQTT Server terminal for data flow" -ForegroundColor Yellow
Write-Host ""

Write-Info "[INFO] MONITORING:"
Write-Host "   - MQTT Terminal: Shows raw sensor data from ESP32" -ForegroundColor Yellow
Write-Host "   - Flask Terminal: Shows API requests" -ForegroundColor Yellow
Write-Host "   - Streamlit Terminal: Shows dashboard activity" -ForegroundColor Yellow
Write-Host ""

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Info "[INFO] All services running. Press Ctrl+C to stop everything."
Write-Host ""

# Keep this script running
while ($true) {
    Start-Sleep -Seconds 1
}
