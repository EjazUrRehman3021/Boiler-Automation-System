# OLED Display (SSD1306) Hardware Connection Guide

## Display Specifications
- **Model**: SSD1306 128x64 OLED Display
- **Protocol**: I2C (Inter-Integrated Circuit)
- **Default I2C Address**: 0x3C (some displays use 0x3D)
- **Voltage**: 3.3V - 5V (compatible with ESP32)
- **Resolution**: 128 x 64 pixels

---

## Pin Configuration for OLED Display

| OLED Pin | ESP32-S3 Pin | Description |
|----------|--------------|-------------|
| **GND**  | GND          | Ground (common return) |
| **VCC**  | 3.3V         | Power supply (3.3V) |
| **SCL**  | GPIO 9       | I2C Clock line |
| **SDA**  | GPIO 8       | I2C Data line |

> **Note**: GPIO 8 & 9 are the default I2C pins for ESP32-S3. If using custom pins, update the `Wire.begin()` in code.

---

## Breadboard Wiring Diagram

```
┌─────────────────────────────────────────┐
│           ESP32-S3 DevKit               │
│                                         │
│  3.3V ●─────────────────────────────┐   │
│  GND  ●──────────────┐              │   │
│  GPIO 9 (SCL) ●──┐   │              │   │
│  GPIO 8 (SDA) ●──┼───┼──┐           │   │
└─────────────────│───│──│───────────┘
                  │   │  │
              ┌───┴─┬─┴──┴──┬──────┐
              │     │       │      │
         ┌────┴──┐┌─┴──┐┌──┴──┐┌──┴──┐
         │ VCC   ││GND ││ SCL ││ SDA │
         │ (+)   ││(-) ││ >>  ││ >   │
         │ Red   ││Blk ││ Yel ││ Grn │
         └───────┘└────┘└─────┘└─────┘
              │
        ┌─────────────────┐
        │ SSD1306 OLED    │
        │  Display        │
        └─────────────────┘
```

---

## Step-by-Step Wiring Instructions

### 1. **Power Connections**
   - **VCC (Red wire)** → ESP32-S3 **3.3V** pin
   - **GND (Black wire)** → ESP32-S3 **GND** pin

### 2. **I2C Communication Lines**
   - **SCL (Yellow wire)** → ESP32-S3 **GPIO 9** (I2C Clock)
   - **SDA (Green wire)** → ESP32-S3 **GPIO 8** (I2C Data)

### 3. **Add Pull-up Resistors (IMPORTANT)**
   - Connect a **4.7kΩ resistor** between:
     - SCL (GPIO 9) and 3.3V
     - SDA (GPIO 8) and 3.3V
   
   This prevents signal corruption on I2C lines.

### 4. **Connection Verification**
   ```
   Power Check:
   ☐ Red LED on OLED display lights up
   ☐ Display shows white screen or boots up
   ☐ No burnt smell or heat from components
   
   Communication Check:
   ☐ Upload firmware and check Serial Monitor
   ☐ Should show "[DISPLAY] OLED initialized successfully"
   ☐ If failed, check I2C address (0x3C vs 0x3D)
   ```

---

## Software Configuration

### Required Libraries (Already in platformio.ini)
```
lib_deps = 
    adafruit/Adafruit GFX Library
    adafruit/Adafruit SSD1306
```

### I2C Pin Configuration in Code
```cpp
// Default I2C pins for ESP32-S3
#define OLED_ADDRESS 0x3C  // or 0x3D if not working

// Initialization
void init_display() {
    if(!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDRESS)) {
        Serial.println("OLED initialization failed!");
        return;
    }
}
```

### Custom I2C Pins (if needed)
```cpp
#include <Wire.h>

// Custom pins
#define I2C_SDA 8
#define I2C_SCL 9

void setup() {
    Wire.begin(I2C_SDA, I2C_SCL);  // Initialize custom pins
}
```

---

## Troubleshooting Guide

### Problem: Display Not Showing
**Solutions:**
1. Check power connections (3.3V and GND)
2. Verify I2C address: Upload I2C scanner code
3. Check SDA/SCL wire connections
4. Verify pull-up resistors are connected

### Problem: I2C Address Mismatch
**Check address with scanner code:**
```cpp
#include <Wire.h>

void setup() {
    Serial.begin(115200);
    Wire.begin(8, 9);  // SDA, SCL
}

void loop() {
    for(byte i = 1; i < 120; i++) {
        Wire.beginTransmission(i);
        if(Wire.endTransmission() == 0) {
            Serial.print("Found address: 0x");
            Serial.println(i, HEX);
        }
    }
    delay(5000);
}
```

### Problem: Garbled Display
**Solutions:**
1. Add/verify pull-up resistors (4.7kΩ)
2. Shorten I2C wires if possible
3. Update library: `platformio lib update`
4. Check for voltage issues (use multimeter)

---

## Complete Wiring Checklist

```
Hardware Assembly:
☐ OLED display obtained (SSD1306, 128x64)
☐ Pull-up resistors (2x 4.7kΩ) available
☐ Breadboard or PCB for connections
☐ Jumper wires (red, black, yellow, green)
☐ Multimeter for verification

Connections Made:
☐ VCC → 3.3V
☐ GND → GND
☐ SCL → GPIO 9 with 4.7kΩ resistor
☐ SDA → GPIO 8 with 4.7kΩ resistor

Verification:
☐ No loose connections
☐ All wires inserted fully
☐ No solder bridges or shorts
☐ Power LED on display is ON
```

---

## Display Functions Available

### Main Display Update
```cpp
void update_display(float temp_inlet, float temp_outlet, 
                   float pressure, float water_level, int flame_status)
```
Shows: Temperature, Pressure, Water Level, Flame Status

### Detailed Information
```cpp
void display_detailed_info(float temp_inlet, float temp_outlet, 
                          float temp_flue, float pressure, 
                          float water_level, float fuel_flow)
```
Shows: All sensor values on detailed screen

### Alert Display
```cpp
void display_alert(const char* alert_title, const char* alert_msg)
```
Shows: Warning/Alert messages

### Status Display
```cpp
void display_connection_status(bool wifi_connected, bool mqtt_connected)
```
Shows: WiFi and MQTT connection status

---

## Integration with Main Code

In your `main.cpp`, after reading sensors:

```cpp
// In your loop function where you have sensor data
void loop() {
    BoilerData sensor_data = read_all_sensors();
    
    // Update OLED display with sensor values
    update_display(sensor_data.temp_inlet,
                  sensor_data.temp_outlet,
                  sensor_data.pressure_steam,
                  sensor_data.water_level,
                  sensor_data.flame_status);
    
    // Show alerts if needed
    if(sensor_data.pressure_steam > 15.0) {
        display_alert("HIGH PRESSURE", "Press > 15 bar!");
    }
}
```

---

## Expected Serial Output After Connection

```
[DISPLAY] Initializing SSD1306 OLED...
[DISPLAY] OLED initialized successfully
[SYSTEM] Boiler Monitor Ready
Connecting to WiFi...
WiFi connected
IP address: 192.168.x.xxx
Attempting MQTT connection...
connected
[DISPLAY] Updating sensor display...
```

---

## Quick Reference: I2C Communication

| Operation | Code |
|-----------|------|
| Initialize | `display.begin(SSD1306_SWITCHCAPVCC, 0x3C)` |
| Clear | `display.clearDisplay()` |
| Set Position | `display.setCursor(x, y)` |
| Print Text | `display.println("Text")` |
| Update Display | `display.display()` |
| Set Text Size | `display.setTextSize(1-3)` |

---

## Notes & Tips

- **Update Frequency**: Display updates every 500ms to prevent flickering
- **I2C Speed**: Default 100kHz is sufficient for display
- **Brightness**: Some OLED displays have brightness adjustment via code (SSD1306 has no brightness control)
- **Contrast**: Can be adjusted using `display.setContrast(value)` if library supports it
- **Power Consumption**: Display draws ~20-30mA at 3.3V

---

**Created**: 2026-05-20  
**For**: ESP32-S3 Boiler Automation System  
**Hardware**: SSD1306 128x64 OLED Display
