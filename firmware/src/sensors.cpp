#include "sensors.h"

// Updated to match User's Physical Wiring
#define PIN_TEMP_INLET    4
#define PIN_TEMP_OUTLET   5
#define PIN_PRESSURE      34
#define PIN_WATER_LEVEL   35
#define PIN_FUEL_FLOW     32
#define PIN_FLAME_STATUS  27

void init_sensors() {
    pinMode(PIN_TEMP_INLET, INPUT);
    pinMode(PIN_TEMP_OUTLET, INPUT);
    pinMode(PIN_PRESSURE, INPUT);
    pinMode(PIN_WATER_LEVEL, INPUT);
    pinMode(PIN_FUEL_FLOW, INPUT);
    pinMode(PIN_FLAME_STATUS, INPUT);
    
    Serial.println("Sensors Initialized for Physical Hardware (ADC).");
}

BoilerData read_all_sensors() {
    BoilerData data;

    // --- Read 6 Physical Sensors (0-4095) ---
    int raw_inlet   = analogRead(PIN_TEMP_INLET);
    int raw_outlet  = analogRead(PIN_TEMP_OUTLET);
    int raw_press   = analogRead(PIN_PRESSURE);
    int raw_water   = analogRead(PIN_WATER_LEVEL);
    int raw_fuel    = analogRead(PIN_FUEL_FLOW);
    int raw_flame   = analogRead(PIN_FLAME_STATUS);

    // --- Map to Realistic Boiler Ranges ---
    // Inlet Temp: 20°C - 60°C
    data.temp_inlet     = 20.0 + (raw_inlet / 4095.0) * 40.0;
    
    // Outlet Temp: 100°C - 350°C
    data.temp_outlet    = 100.0 + (raw_outlet / 4095.0) * 250.0;
    
    // Steam Pressure: 0 bar - 18 bar
    data.pressure_steam = (raw_press / 4095.0) * 18.0;
    
    // Water Level: 0% - 100%
    data.water_level    = (raw_water / 4095.0) * 100.0;
    
    // Fuel Flow: 0 m³/hr - 6.0 m³/hr
    data.fuel_flow      = (raw_fuel / 4095.0) * 6.0;
    
    // Flame Status: 1 (OK) if voltage > 1.6V (halfway)
    data.flame_status   = (raw_flame > 2048) ? 1 : 0;

    // --- Randomize the remaining 3 Sensors ---
    data.temp_flue  = 150.0 + (rand() % 100); // 150 - 250
    data.water_flow = 5.0 + (rand() % 10);    // 5 - 15
    data.gas_smoke  = 50.0 + (rand() % 400);  // 50 - 450

    return data;
}
