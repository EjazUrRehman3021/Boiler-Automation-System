#include <Arduino.h>

// ESP32 compatible pins
#define ENCODER_CLK 18
#define ENCODER_DT  19
#define ENCODER_SW  21

int last_clk_state;
int menu_index = 0;

void init_encoder() {
    pinMode(ENCODER_CLK, INPUT);
    pinMode(ENCODER_DT, INPUT);
    pinMode(ENCODER_SW, INPUT_PULLUP);
    last_clk_state = digitalRead(ENCODER_CLK);
}

void check_encoder() {
    int clk_state = digitalRead(ENCODER_CLK);
    if (clk_state != last_clk_state && clk_state == HIGH) {
        if (digitalRead(ENCODER_DT) != clk_state) {
            menu_index++;
        } else {
            menu_index--;
        }
        Serial.print("Menu Index: ");
        Serial.println(menu_index);
    }
    last_clk_state = clk_state;
}
