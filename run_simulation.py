#!/usr/bin/env python3
"""
Boiler Automation System - Simulation Mode
Simulates ESP32 sensor data and tests the complete pipeline without MQTT
"""

import json
import sys
import os
import time
import random
import joblib
import pandas as pd
import requests
from datetime import datetime

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'server'))

from server.config import FAULT_MODEL_PATH, EFFICIENCY_MODEL_PATH, SCALER_PATH, DB_PATH, FIREBASE_DB_URL
from server.database import save_reading, init_db
from preprocessing.clean_data import clean_sensor_data
from preprocessing.feature_engineering import engineer_features
from alerts.notifier import notify_user

# Load models
print("\n[LOADING] Loading AI Models...")
try:
    eff_model = joblib.load(EFFICIENCY_MODEL_PATH)
    fault_model = joblib.load(FAULT_MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    
    feature_file = os.path.join(os.path.dirname(EFFICIENCY_MODEL_PATH), 'feature_columns.txt')
    with open(feature_file, 'r') as f:
        feature_columns = [line.strip() for line in f.readlines()]
    
    print(f"[OK] Models loaded successfully. Features: {len(feature_columns)}")
except Exception as e:
    print(f"[ERROR] Error loading models: {e}")
    sys.exit(1)

# Initialize database
print("[SETUP] Initializing database...")
init_db()
print("[OK] Database ready")

def generate_sensor_data(scenario="normal"):
    """Generate realistic boiler sensor data"""
    if scenario == "normal":
        return {
            "temp_inlet": random.uniform(20, 40),
            "temp_outlet": random.uniform(60, 90),
            "temp_flue": random.uniform(40, 70),
            "pressure_steam": random.uniform(5, 8),
            "water_level": random.uniform(60, 95),
            "fuel_flow": random.uniform(8, 15),
            "water_flow": random.uniform(10, 20),
            "gas_smoke": random.uniform(50, 120),
            "flame_status": 1
        }
    elif scenario == "warning":
        return {
            "temp_inlet": random.uniform(20, 40),
            "temp_outlet": random.uniform(95, 110),
            "temp_flue": random.uniform(65, 85),
            "pressure_steam": random.uniform(8, 9.5),
            "water_level": random.uniform(40, 65),
            "fuel_flow": random.uniform(15, 25),
            "water_flow": random.uniform(15, 25),
            "gas_smoke": random.uniform(120, 180),
            "flame_status": 1
        }
    else:  # critical
        return {
            "temp_inlet": random.uniform(30, 50),
            "temp_outlet": random.uniform(110, 130),
            "temp_flue": random.uniform(85, 110),
            "pressure_steam": random.uniform(9, 12),
            "water_level": random.uniform(10, 40),
            "fuel_flow": random.uniform(25, 40),
            "water_flow": random.uniform(5, 15),
            "gas_smoke": random.uniform(180, 250),
            "flame_status": random.choice([0, 1])
        }

def process_sensor_data(payload):
    """Process sensor data through the ML pipeline"""
    # Step 1: Clean data
    cleaned_data = clean_sensor_data(payload)
    
    # Step 2: Engineer features
    enriched_data = engineer_features(cleaned_data)
    
    # Step 3: Prepare DataFrame
    df = pd.DataFrame([enriched_data])
    
    # Ensure all expected columns exist
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0
    
    df = df[feature_columns]
    
    # Step 4: Scale & Predict
    scaled_data = scaler.transform(df)
    efficiency = eff_model.predict(scaled_data)[0]
    fault_code = fault_model.predict(scaled_data)[0]
    
    # Map fault code to string
    fault_map = {0: "Normal", 1: "Warning", 2: "Critical"}
    fault_label = fault_map.get(int(fault_code), "Unknown")
    
    # Step 5: Alert if necessary
    if fault_label in ["Warning", "Critical"]:
        try:
            notify_user(fault_label, payload)
        except Exception as e:
            print(f"  (Alert send failed: {e})")
    
    return efficiency, fault_label, enriched_data

def run_simulation(duration=60, interval=2):
    """Run continuous simulation"""
    print(f"\n{'='*60}")
    print(f"[SYSTEM] BOILER AUTOMATION SYSTEM - SIMULATION MODE")
    print(f"{'='*60}")
    print(f"Duration: {duration} seconds | Interval: {interval}s")
    print(f"Database: {DB_PATH}")
    print(f"{'='*60}\n")
    
    start_time = time.time()
    reading_count = 0
    
    scenarios = ["normal"] * 10 + ["warning"] * 4 + ["critical"] * 1
    
    while True:
        elapsed = time.time() - start_time
        
        if elapsed >= duration:
            print(f"\n[OK] Simulation completed! {reading_count} readings processed")
            break
        
        # Generate data
        scenario = random.choice(scenarios)
        payload = generate_sensor_data(scenario)
        
        # Process through pipeline
        efficiency, fault_label, enriched = process_sensor_data(payload)
        
        # Save to database
        save_reading(payload, efficiency, fault_label)
        
        # Sync with Firebase Realtime Database (Lightweight REST API)
        try:
            firebase_payload = {
                "temp_inlet": payload.get("temp_inlet", 30.0),
                "temp_outlet": payload.get("temp_outlet", 180.0),
                "temp_flue": payload.get("temp_flue", 170.0),
                "pressure_steam": payload.get("pressure_steam", 7.0),
                "water_level": payload.get("water_level", 70.0),
                "fuel_flow": payload.get("fuel_flow", 2.5),
                "water_flow": payload.get("water_flow", 10.0),
                "gas_smoke": payload.get("gas_smoke", 120.0),
                "flame_status": payload.get("flame_status", 1),
                "efficiency": efficiency,
                "fault_status": fault_label,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            requests.put(f"{FIREBASE_DB_URL.rstrip('/')}/live_telemetry.json", json=firebase_payload, timeout=2)
            requests.post(f"{FIREBASE_DB_URL.rstrip('/')}/history.json", json=firebase_payload, timeout=2)
        except Exception:
            pass
        
        reading_count += 1
        
        # Display real-time output
        temp_delta = enriched.get('temp_delta', 0)
        status_icon = "[OK]" if fault_label == "Normal" else "[WARN]" if fault_label == "Warning" else "[ALERT]"
        
        print(f"{status_icon} [{reading_count:03d}] {time.strftime('%H:%M:%S')} | " +
              f"Temp: {payload['temp_outlet']:.1f} C | " +
              f"Pressure: {payload['pressure_steam']:.1f} bar | " +
              f"Efficiency: {efficiency:.1f}% | " +
              f"Status: {fault_label}")
        
        time.sleep(interval)
    
    print(f"\n{'='*60}")
    print(f"[REPORT] SIMULATION SUMMARY")
    print(f"{'='*60}")
    print(f"Total Readings: {reading_count}")
    print(f"Database: {DB_PATH}")
    print(f"\n[OK] Check database with: sqlite3 database/boiler_data.db 'SELECT * FROM sensor_readings;'")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    try:
        run_simulation(duration=30, interval=2)  # Run for 30 seconds, 1 reading every 2 seconds
    except KeyboardInterrupt:
        print("\n[INFO] Simulation stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
