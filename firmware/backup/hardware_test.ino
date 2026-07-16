/*
 * Boiler Automation System - Hardware Test Code
 * -------------------------------------------
 * Reads 6 potentiometers from ADC1 pins and displays raw & mapped values.
 * Use this to verify your hardware connections before moving to MQTT.
 */

// Define the ADC pins for ESP32
const int potPins[] = {32, 33, 34, 35, 36, 39};
const char* sensorNames[] = {
  "Boiler Temp", 
  "Steam Pressure", 
  "Water Level", 
  "Fuel Flow", 
  "Oxygen Level", 
  "Vibration"
};

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n--- Boiler Automation Hardware Test ---");
  Serial.println("Testing 6 Potentiometers on ESP32...");
  
  // ESP32 analog resolution is 12-bit (0-4095) by default 
}

void loop() {
  Serial.println("\n--- Current Sensor Readings ---");
  
  for (int i = 0; i < 6; i++) {
    int rawValue = analogRead(potPins[i]);
    
    // Map values to realistic ranges for testing (ESP32: 0-4095)
    float mappedValue = 0;
    if (i == 0) mappedValue = map(rawValue, 0, 4095, 20, 350);  // Temp: 20-350 C
    if (i == 1) mappedValue = map(rawValue, 0, 4095, 0, 15);   // Pressure: 0-15 bar
    if (i == 2) mappedValue = map(rawValue, 0, 4095, 0, 100);  // Water: 0-100 %
    if (i == 3) mappedValue = map(rawValue, 0, 4095, 0, 10);   // Fuel: 0-10 units
    if (i == 4) mappedValue = map(rawValue, 0, 4095, 0, 21);   // Oxygen: 0-21 %
    if (i == 5) mappedValue = map(rawValue, 0, 4095, 0, 100);  // Vibration: 0-100 %

    Serial.print(sensorNames[i]);
    Serial.print(": ");
    Serial.print(mappedValue);
    Serial.print(" (Raw: ");
    Serial.print(rawValue);
    Serial.println(")");
  }
  
  delay(2000); // Wait 2 seconds before next reading
}
