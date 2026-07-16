/*
╔═══════════════════════════════════════════════════════════════════════════════╗
║           BOILER AUTOMATION SYSTEM - ESP32-S3 FIRMWARE                        ║
║           Hardware Connection & Setup Guide (Embedded)                        ║
╚═══════════════════════════════════════════════════════════════════════════════╝
*/

#include <Arduino.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <esp_task_wdt.h>
#include "display.h"

// --- WiFi & MQTT Configuration ---
const char* ssid = "ssss";           // Set to 'Ejaz' as requested by user
const char* password = "123456789";   
const char* mqtt_server = "broker.hivemq.com";   
const int mqtt_port = 1883;
const char* mqtt_topic_publish = "ejaz_boiler_sys_737/sensors";
const char* mqtt_topic_subscribe = "ejaz_boiler_sys_737/control";

WiFiClient espClient;
PubSubClient client(espClient);

// --- Pin Definitions (ESP32-S3 ADC1) ---
const int pinInletTemp = 1;          // GPIO 1: Inlet Temperature (20-60°C)
const int pinOutletTemp = 2;         // GPIO 2: Outlet Temperature (100-350°C)
const int pinSteamPressure = 3;      // GPIO 3: Steam Pressure (0-18 bar)
const int pinFlueGasTemp = 4;        // GPIO 4: Flue Gas Temp (100-400°C)
const int pinWaterLevel = 5;         // GPIO 5: Water Level (0-100%)
const int pinFuelFlow = 6;           // GPIO 6: Fuel Flow (0-6 m³/hr)
const int BUZZER_PIN = 42;           // GPIO 42: Active Buzzer 

// --- FreeRTOS Shared Variables and Mutex ---
SemaphoreHandle_t sensorMutex;

struct SensorData {
  float inletTemp;
  float outletTemp;
  float steamPressure;
  float flueGasTemp;
  float waterLevel;
  float fuelFlow;
  int systemStatus;                  // 0=NORMAL, 1=CRITICAL, 2=WARNING
  bool newDataAvailable;
} sharedData;

// Command enum for Buzzer control
enum ControlCommand {
  CMD_NORMAL,
  CMD_REDUCE_LOAD,
  CMD_SHUTDOWN
};

volatile ControlCommand currentCommand = CMD_NORMAL;
volatile float currentEfficiency = 0.0;
volatile bool forcePublish = false;

// --- Task Declarations ---
void sensorSafetyTask(void *pvParameters);
void wifiMqttTask(void *pvParameters);

// --- WiFi Connection (Called from Core 0 Task) ---
void setup_wifi() {
  Serial.println();
  Serial.print("Connecting to ");
  Serial.println(ssid);
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
}

// --- Callback for incoming MQTT messages ---
void callback(char* topic, byte* payload, unsigned int length) {
  String message = "";
  for (unsigned int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  
  Serial.print("Command received [");
  Serial.print(topic);
  Serial.print("]: ");
  Serial.println(message);

  String commandStr = message;
  int colonIndex = message.indexOf(':');
  if (colonIndex != -1) {
    commandStr = message.substring(0, colonIndex);
    String effStr = message.substring(colonIndex + 1);
    currentEfficiency = effStr.toFloat();
  }

  if (commandStr == "SHUTDOWN") {
    currentCommand = CMD_SHUTDOWN;
    Serial.println(">>> CRITICAL SHUTDOWN INITIATED! <<<");
  } else if (commandStr == "REDUCE_LOAD") {
    currentCommand = CMD_REDUCE_LOAD;
    Serial.println(">>> WARNING: REDUCING LOAD... <<<");
  } else {
    currentCommand = CMD_NORMAL;
    Serial.println(">>> System status: NORMAL <<<");
  }
}

// --- Fully non-blocking MQTT connect attempt (single try) ---
bool tryMqttConnect() {
  Serial.print("Attempting MQTT connection...");
  if (client.connect("ESP32S3BoilerClient")) {
    Serial.println("connected");
    client.subscribe(mqtt_topic_subscribe);
    return true;
  } else {
    Serial.print("failed, rc=");
    Serial.print(client.state());
    Serial.println(" will retry later");
    return false;
  }
}

// --- SETUP (Runs on Core 1 default loopTask) ---
void setup() {
  Serial.begin(115200);
  
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);

  init_display();
  
  sensorMutex = xSemaphoreCreateMutex();
  if (sensorMutex == NULL) {
    Serial.println("Error creating Sensor Mutex!");
  }
  
  sharedData.newDataAvailable = false;

  xTaskCreatePinnedToCore(
    sensorSafetyTask,      
    "SensorSafetyTask",    
    4096,                  
    NULL,                  
    2,                     
    NULL,                  
    1                      
  );

  xTaskCreatePinnedToCore(
    wifiMqttTask,          
    "WiFiMqttTask",        
    8192,                  
    NULL,                  
    1,                     
    NULL,                  
    0                      
  );
}

void loop() {
  vTaskDelay(pdMS_TO_TICKS(1000));
}

// --- TASK 1: Sensor Reading & Actuator Safety Control (Core 1) ---
void sensorSafetyTask(void *pvParameters) {
  Serial.print("Sensor & Safety Task started on Core: ");
  Serial.println(xPortGetCoreID());

  // =========================================================================
  // STARTUP STABILIZATION: Buzzer 5 seconds tak OFF rahega boot ke baad
  // Taake potentiometers ko normal position par set kar sakein
  // =========================================================================
  unsigned long bootTime = millis();
  const unsigned long STABILIZATION_MS = 5000;  // 5 second warm-up
  bool systemStabilized = false;

  // --- Persistent state for mode tracking ---
  static int confirmedMode = 0;      // 0=NORMAL, 1=CRITICAL, 2=WARNING
  static int candidateMode = 0;      // What the current readings suggest
  static int debounceCount = 0;      // Consecutive readings agreeing
  const int DEBOUNCE_REQUIRED = 3;   // Need 3 readings (300ms) to confirm

  while (true) {
    int raw_inlet = analogRead(pinInletTemp);
    int raw_outlet = analogRead(pinOutletTemp);
    int raw_steam = analogRead(pinSteamPressure);
    int raw_flue = analogRead(pinFlueGasTemp);
    int raw_water = analogRead(pinWaterLevel);
    int raw_fuel = analogRead(pinFuelFlow);
    
    float inletTemp = map(raw_inlet, 0, 4095, 20, 60);           
    float outletTemp = map(raw_outlet, 0, 4095, 100, 350);       
    float steamPressure = map(raw_steam, 0, 4095, 0, 18);
    float flueGasTemp = map(raw_flue, 0, 4095, 100, 400);        
    float waterLevel = map(raw_water, 0, 4095, 0, 100);          
    float fuelFlow = map(raw_fuel, 0, 4095, 0, 6);               

    if (xSemaphoreTake(sensorMutex, pdMS_TO_TICKS(100)) == pdTRUE) {
      sharedData.inletTemp = inletTemp;
      sharedData.outletTemp = outletTemp;
      sharedData.steamPressure = steamPressure;
      sharedData.flueGasTemp = flueGasTemp;
      sharedData.waterLevel = waterLevel;
      sharedData.fuelFlow = fuelFlow;
      sharedData.systemStatus = confirmedMode; // Initialize/default until logic confirms it below, or update it after logic runs
      sharedData.newDataAvailable = true;
      xSemaphoreGive(sensorMutex);
    }

    // =========================================================================
    // STARTUP CHECK: Pehle buzzer OFF rahega
    // =========================================================================
    if (!systemStabilized) {
      if (millis() - bootTime < STABILIZATION_MS) {
        digitalWrite(BUZZER_PIN, LOW);  // Buzzer forced OFF during startup
        vTaskDelay(pdMS_TO_TICKS(100));
        continue;  // Skip alarm checks during warm-up
      } else {
        systemStabilized = true;
        Serial.println("[SAFETY] System stabilized - Buzzer alarm monitoring ACTIVE");
      }
    }

    // =========================================================================
    // BUZZER ALARM LOGIC - DIRECT POT PERCENTAGE (HYSTERESIS + DEBOUNCE)
    // =========================================================================
    //
    //  Pot  0% to  74%  → NORMAL MODE   → Buzzer: OFF
    //  Pot 75% to  84%  → CRITICAL MODE → Buzzer: CONTINUOUS BEEP (lagatar ON)
    //  Pot 85% to 100%  → WARNING MODE  → Buzzer: BEEP 200ms → PAUSE 1s → BEEP
    //
    //  HYSTERESIS (2% buffer to prevent jitter at boundaries):
    //    - ENTER Critical at 75%  →  EXIT back to Normal at 73%
    //    - ENTER Warning  at 85%  →  EXIT back to Critical at 83%
    //
    //  DEBOUNCE: Mode changes only after 3 consecutive same readings (300ms)
    // =========================================================================

    // --- Calculate DIRECT pot rotation percentage for each potentiometer ---
    float pct_inlet  = (raw_inlet  / 4095.0) * 100.0;
    float pct_outlet = (raw_outlet / 4095.0) * 100.0;
    float pct_steam  = (raw_steam  / 4095.0) * 100.0;
    float pct_flue   = (raw_flue   / 4095.0) * 100.0;
    float pct_water  = (raw_water  / 4095.0) * 100.0;
    float pct_fuel   = (raw_fuel   / 4095.0) * 100.0;

    // Find the MAXIMUM percentage among all active potentiometers
    float maxPct = pct_inlet;
    if (pct_outlet > maxPct) maxPct = pct_outlet;
    if (pct_steam  > maxPct) maxPct = pct_steam;
    if (pct_flue   > maxPct) maxPct = pct_flue;
    if (pct_water  > maxPct) maxPct = pct_water;
    if (pct_fuel   > maxPct) maxPct = pct_fuel;

    // Log all potentiometer percentages once per second for debugging hardware wiring/floating pins
    static unsigned long lastLogTime = 0;
    if (millis() - lastLogTime >= 1000) {
      lastLogTime = millis();
      Serial.printf("[POTS] In: %.1f%% | Out: %.1f%% | Steam: %.1f%% | Flue: %.1f%% | Water: %.1f%% | Fuel: %.1f%% | Max: %.1f%% | Mode: %s\n",
                    pct_inlet, pct_outlet, pct_steam, pct_flue, pct_water, pct_fuel, maxPct,
                    (confirmedMode == 0 ? "NORMAL" : (confirmedMode == 1 ? "CRITICAL" : "WARNING")));
    }

    // --- Determine raw mode using direct threshold checks on each sensor with HYSTERESIS ---
    int rawMode = 0;

    if (confirmedMode == 2) {
      // Currently in WARNING (85%+): Check if ANY active pot is still above warning exit threshold (83%)
      bool stillWarning = (pct_inlet >= 83.0 || pct_outlet >= 83.0 || pct_steam >= 83.0 || pct_flue >= 83.0 || pct_water >= 83.0 || pct_fuel >= 83.0);
      bool rawCritical   = (pct_inlet >= 75.0 || pct_outlet >= 75.0 || pct_steam >= 75.0 || pct_flue >= 75.0 || pct_water >= 75.0 || pct_fuel >= 75.0);
      
      if (stillWarning) {
        rawMode = 2;  // Stay in WARNING
      } else if (rawCritical) {
        rawMode = 1;  // Drop to CRITICAL
      } else {
        rawMode = 0;  // Drop to NORMAL
      }
    }
    else if (confirmedMode == 1) {
      // Currently in CRITICAL (75%-84%): Check if ANY active pot goes above warning enter threshold (85%)
      bool rawWarning    = (pct_inlet >= 85.0 || pct_outlet >= 85.0 || pct_steam >= 85.0 || pct_flue >= 85.0 || pct_water >= 85.0 || pct_fuel >= 85.0);
      bool stillCritical = (pct_inlet >= 73.0 || pct_outlet >= 73.0 || pct_steam >= 73.0 || pct_flue >= 73.0 || pct_water >= 73.0 || pct_fuel >= 73.0);
      
      if (rawWarning) {
        rawMode = 2;  // Escalate to WARNING
      } else if (stillCritical) {
        rawMode = 1;  // Stay in CRITICAL
      } else {
        rawMode = 0;  // Drop to NORMAL
      }
    }
    else {
      // Currently NORMAL (<75%): Check if ANY active pot crosses enter thresholds
      bool rawWarning  = (pct_inlet >= 85.0 || pct_outlet >= 85.0 || pct_steam >= 85.0 || pct_flue >= 85.0 || pct_water >= 85.0 || pct_fuel >= 85.0);
      bool rawCritical = (pct_inlet >= 75.0 || pct_outlet >= 75.0 || pct_steam >= 75.0 || pct_flue >= 75.0 || pct_water >= 75.0 || pct_fuel >= 75.0);
      
      if (rawWarning) {
        rawMode = 2;  // Enter WARNING
      } else if (rawCritical) {
        rawMode = 1;  // Enter CRITICAL
      } else {
        rawMode = 0;  // Stay NORMAL
      }
    }

    // --- DEBOUNCE: Mode change only after consecutive same readings ---
    if (rawMode != confirmedMode) {
      if (rawMode == candidateMode) {
        debounceCount++;
      } else {
        candidateMode = rawMode;
        debounceCount = 1;
      }
      
      if (debounceCount >= DEBOUNCE_REQUIRED) {
        confirmedMode = rawMode;
        debounceCount = 0;
        forcePublish = true; // Trigger instant MQTT publication to update dashboard
        if (confirmedMode == 2) {
          Serial.printf("[ALARM] >>> WARNING MODE (pot %.1f%%) — Beep-Pause-Beep <<<\n", maxPct);
        } else if (confirmedMode == 1) {
          Serial.printf("[ALARM] >>> CRITICAL MODE (pot %.1f%%) — Continuous Beep <<<\n", maxPct);
        } else {
          Serial.printf("[ALARM] >>> NORMAL MODE (pot %.1f%%) — Buzzer OFF <<<\n", maxPct);
        }
      }
    } else {
      debounceCount = 0;
      candidateMode = confirmedMode;
    }

    // =========================================================================
    // BUZZER CONTROL — Based on confirmedMode
    // =========================================================================
    static unsigned long warnLastToggle = 0;
    static bool warnBuzzerON = false;

    if (confirmedMode == 2) {
      // WARNING MODE (85%+): BEEP 200ms → PAUSE 1000ms → repeat
      unsigned long now = millis();
      if (warnBuzzerON && (now - warnLastToggle >= 200)) {
        warnBuzzerON = false;
        digitalWrite(BUZZER_PIN, LOW);
        warnLastToggle = now;
      } else if (!warnBuzzerON && (now - warnLastToggle >= 1000)) {
        warnBuzzerON = true;
        digitalWrite(BUZZER_PIN, HIGH);
        warnLastToggle = now;
      }
    }
    else if (confirmedMode == 1) {
      // CRITICAL MODE (75-84%): Buzzer CONTINUOUSLY ON
      warnBuzzerON  = false;
      warnLastToggle = 0;
      digitalWrite(BUZZER_PIN, HIGH);
    }
    else {
      // NORMAL MODE (<75%): Buzzer OFF
      warnBuzzerON  = false;
      warnLastToggle = 0;
      digitalWrite(BUZZER_PIN, LOW);
    }

    // =========================================================================
    // DISPLAY STATUS — Based on confirmedMode
    // 0 = NORMAL, 1 = CRITICAL, 2 = WARNING
    // =========================================================================
    int displayStatus = confirmedMode;

    // Update shared data system status under mutex
    if (xSemaphoreTake(sensorMutex, pdMS_TO_TICKS(10)) == pdTRUE) {
      sharedData.systemStatus = confirmedMode;
      xSemaphoreGive(sensorMutex);
    }

    // Update OLED Display directly from Core 1 to prevent multi-core I2C bus crash
    update_display(inletTemp, outletTemp, steamPressure, flueGasTemp, waterLevel, fuelFlow, currentEfficiency, displayStatus);

    vTaskDelay(pdMS_TO_TICKS(100));
  }
}

// --- TASK 2: Wi-Fi, MQTT & Background Network operations (Core 0) ---
void wifiMqttTask(void *pvParameters) {
  Serial.print("WiFi & MQTT Task started on Core: ");
  Serial.println(xPortGetCoreID());

  esp_task_wdt_delete(NULL);

  setup_wifi();
  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);

  unsigned long lastPublishTime = 0;
  unsigned long lastMqttAttempt = 0;
  unsigned long lastWifiCheck = 0;
  bool wifiWasConnected = false;
  bool dnsConfigured = false;

  while (true) {
    if (millis() - lastWifiCheck >= 2000) {
      lastWifiCheck = millis();
      
      if (WiFi.status() == WL_CONNECTED) {
        if (!wifiWasConnected) {
          Serial.println("\nWiFi connected!");
          Serial.print("IP address: ");
          Serial.println(WiFi.localIP());
          wifiWasConnected = true;
          
          if (!dnsConfigured) {
            IPAddress dns1(8, 8, 8, 8);
            IPAddress dns2(8, 8, 4, 4);
            WiFi.config(WiFi.localIP(), WiFi.gatewayIP(), WiFi.subnetMask(), dns1, dns2);
            Serial.println("DNS set to 8.8.8.8 / 8.8.4.4");
            dnsConfigured = true;
          }
        }
      } else {
        if (wifiWasConnected) {
          Serial.println("[WiFi] Connection lost! Reconnecting...");
          wifiWasConnected = false;
          dnsConfigured = false;
        } else {
          Serial.print(".");
        }
        WiFi.disconnect();
        WiFi.begin(ssid, password);
      }
    }

    if (wifiWasConnected && !client.connected()) {
      if (millis() - lastMqttAttempt >= 5000) {
        lastMqttAttempt = millis();
        tryMqttConnect();
      }
    }
    
    if (client.connected()) {
      client.loop();
    }

    if ((millis() - lastPublishTime >= 1000) || forcePublish) {
      forcePublish = false; // Reset instant publish request flag
      float inlet_t = 0, outlet_t = 0, steam_p = 0, flue_t = 0, water_l = 0, fuel_f = 0;
      int sys_status = 0;
      bool dataFetched = false;

      if (xSemaphoreTake(sensorMutex, pdMS_TO_TICKS(50)) == pdTRUE) {
        inlet_t = sharedData.inletTemp;
        outlet_t = sharedData.outletTemp;
        steam_p = sharedData.steamPressure;
        flue_t = sharedData.flueGasTemp;
        water_l = sharedData.waterLevel;
        fuel_f = sharedData.fuelFlow;
        sys_status = sharedData.systemStatus;
        sharedData.newDataAvailable = false;
        dataFetched = true;
        xSemaphoreGive(sensorMutex);
      }

      if (dataFetched) {
        String payload = "{";
        payload += "\"inlet_temperature_C\":" + String(inlet_t) + ",";
        payload += "\"outlet_temperature_C\":" + String(outlet_t) + ",";
        payload += "\"steam_pressure_bar\":" + String(steam_p) + ",";
        payload += "\"flue_gas_temperature_C\":" + String(flue_t) + ",";
        payload += "\"water_level_percent\":" + String(water_l) + ",";
        payload += "\"fuel_flow_m3_hr\":" + String(fuel_f) + ",";
        payload += "\"system_status\":" + String(sys_status);
        payload += "}";

        Serial.print("[SENSORS] ");
        Serial.println(payload);

        if (client.connected()) {
          client.publish(mqtt_topic_publish, payload.c_str());
          Serial.println("[MQTT] Published OK");
        } else {
          Serial.println("[MQTT] Not connected - data shown locally only");
        }
        lastPublishTime = millis();
      }
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
}