import json
import joblib
import pandas as pd
import numpy as np
import paho.mqtt.client as mqtt
import sys
import os
import requests
from datetime import datetime

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC, MQTT_CONTROL_TOPIC, FIREBASE_DB_URL, FAULT_MODEL_PATH, EFFICIENCY_MODEL_PATH, SCALER_PATH
    from database import save_reading
except ImportError:
    from .config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC, MQTT_CONTROL_TOPIC, FIREBASE_DB_URL, FAULT_MODEL_PATH, EFFICIENCY_MODEL_PATH, SCALER_PATH
    from .database import save_reading
    
from alerts.notifier import notify_user
from preprocessing.clean_data import clean_sensor_data
from preprocessing.feature_engineering import engineer_features

# Global variables for models
eff_model = None
fault_model = None
scaler = None
feature_columns = None

def load_models():
    global eff_model, fault_model, scaler, feature_columns
    try:
        eff_model = joblib.load(EFFICIENCY_MODEL_PATH)
        fault_model = joblib.load(FAULT_MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        
        feature_file = os.path.join(os.path.dirname(EFFICIENCY_MODEL_PATH), 'feature_columns.txt')
        if os.path.exists(feature_file):
            with open(feature_file, 'r') as f:
                feature_columns = [line.strip() for line in f.readlines()]
        
        print("[OK] AI Models loaded successfully in MQTT Server.")
    except Exception as e:
        print(f"[WARN] Warning: Models not loaded. Error: {e}")

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with result code {rc}")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        
        # ESP32 JSON Keys Mapping
        mapped_data = {
            'temp_inlet': payload.get('inlet_temperature_C', 30.0),
            'temp_outlet': payload.get('outlet_temperature_C', 100.0),
            'pressure_steam': payload.get('steam_pressure_bar', 2.0),
            'temp_flue': payload.get('flue_gas_temperature_C', 100.0),
            'water_level': payload.get('water_level_percent', 100.0),
            'fuel_flow': payload.get('fuel_flow_m3_hr', 2.0),
            'water_flow': 10.0,  
            'gas_smoke': 100.0,  
            'flame_status': 1    
        }

        cleaned_data = clean_sensor_data(mapped_data)
        enriched_data = engineer_features(cleaned_data)
        
        efficiency = 0
        fault_label = "Normal"
        
        if eff_model and scaler and feature_columns:
            df = pd.DataFrame([enriched_data])
            for col in feature_columns:
                if col not in df.columns:
                    df[col] = 0
            df = df[feature_columns]
            
            scaled_data = scaler.transform(df)
            efficiency = eff_model.predict(scaled_data)[0]
            fault_code = fault_model.predict(scaled_data)[0]
            
            fault_map = {0: "Normal", 1: "Warning", 2: "High Pressure"}
            fault_label = fault_map.get(fault_code, "Unknown")
            
        # ==============================================================
        # READ SYSTEM STATUS DIRECTLY FROM ESP32 (POTENTIOMETER BASED)
        # ==============================================================
        esp_status = payload.get('system_status', 0)
        status_map = {0: "Normal", 1: "Critical", 2: "Warning"}
        fault_label = status_map.get(esp_status, "Normal")
        print(f"[STATUS] ESP32 reported status: {fault_label} (code {esp_status})")
        # ==============================================================
        
        if fault_label == "Critical":
            command = "SHUTDOWN"
        elif fault_label == "Warning":
            command = "REDUCE_LOAD"
        else:
            command = "NORMAL"

        payload_out = f"{command}:{efficiency:.1f}"
        client.publish(MQTT_CONTROL_TOPIC, payload_out)
        print(f"[ALERT] Sent command/efficiency to ESP32: {payload_out}")

        save_reading(mapped_data, efficiency, fault_label)
        
        # Firebase Upload
        try:
            firebase_payload = {
                "temp_inlet": mapped_data["temp_inlet"],
                "temp_outlet": mapped_data["temp_outlet"],
                "temp_flue": mapped_data["temp_flue"],
                "pressure_steam": mapped_data["pressure_steam"],
                "water_level": mapped_data["water_level"],
                "fuel_flow": mapped_data["fuel_flow"],
                "efficiency": efficiency,
                "fault_status": fault_label,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            # Correct Firebase URL usage
            fb_url = FIREBASE_DB_URL.rstrip('/')
            requests.put(f"{fb_url}/live_telemetry.json", json=firebase_payload, timeout=2)
            requests.post(f"{fb_url}/history.json", json=firebase_payload, timeout=2)
        except Exception as fe:
            print(f"[FIREBASE WARNING] Sync failed: {fe}")
            
        print(f"[OK] Processed: Eff={efficiency:.2f}%, Status={fault_label}")
        
    except Exception as e:
        print(f"[ERROR] Error processing message: {e}")

load_models()
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

if __name__ == "__main__":
    print("\n[SYSTEM] Boiler MQTT Server Starting...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_forever()