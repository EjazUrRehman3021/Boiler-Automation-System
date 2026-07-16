# OLED Display Integration Guide

## Quick Start Example

This guide shows how to integrate the OLED display functions into your main firmware code.

---

## Step 1: Include the Display Header

In your `main.cpp`, add at the top:

```cpp
#include "display.h"  // Include display functions
```

---

## Step 2: Initialize Display in setup()

```cpp
void setup() {
    Serial.begin(115200);
    delay(1000);
    
    // Initialize OLED display
    init_display();  // Shows splash screen for 2 seconds
    
    // Initialize other components
    init_sensors();
    // ... rest of your setup code
}
```

---

## Step 3: Update Display in Loop

### **Basic Update (Main Screen)**

```cpp
void loop() {
    // Read sensor data
    BoilerData sensor_data = read_all_sensors();
    
    // Update OLED display with current sensor values
    update_display(
        sensor_data.temp_inlet,      // Temperature inlet
        sensor_data.temp_outlet,     // Temperature outlet
        sensor_data.pressure_steam,  // Steam pressure
        sensor_data.water_level,     // Water level %
        sensor_data.flame_status     // Flame ON/OFF
    );
    
    // Publish to MQTT and other operations
    publish_mqtt_data(sensor_data);
    
    delay(100);
}
```

---

## Step 4: Add Alert Display Logic

```cpp
// In your loop or a separate monitoring function
void monitor_system_alerts(const BoilerData& data) {
    
    // Check for high outlet temperature
    if(data.temp_outlet > 300.0) {
        display_alert("HIGH TEMP", "Outlet > 300C");
        return;
    }
    
    // Check for high pressure
    if(data.pressure_steam > 15.0) {
        display_alert("HIGH PRESS", "Press > 15 bar");
        return;
    }
    
    // Check for low water level
    if(data.water_level < 20.0) {
        display_alert("LOW LEVEL", "Water < 20%");
        return;
    }
    
    // Check for no flame
    if(data.flame_status == 0) {
        display_alert("NO FLAME", "Flame failure!");
        return;
    }
}
```

---

## Step 5: Display Status During Startup

```cpp
void setup() {
    // ... WiFi connection code ...
    
    // Show connection status on OLED
    if(WiFi.status() == WL_CONNECTED) {
        display.clearDisplay();
        display.setTextSize(1);
        display.setCursor(0, 10);
        display.println("WiFi Connected!");
        display.print("IP: ");
        display.println(WiFi.localIP());
        display.display();
    } else {
        display_error("WiFi Failed!");
    }
    
    delay(2000);
}
```

---

## Complete Main Loop Example

```cpp
#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include "display.h"
#include "sensors.h"

// ... WiFi and MQTT setup ...

unsigned long lastDisplayUpdate = 0;
unsigned long lastAlertCheck = 0;

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    init_display();      // Initialize OLED
    init_sensors();      // Initialize sensors
    
    setup_wifi();        // Connect to WiFi
    setup_mqtt();        // Connect to MQTT
    
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 25);
    display.println("System Ready!");
    display.display();
    delay(2000);
}

void loop() {
    // Keep MQTT connection alive
    if(!client.connected()) {
        reconnect_mqtt();
    }
    client.loop();
    
    // Read sensor data
    BoilerData sensor_data = read_all_sensors();
    
    // Update display every 500ms
    if(millis() - lastDisplayUpdate > 500) {
        update_display(
            sensor_data.temp_inlet,
            sensor_data.temp_outlet,
            sensor_data.pressure_steam,
            sensor_data.water_level,
            sensor_data.flame_status
        );
        lastDisplayUpdate = millis();
    }
    
    // Check for alerts every 1 second
    if(millis() - lastAlertCheck > 1000) {
        monitor_system_alerts(sensor_data);
        lastAlertCheck = millis();
    }
    
    // Publish MQTT data
    publish_sensor_data(sensor_data);
    
    delay(100);
}

// Detailed monitoring function
void monitor_system_alerts(const BoilerData& data) {
    
    // Temperature warnings
    if(data.temp_outlet > 320.0) {
        display_alert("CRITICAL TEMP", "Outlet > 320C!");
    } 
    else if(data.temp_outlet > 300.0) {
        display_alert("HIGH TEMP", "Outlet > 300C");
    }
    
    // Pressure warnings
    else if(data.pressure_steam > 16.0) {
        display_alert("CRIT PRESSURE", "Press > 16 bar");
    }
    else if(data.pressure_steam > 15.0) {
        display_alert("HIGH PRESS", "Press > 15 bar");
    }
    
    // Water level warnings
    else if(data.water_level < 10.0) {
        display_alert("CRIT LEVEL", "Water < 10%!");
    }
    else if(data.water_level < 20.0) {
        display_alert("LOW LEVEL", "Water < 20%");
    }
    
    // Flame failure
    else if(data.flame_status == 0) {
        display_alert("NO FLAME", "Flame failure!");
    }
    
    // All normal - show main display
    else {
        update_display(
            data.temp_inlet,
            data.temp_outlet,
            data.pressure_steam,
            data.water_level,
            data.flame_status
        );
    }
}
```

---

## Display Screen Modes

### Screen 1: Main Display
```
=== BOILER SYSTEM ===      FLAME
Inlet: 45.2C
Outlet: 285.5C
Press: 12.45bar
Level: 75.3%
========================
```

### Screen 2: Detailed Info
```
=== DETAILED VALUES ===
Inlet: 45.2  Outlet: 285.5
Flue: 320.1  Press: 12.45
Level: 75.3  Fuel: 4.2
(Switch Screen Every 5s)
```

### Screen 3: Alert Display
```
    !! ALERT !!

High Temperature
Outlet > 300C
```

### Screen 4: Connection Status
```
    SYSTEM STATUS

WiFi: [CONNECTED]
MQTT: [CONNECTED]
========================
```

---

## Function Reference

| Function | Purpose | Parameters |
|----------|---------|-----------|
| `init_display()` | Initialize OLED | None |
| `update_display()` | Show main sensor values | temp_inlet, temp_outlet, pressure, water_level, flame_status |
| `display_detailed_info()` | Show all sensors | All sensor values |
| `display_alert()` | Show alert message | alert_title, alert_msg |
| `display_error()` | Show error | error_msg |
| `display_connection_status()` | Show WiFi/MQTT status | wifi_connected, mqtt_connected |

---

## Compilation & Upload

```bash
# Build the project
platformio run -e esp32s3

# Upload to device
platformio run -e esp32s3 -t upload

# Monitor serial output
platformio device monitor --baud 115200
```

---

## Expected Serial Output

```
[DISPLAY] Initializing SSD1306 OLED...
[DISPLAY] OLED initialized successfully
WiFi connected
IP address: 192.168.x.xxx
Attempting MQTT connection...
connected
[MQTT] Publishing sensor data every 1 second...
[DISPLAY] Updating sensor display...
```

---

## Troubleshooting

**Q: Display not showing anything?**
- Check I2C connections (GPIO 8 & 9)
- Verify 3.3V and GND connections
- Check if pull-up resistors are connected
- Run I2C scanner to find address

**Q: Display shows garbled text?**
- Add/check 4.7kΩ pull-up resistors
- Reduce I2C wire length
- Update Adafruit SSD1306 library

**Q: Display initialized but no text?**
- Check I2C address (0x3C or 0x3D)
- Verify display contrast setting
- Check voltage levels with multimeter

**Q: Display flickers too much?**
- Reduce update frequency in `update_display()`
- Current: 500ms interval - can adjust DISPLAY_UPDATE_INTERVAL

---

**Last Updated**: 2026-05-20
