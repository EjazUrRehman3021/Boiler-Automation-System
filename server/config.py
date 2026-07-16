"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║           BOILER AUTOMATION SYSTEM - PYTHON SERVER SETUP GUIDE               ║
╚═══════════════════════════════════════════════════════════════════════════════╝

HARDWARE & SYSTEM SETUP (Step-by-Step):
═════════════════════════════════════════════════════════════════════════════════

PHASE 1: HARDWARE WIRING (15 minutes)
──────────────────────────────────────
1. Gather components:
   - ESP32-S3 DevKit board
   - 6x Potentiometers (100kΩ)
   - 1x Active Buzzer
   - Jumper wires & breadboard
   - USB Type-C cable

2. Connect potentiometers:
   Potentiometer 1 (Temp1)   → GPIO 1
   Potentiometer 2 (Temp2)   → GPIO 2
   Potentiometer 3 (Press1)  → GPIO 3
   Potentiometer 4 (Press2)  → GPIO 4
   Potentiometer 5 (Voltage) → GPIO 5
   Potentiometer 6 (Current) → GPIO 6

3. Connect buzzer:
   Buzzer Red (positive)  → GPIO 42
   Buzzer Black (negative) → GND

4. Power connections:
   All potentiometer VCC → 3.3V pin
   All potentiometer GND → GND pin
   Buzzer GND → GND pin

PHASE 2: WiFi HOTSPOT SETUP (5 minutes)
────────────────────────────────────────
1. Create WiFi hotspot on your computer:
   SSID: Ejaz
   Password: 123456789
   Status: MUST be ON and visible

2. Verify on mobile:
   Look for "Ejaz" in WiFi networks list
   If visible → Hotspot is working ✓

PHASE 3: FIRMWARE FLASHING (5 minutes)
──────────────────────────────────────
1. Build firmware:
   cd firmware
   platformio run -e esp32s3

2. Upload to ESP32:
   platformio run -e esp32s3 -t upload
   Wait for: "UPLOAD SUCCESSFUL"

3. Monitor serial output:
   platformio device monitor --baud 115200
   Expected: "WiFi connected" and "MQTT connected"

PHASE 4: START PYTHON SERVICES (10 minutes)
────────────────────────────────────────────
1. Initialize database (Terminal 1):
   python server/database.py
   Expected: "Database initialized successfully"

2. Start MQTT Server (Terminal 2):
   python server/mqtt_server.py
   Expected: "[NEW_DATA_RECEIVED]" messages every 1 second

3. Start Flask API (Terminal 3):
   python server/app.py
   Expected: "Running on http://127.0.0.1:5000"

4. Start Dashboard (Terminal 4):
   streamlit run dashboard/app_frontend.py
   Expected: Browser opens to http://localhost:8501

PHASE 5: TEST SYSTEM (5 minutes)
────────────────────────────────
1. Open dashboard in browser:
   http://localhost:8501

2. Verify data flow:
   - Dashboard shows live sensor gauges
   - Values update every 1 second
   - MQTT terminal shows "[NEW_DATA_RECEIVED]"

3. Test potentiometer:
   - Rotate Pot2 (Outlet Temp) to MAX
   - Temperature should reach ~350°C
   - Buzzer should beep
   - Dashboard should turn RED

4. Verify database:
   sqlite3 database/boiler_data.db "SELECT COUNT(*) FROM sensor_readings;"
   Expected: 50+ rows after 1 minute

QUICK TROUBLESHOOTING:
═════════════════════════════════════════════════════════════════════════════════
Problem: "WiFi connection failed"
→ Solution: Check SSID is "ssss" and password is "123456789" (exact match)

Problem: "No MQTT connection"
→ Solution: Ensure internet is active and WiFi hotspot is ON

Problem: "No data in dashboard"
→ Solution: Verify mqtt_server.py is running and shows "sensor data received"

Problem: "Buzzer doesn't beep"
→ Solution: Check GPIO 42 connection (red to GPIO 42, black to GND)

Problem: "Python import error"
→ Solution: Run "pip install -r requirements.txt"

═════════════════════════════════════════════════════════════════════════════════
"""

import os

# MQTT Settings (Free Public Cloud MQTT Broker)
MQTT_BROKER = "broker.hivemq.com"  # Public cloud broker - no IP changing issues!
MQTT_PORT = 1883
MQTT_TOPIC = "ejaz_boiler_sys_737/sensors"
MQTT_CONTROL_TOPIC = "ejaz_boiler_sys_737/control"

# Database Settings
DB_PATH = os.path.join(os.path.dirname(__file__), '../database/boiler_data.db')

# ML Model Paths
FAULT_MODEL_PATH = os.path.join(os.path.dirname(__file__), '../ml_models/fault_model.pkl')
EFFICIENCY_MODEL_PATH = os.path.join(os.path.dirname(__file__), '../ml_models/efficiency_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), '../ml_models/scaler.pkl')

# New Deep Learning Model Paths (TensorFlow)
DL_FAULT_MODEL_PATH = os.path.join(os.path.dirname(__file__), '../ml_models/fault_model.h5')
DL_SCALER_PATH = os.path.join(os.path.dirname(__file__), '../ml_models/scaler.save')

# Telegram Settings
TELEGRAM_TOKEN = "8687747811:AAHuyaAU1-iHcA3UyckANRUzKY22cMBZT14"
TELEGRAM_CHAT_ID = "7371072452"

# Firebase Realtime Database API URL (Must be the database endpoint, not the console URL)
FIREBASE_DB_URL = "https://boiler-automation-system-default-rtdb.firebaseio.com/"
