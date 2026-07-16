#include <Arduino.h>

typedef enum {
    STATE_IDLE,
    STATE_STARTING,
    STATE_RUNNING,
    STATE_FAULT,
    STATE_EMERGENCY_SHUTDOWN
} BoilerState;

BoilerState current_state = STATE_IDLE;

void update_state_machine(float pressure, float temperature, int flame) {
    switch (current_state) {
        case STATE_IDLE:
            if (flame) current_state = STATE_STARTING;
            break;
            
        case STATE_STARTING:
            if (temperature > 40.0) current_state = STATE_RUNNING;
            break;
            
        case STATE_RUNNING:
            if (pressure > 10.0 || temperature > 200.0) {
                current_state = STATE_EMERGENCY_SHUTDOWN;
            } else if (!flame) {
                current_state = STATE_FAULT;
            }
            break;
            
        case STATE_FAULT:
            if (flame) current_state = STATE_RUNNING;
            break;
            
        case STATE_EMERGENCY_SHUTDOWN:
            // Requires manual reset
            break;
    }
}

const char* get_state_name() {
    switch (current_state) {
        case STATE_IDLE: return "IDLE";
        case STATE_STARTING: return "STARTING";
        case STATE_RUNNING: return "RUNNING";
        case STATE_FAULT: return "FAULT";
        case STATE_EMERGENCY_SHUTDOWN: return "EMERGENCY";
        default: return "UNKNOWN";
    }
}
