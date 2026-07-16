#ifndef DISPLAY_H
#define DISPLAY_H

#include <Arduino.h>

// ============================================================================
// OLED DISPLAY HEADER FILE
// ============================================================================
// SSD1306 128x64 OLED Display Driver for ESP32-S3
// I2C Communication on GPIO 8 (SDA) and GPIO 9 (SCL)
// Default I2C Address: 0x3C
// ============================================================================

/**
 * @brief Initialize OLED display with splash screen
 * Should be called once in setup()
 */
void init_display();

/**
 * @brief Update main display with primary sensor values and efficiency
 * @param temp_inlet Inlet temperature in Celsius
 * @param temp_outlet Outlet temperature in Celsius
 * @param pressure Steam pressure in bar
 * @param flue_temp Flue gas temperature in Celsius
 * @param water_level Water level as percentage (0-100)
 * @param fuel_flow Fuel flow rate in m³/hr
 * @param efficiency Boiler efficiency percentage (0-100)
 * @param system_status System command/status (0=NORMAL, 1=REDUCE_LOAD, 2=SHUTDOWN)
 */
void update_display(float temp_inlet, float temp_outlet, float pressure, 
                   float flue_temp, float water_level, float fuel_flow,
                   float efficiency, int system_status);

/**
 * @brief Display detailed sensor information on second screen
 * @param temp_inlet Inlet temperature in Celsius
 * @param temp_outlet Outlet temperature in Celsius
 * @param temp_flue Flue gas temperature in Celsius
 * @param pressure Steam pressure in bar
 * @param water_level Water level as percentage
 * @param fuel_flow Fuel flow rate in m³/hr
 */
void display_detailed_info(float temp_inlet, float temp_outlet, 
                          float temp_flue, float pressure, 
                          float water_level, float fuel_flow);

/**
 * @brief Display alert/warning message on screen
 * @param alert_title Title of the alert (max 20 chars)
 * @param alert_msg Alert message (max 20 chars)
 * 
 * Example: display_alert("HIGH TEMP", "Outlet > 300C")
 */
void display_alert(const char* alert_title, const char* alert_msg);

/**
 * @brief Display error message
 * @param error_msg Error description (max 20 chars per line)
 * 
 * Example: display_error("I2C Not Found")
 */
void display_error(const char* error_msg);

/**
 * @brief Display system connection status
 * @param wifi_connected WiFi connection status
 * @param mqtt_connected MQTT connection status
 */
void display_connection_status(bool wifi_connected, bool mqtt_connected);

#endif // DISPLAY_H
