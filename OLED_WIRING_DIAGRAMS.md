# OLED Display - Wiring Diagrams & Quick Reference

## Pin Connection Summary (MOST IMPORTANT)

```
┌─────────────────────────────────────────────────────────────┐
│                  QUICK PIN REFERENCE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  OLED Pin          →  ESP32-S3 Pin      Wire Color         │
│  ─────────────────────────────────────────────────────────  │
│  VCC               →  3.3V               RED                │
│  GND               →  GND                BLACK              │
│  SCL (Serial Clock) → GPIO 9             YELLOW             │
│  SDA (Serial Data)  → GPIO 8             GREEN              │
│                                                              │
│  PULL-UP RESISTORS (Required!):                            │
│  ─────────────────────────────────────────────────────────  │
│  4.7kΩ Resistor    →  Between SCL + 3.3V                   │
│  4.7kΩ Resistor    →  Between SDA + 3.3V                   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Physical Wiring - Step by Step

### Step 1: Identify OLED Pins
```
           ┌──────────────┐
           │  SSD1306     │
           │   OLED       │
        GND│ ●            │
        VCC│ ●            │
        SCL│ ●            │
        SDA│ ●            │
           │              │
           └──────────────┘
         128x64 Display
```

### Step 2: Find ESP32-S3 I2C Pins
```
ESP32-S3 Dev Board (Top View)
═══════════════════════════════════════════════════════════════
                     USB Type-C
                          ↓
                    ┌──────────────┐
                    │              │
  GND ●●●●●●●●●●●●●│ ESP32-S3     │●●●●●●●●●●●●● 3.3V
  IO2 ●            │              │            ● IO46
  IO1 ●            │              │            ● IO45
  IO42 ●           │              │            ● IO48
  IO41 ●           │  DEVKIT-1    │            ● IO47
  IO40 ●           │              │            ● IO21
  IO39 ●           │              │            ● IO20
  IO38 ●           │              │            ● IO19
  IO37 ●           │              │            ● IO18
  IO36 ●           │              │            ● IO17
  IO35 ●           │              │            ● IO16
  IO34 ●           │              │            ● IO15
  IO33 ●           │              │            ● IO14
  IO32 ●           │              │            ● IO13
  IO31 ●           │              │            ● IO12
  IO30 ●           │              │            ● IO11
  IO29 ●           │              │            ● IO10
  IO28 ●           │              │            ● IO9  ← SCL
  IO27 ●           │              │            ● IO8   ← SDA
  IO26 ●           │              │            ● IO7
  IO25 ●           └──────────────┘            ● IO6
  GND ●●●●●●●●●●●●●                          ● GND
═══════════════════════════════════════════════════════════════
```

### Step 3: Connection Diagram (Breadboard View)

```
ESP32-S3                          OLED Display
┌─────────────────┐              ┌────────────┐
│ Positive Rail   │              │ VCC (Red)  │
├─────────────────┤              │ GND (Blk)  │
│ 3.3V ●──────────┼──────────────┤            │
│      │ R₁ 4.7k  │              │ SCL (Yel)  │
│      │          │              │ SDA (Grn)  │
│ GND  ●──────────┼──────────────┤            │
│ GPIO9●────┐     │              │            │
│ GPIO8●────┼──┐  │              │            │
│      │    │  │  │              │            │
├──────┤    │  │  │              ├────────────┤
│ Negative Rail  │              
└─────────────────┘              

R₁ = 4.7kΩ from GPIO9 to 3.3V (SCL pull-up)
R₂ = 4.7kΩ from GPIO8 to 3.3V (SDA pull-up)
```

---

## Complete Circuit Schematic

```
                    ┌─────────────────────────────────────┐
                    │      ESP32-S3 Board                 │
                    │ ┌─────────────────────────────────┐ │
                    │ │      3.3V (VCC)                 │ │
                    │ │          │                       │ │
                    │ │     ┌────┴────┬─────┐            │ │
                    │ │     │         │     │            │ │
                    │ │    R₁(4.7k)  R₂    GND           │ │
                    │ │     │        (4.7k)              │ │
                    │ │     │         │     │            │ │
                    │ │     ├─────────┤     │            │ │
                    │ │ GND │  GPIO8  GPIO9 GND          │ │
                    │ │  ●──┼──(SDA)──(SCL)──●           │ │
                    │ │     │  (I2C Data)    │           │ │
                    │ └─────────────────────────────────┘ │
                    │                                     │
                    └─────────────────────────────────────┘
                               ↓ I2C Lines
                    ┌─────────────────────────────────────┐
                    │   SSD1306 OLED Display              │
                    │ ┌─────────────────────────────────┐ │
                    │ │   GND  VCC  SCL  SDA            │ │
                    │ │    ●    ●    ●    ●             │ │
                    │ │    │    │    │    │             │ │
                    │ │ (Black)(Red)(Yel)(Grn)          │ │
                    │ │ 128x64 OLED Display              │ │
                    │ │ ┌─────────────────────────────┐ │ │
                    │ │ │                             │ │ │
                    │ │ │     (Display Area)          │ │ │
                    │ │ │                             │ │ │
                    │ │ └─────────────────────────────┘ │ │
                    │ └─────────────────────────────────┘ │
                    │                                     │
                    └─────────────────────────────────────┘
```

---

## Practical Breadboard Layout

```
Breadboard Connection Guide (Top View)

  POWER RAIL       Component Area         SIGNAL AREA
  ┌──────────┐     ┌───────────────┐      ┌──────────────┐
  │ + │ - +  │     │               │      │ GPIO8 (SDA)  │
  │──────────│     │   OLED        │      │ GPIO9 (SCL)  │
  │ ●   ●  ● │     │  Display      │      │ 3.3V         │
  │ │   │  │ │     │   Connected   │      │ GND          │
  │ │   │  └─┼─────┼───────────────┼──────┘              │
  │ │   │    │     │               │                    │
  │ │   │   R₁    │   VCC │ GND    │                    │
  │ │   │  4.7k   │   SCL │ SDA    │                    │
  │ │   │    │     │    ●  │ ●     │                    │
  │ │   └────┼─────┼────┘  └──┐    │                    │
  │ │        │     │          │    │                    │
  │ │      R₂(4.7k) ││        │    │
  │ │        │     │          │    │                    │
  │ 3.3V ●───┼──┬──┼──────────┘    │                    │
  │ GND  ●───┴──┴──┼────────────────┘                    │
  └──────────────────────────────────────────────────────┘
       ↑      ↑    ↑
       │      │    └─ Connect to OLED VCC
       │      └────── Connect to OLED GND  
       └───────────── Connect to 3.3V

Color Legend:
R₁, R₂ = 4.7kΩ Pull-up Resistors (CRITICAL!)
● = Connection Point
```

---

## I2C Pin Mapping for ESP32-S3

| GPIO Pin | Function | Wire Color | OLED Pin |
|----------|----------|-----------|----------|
| 3.3V | Power | Red | VCC |
| GND | Ground | Black | GND |
| 8 | I2C Data (SDA) | Green | SDA |
| 9 | I2C Clock (SCL) | Yellow | SCL |

---

## Testing the Connection

### Test 1: Visual Inspection
```
✓ All wires firmly inserted
✓ No bent or damaged pins
✓ OLED display shows small red/blue indicator light
✓ No smoke or burnt components
✓ Correct wire colors used
```

### Test 2: Voltage Check (with Multimeter)
```
Red probe at 3.3V, Black probe at GND:
✓ Reading: ~3.3V ✓

Red probe at GPIO8 (SDA), Black probe at GND:
✓ Reading: ~3.3V (floating) or 0V ✓

Red probe at GPIO9 (SCL), Black probe at GND:
✓ Reading: ~3.3V (floating) or 0V ✓
```

### Test 3: Serial Monitor Output
```
Expected output:
[DISPLAY] Initializing SSD1306 OLED...
[DISPLAY] OLED initialized successfully
```

---

## Common Wiring Mistakes & Fixes

| ❌ MISTAKE | ✓ CORRECT | RESULT |
|-----------|-----------|--------|
| SDA & SCL swapped | SCL→GPIO9, SDA→GPIO8 | Display works |
| No pull-up resistors | Add 4.7kΩ from SDA/SCL to 3.3V | I2C communication works |
| VCC connected to 5V | Connect VCC to 3.3V only | Display doesn't burn |
| Wrong I2C address | Use 0x3C (or try 0x3D) | Display initializes |
| Loose connections | Push wires fully into breadboard | No intermittent failures |
| GND not connected | Connect GND from ESP32 to OLED | Communication fails |

---

## Final Verification Checklist

- [ ] ESP32-S3 board has USB power indicator LED on
- [ ] OLED display has small indicator light (red/blue)
- [ ] All 4 wires connected (VCC, GND, SDA, SCL)
- [ ] Pull-up resistors (2x 4.7kΩ) installed on SDA & SCL
- [ ] All connections firmly in breadboard
- [ ] No loose wires or shorts
- [ ] Serial monitor shows "OLED initialized successfully"
- [ ] Display shows text on screen

---

## If Nothing Works - Troubleshooting Tree

```
Does OLED have power?
├─ YES → Proceed
└─ NO → Check:
        ├─ VCC connected to 3.3V?
        └─ GND connected to GND?

Is I2C communication working?
├─ YES → Proceed
└─ NO → Check:
        ├─ GPIO8 (SDA) connected correctly?
        ├─ GPIO9 (SCL) connected correctly?
        ├─ Pull-up resistors installed?
        └─ Wrong I2C address (try 0x3D)?

Does display show text?
├─ YES → WORKING! 🎉
└─ NO → Check:
        ├─ Contrast setting
        ├─ Brightness setting
        └─ Try different I2C address
```

---

**Remember**: The most common issues are:
1. Missing pull-up resistors
2. Wrong I2C address (0x3C vs 0x3D)
3. Loose connections in breadboard
4. SDA/SCL pins swapped

---

**Document Version**: 1.0  
**Last Updated**: 2026-05-20  
**For**: ESP32-S3 Boiler Automation System with SSD1306 OLED Display
