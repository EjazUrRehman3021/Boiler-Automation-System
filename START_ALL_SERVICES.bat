@echo off
REM ================================================================
REM Boiler Automation System - Automated Startup Script
REM Runs all required Python services in separate terminals
REM ================================================================

setlocal enabledelayedexpansion

set "PROJECT_DIR=e:\6th Semester\Emmbedded system\Boiler Automation system"

echo.
echo ════════════════════════════════════════════════════════════
echo  🚀 Boiler Automation System - Multi-Service Startup
echo ════════════════════════════════════════════════════════════
echo.

REM Check if project directory exists
if not exist "%PROJECT_DIR%" (
    echo ❌ ERROR: Project directory not found: %PROJECT_DIR%
    pause
    exit /b 1
)

cd /d "%PROJECT_DIR%"
echo ✓ Project directory: %PROJECT_DIR%

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set "PYTHON_VER=%%i"
echo ✓ Python installed: %PYTHON_VER%

REM Check required packages
echo.
echo Checking required Python packages...
python -c "import paho.mqtt.client; import flask; import streamlit; import tensorflow; import pandas; import numpy; import joblib" >nul 2>&1

if errorlevel 1 (
    echo ⚠️  WARNING: Some packages missing. Installing dependencies...
    python -m pip install -q -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
    echo ✓ Dependencies installed
) else (
    echo ✓ All required packages found
)

echo.
echo ════════════════════════════════════════════════════════════
echo  📋 Service Startup Sequence
echo ════════════════════════════════════════════════════════════
echo.

REM Terminal 1: Database Check
echo [1/5] Starting Database Service...
start "Boiler - Database Init" cmd /k "cd /d "%PROJECT_DIR%" && echo Initializing Database... && python server/database.py && echo. && echo Database ready. Close this window to continue. && pause"

REM Wait for database to initialize
timeout /t 3 /nobreak

REM Terminal 2: MQTT Server
echo [2/5] Starting MQTT Server + AI Predictions...
start "Boiler - MQTT Server" cmd /k "cd /d "%PROJECT_DIR%" && python server/mqtt_server.py"
timeout /t 2 /nobreak

REM Terminal 3: Flask API
echo [3/5] Starting Flask REST API Server...
start "Boiler - Flask API" cmd /k "cd /d "%PROJECT_DIR%" && python server/app.py"
timeout /t 2 /nobreak

REM Terminal 4: Live Monitoring (Optional)
REM Uncomment below if you want Deep Learning monitoring
REM echo [4/5] Starting Live Monitoring (Deep Learning)...
REM start "Boiler - Live Monitoring" cmd /k "cd /d "%PROJECT_DIR%" && python ai_monitoring/live_monitoring.py"
REM timeout /t 2 /nobreak

REM Terminal 5: Streamlit Dashboard (MAIN UI)
echo [4/5] Starting Streamlit Dashboard (Main UI)...
timeout /t 2 /nobreak
start "Boiler - Streamlit Dashboard" cmd /k "cd /d "%PROJECT_DIR%" && streamlit run dashboard/app_frontend.py"

echo.
echo ════════════════════════════════════════════════════════════
echo  ✅ All Services Started Successfully!
echo ════════════════════════════════════════════════════════════
echo.
echo 📊 Dashboard URL:     http://localhost:8501
echo 🔌 Flask API URL:     http://127.0.0.1:5000
echo 📡 MQTT Broker:       broker.hivemq.com (Port 1883)
echo 📱 Main Topic:        ejaz_boiler_sys_737/sensors
echo.
echo ⚠️  IMPORTANT:
echo  • Ensure WiFi Hotspot "Ejaz" (PW: 123456789) is ACTIVE
echo  • Ensure ESP32-S3 is powered and connected
echo  • Check Serial Monitor for firmware status
echo.
echo 💡 TIPS:
echo  • Monitor MQTT Server terminal for sensor data
echo  • Check Streamlit Dashboard for live visualization
echo  • Rotate potentiometer to test fault detection
echo.
echo ════════════════════════════════════════════════════════════
echo.

pause
