#ifndef SENSORS_H
#define SENSORS_H

#include <Arduino.h>

// Structure to hold all 9 sensor values
typedef struct {
    float temp_inlet;
    float temp_outlet;
    float temp_flue;
    float pressure_steam;
    float water_level;
    float fuel_flow;
    float water_flow;
    float gas_smoke;
    int flame_status; // 1 for OK, 0 for NO FLAME
} BoilerData;

void init_sensors();
BoilerData read_all_sensors();

#endif
