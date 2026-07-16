import sqlite3
import os

# Handle imports for both module and standalone execution
try:
    from .config import DB_PATH
except ImportError:
    from config import DB_PATH

def init_db():
    # Ensure database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            temp_inlet REAL,
            temp_outlet REAL,
            temp_flue REAL,
            pressure_steam REAL,
            water_level REAL,
            fuel_flow REAL,
            water_flow REAL,
            gas_smoke REAL,
            flame_status INTEGER,
            efficiency REAL,
            fault_status TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_reading(data, efficiency=0, fault="Normal"):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sensor_readings 
        (temp_inlet, temp_outlet, temp_flue, pressure_steam, water_level, fuel_flow, water_flow, gas_smoke, flame_status, efficiency, fault_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['temp_inlet'], data['temp_outlet'], data['temp_flue'], 
        data['pressure_steam'], data['water_level'], data['fuel_flow'], 
        data['water_flow'], data['gas_smoke'], data['flame_status'],
        efficiency, fault
    ))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
