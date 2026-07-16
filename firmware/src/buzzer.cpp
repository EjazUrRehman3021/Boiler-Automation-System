#include <Arduino.h>

#define BUZZER_PIN 23 // Example GPIO

void init_buzzer() {
    pinMode(BUZZER_PIN, OUTPUT);
    digitalWrite(BUZZER_PIN, LOW);
}

void alert_beep() {
    for(int i=0; i<3; i++) {
        digitalWrite(BUZZER_PIN, HIGH);
        delay(100);
        digitalWrite(BUZZER_PIN, LOW);
        delay(100);
    }
}

void emergency_siren() {
    digitalWrite(BUZZER_PIN, HIGH);
}

void stop_buzzer() {
    digitalWrite(BUZZER_PIN, LOW);
}
