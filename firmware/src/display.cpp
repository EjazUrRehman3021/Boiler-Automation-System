#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// OLED Display Configuration
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define OLED_SDA 8
#define OLED_SCL 9
#define OLED_ADDRESS 0x3C  // I2C Address for SSD1306 (some displays use 0x3D)

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// Display state variables
unsigned long lastDisplayUpdate = 0;
const unsigned long DISPLAY_UPDATE_INTERVAL = 500; // Update display every 500ms
int displayScreen = 0; // Screen mode (0=Main, 1=Detailed, 2=Alerts)

// ============================================================================
// INITIALIZE OLED DISPLAY
// ============================================================================
void init_display() {
    Serial.println("[DISPLAY] Initializing SSD1306 OLED...");
    Wire.begin(OLED_SDA, OLED_SCL);
    
    if(!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDRESS)) {
        Serial.println("[DISPLAY] ERROR: SSD1306 allocation failed");
        Serial.println("[DISPLAY] Check I2C wiring and address (0x3C or 0x3D)");
        return;
    }
    
    Serial.println("[DISPLAY] OLED initialized successfully");
    
    // Show splash screen
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    display.setCursor(0, 5);
    display.println("=====================");
    display.setCursor(6, 20);
    display.setTextSize(2);
    display.println("WELCOME TO");
    display.setCursor(26, 42);
    display.setTextSize(1);
    display.println("EJAZ PROJECT");
    display.setCursor(0, 53);
    display.println("=====================");
    display.display();
    delay(2000);
}

// ============================================================================
// UPDATE MAIN DISPLAY SCREEN - Shows primary sensor values
// ============================================================================
void update_display(float temp_inlet, float temp_outlet, float pressure, 
                   float flue_temp, float water_level, float fuel_flow,
                   float efficiency, int system_status) {
    
    static int lastStatus = -1;
    bool statusChanged = (system_status != lastStatus);
    lastStatus = system_status;

    if(!statusChanged && (millis() - lastDisplayUpdate < DISPLAY_UPDATE_INTERVAL)) {
        return; // Limit update frequency to prevent flickering, except when status changes
    }
    lastDisplayUpdate = millis();
    
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    
    // Header
    display.setCursor(0, 0);
    display.println("=== BOILER MONITOR ===");
    
    // Temperature readings (Line 1)
    display.setCursor(0, 10);
    display.print("In: ");
    display.print(temp_inlet, 1);
    display.print("C");
    
    display.setCursor(68, 10);
    display.print("Out: ");
    display.print(temp_outlet, 1);
    display.print("C");
    
    // Pressure & Flue Temp (Line 2)
    display.setCursor(0, 20);
    display.print("Pr: ");
    display.print(pressure, 1);
    display.print("bar");
    
    display.setCursor(68, 20);
    display.print("Fl: ");
    display.print(flue_temp, 0);
    display.print("C");
    
    // Water Level & Fuel Flow (Line 3)
    display.setCursor(0, 30);
    display.print("Wt: ");
    display.print(water_level, 0);
    display.print("%");
    
    display.setCursor(68, 30);
    display.print("Flw: ");
    display.print(fuel_flow, 1);
    display.print("m3");
    
    // Efficiency (Line 4)
    display.setCursor(0, 41);
    display.print("Eff: ");
    display.print(efficiency, 1);
    display.print("%");
    
    // Status Bar (Line 5)
    display.setCursor(0, 52);
    display.print("Status: ");
    if (system_status == 1) {
        display.print("CRITICAL");
    } else if (system_status == 2) {
        display.print("WARNING");
    } else {
        display.print("NORMAL");
    }
    
    display.display();
}

// ============================================================================
// DISPLAY DETAILED SENSOR VALUES
// ============================================================================
void display_detailed_info(float temp_inlet, float temp_outlet, 
                          float temp_flue, float pressure, 
                          float water_level, float fuel_flow) {
    
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    
    display.setCursor(0, 0);
    display.println("=== DETAILED VALUES ===");
    
    display.setCursor(0, 10);
    display.print("Inlet: ");
    display.println(temp_inlet, 1);
    
    display.setCursor(65, 10);
    display.print("Outlet: ");
    display.println(temp_outlet, 1);
    
    display.setCursor(0, 20);
    display.print("Flue: ");
    display.println(temp_flue, 1);
    
    display.setCursor(65, 20);
    display.print("Press: ");
    display.println(pressure, 2);
    
    display.setCursor(0, 30);
    display.print("Level: ");
    display.println(water_level, 1);
    
    display.setCursor(65, 30);
    display.print("Fuel: ");
    display.println(fuel_flow, 2);
    
    display.setCursor(0, 54);
    display.println("(Switch Screen Every 5s)");
    
    display.display();
}

// ============================================================================
// DISPLAY ALERT/WARNING SCREEN
// ============================================================================
void display_alert(const char* alert_title, const char* alert_msg) {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    
    // Flash effect for alerts
    display.setTextSize(2);
    display.setCursor(10, 15);
    display.println("!! ALERT !!");
    
    display.setTextSize(1);
    display.setCursor(0, 35);
    display.println(alert_title);
    
    display.setCursor(0, 45);
    display.println(alert_msg);
    
    display.display();
}

// ============================================================================
// DISPLAY ERROR MESSAGE
// ============================================================================
void display_error(const char* error_msg) {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    
    display.setCursor(0, 10);
    display.println("ERROR");
    display.println("----");
    display.setCursor(0, 30);
    display.println(error_msg);
    
    display.display();
}

// ============================================================================
// DISPLAY CONNECTION STATUS
// ============================================================================
void display_connection_status(bool wifi_connected, bool mqtt_connected) {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(WHITE);
    
    display.setCursor(20, 15);
    display.println("SYSTEM STATUS");
    
    display.setCursor(0, 30);
    display.print("WiFi: ");
    display.println(wifi_connected ? "[CONNECTED]" : "[FAILED]");
    
    display.setCursor(0, 40);
    display.print("MQTT: ");
    display.println(mqtt_connected ? "[CONNECTED]" : "[FAILED]");
    
    display.setCursor(0, 54);
    display.println("========================");
    
    display.display();
}
