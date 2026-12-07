# Hardware — Filament Humidity Guard

Battery-powered room humidity monitor for 3D-printer filament storage.
ESP32-C3 SuperMini + DHT22 + 0.96" OLED, charged by USB-C, wakes on a button and uploads readings to a Google Sheet dashboard.

| Schematic | Wiring diagram |
|---|---|
| ![Schematic](FHG_Schematic.png) | ![Wiring](FHG_Wiring_Diagram.png) |

Vector versions: [`FHG_Schematic.svg`](FHG_Schematic.svg), [`FHG_Wiring_Diagram.svg`](FHG_Wiring_Diagram.svg)

## Bill of materials

| Ref | Part | Qty | Notes |
|---|---|---|---|
| U2 | ESP32-C3 SuperMini | 1 | Remove the red power LED to save battery |
| U3 | DHT22 (AM2302) module, 3-pin | 1 | Module version has the data pull-up built in |
| U4 | 0.96" OLED 128×64, SSD1306, I²C (square board ~25×25 mm) | 1 | Address 0x3C |
| U1 | TP4056 USB-C charger module with protection (DW01) | 1 | The only USB-C port on the case |
| BT1 | 14500 Li-ion cell, 3.7 V 500 mAh | 1 | |
| D1 | 1N5819 Schottky diode | 1 | Stripe (cathode) toward ESP32 5V |
| R1, R2 | 1 MΩ resistor | 2 | Battery voltage divider |
| C1 | 100 nF ceramic capacitor (104) | 1 | Steadies the ADC reading |
| SW1 | 6×6 mm tactile push button | 1 | Wake display / setup / reset |
| — | 28 AWG silicone wire, heat-shrink | — | |

## Pin connections

| From | To | Net |
|---|---|---|
| Battery + | TP4056 B+ | Cell + |
| Battery − | TP4056 B− | Cell − |
| TP4056 OUT+ | D1 anode, and R1 top | VBAT |
| D1 cathode (stripe) | ESP32 5V | +5V_IN |
| TP4056 OUT− | ESP32 GND | GND |
| R1 / R2 middle | ESP32 GPIO1, and C1 | BAT_SENSE |
| R2 bottom, C1 other leg | GND | GND |
| ESP32 3V3 | DHT22 VCC, OLED VCC | +3V3 |
| ESP32 GPIO10 | DHT22 DATA | DHT_DATA |
| ESP32 GPIO6 | OLED SDA | SDA |
| ESP32 GPIO7 | OLED SCL | SCL |
| ESP32 GPIO3 | Button pin 1 | BTN |
| Button pin 2 | GND | GND |
| DHT22 GND, OLED GND | GND | GND |

GPIO8 is the ESP32 SuperMini's on-board LED (no wiring).

## Design notes

1. **Why the diode (D1):** when the ESP32's own USB-C is plugged in for programming, its 5 V would push back into the TP4056 output and the battery. The 1N5819 blocks that. Its low drop (~0.2–0.3 V) still leaves enough for the ESP32's 3.3 V regulator.
2. **Battery sense:** R1/R2 halve the battery voltage (4.2 V → 2.1 V) so GPIO1's ADC can read it. The divider is taken *before* the diode so it measures the true cell voltage. 1 MΩ + 1 MΩ wastes only about 2 µA.
3. **No power switch:** the device stays in deep sleep between readings. The button uses the ESP32's internal pull-up (`INPUT_PULLUP`), so no external resistor is needed.
4. **Button actions (firmware v1.4):** short press = show reading, hold 5 s = Wi-Fi setup portal, hold 15 s = full reset.
5. Same net name in the schematic = same wire.

## Rebuilding the diagrams

The diagrams are generated from code, so they are easy to edit:

```bash
pip install schemdraw matplotlib
python schematic.py   # -> FHG_Schematic.svg
python wiring.py      # -> FHG_Wiring_Diagram.png / .svg
```

## Fritzing

To draw the same wiring in Fritzing's breadboard view, import these community parts (search the Fritzing forum or GitHub for the `.fzpz` files): ESP32-C3 SuperMini, TP4056 Type-C module, 0.96" OLED 128×64 I²C. The DHT22, 1N5819 (Schottky diode), resistors, ceramic capacitor, push button and battery are in the Fritzing core library. Then follow the pin table above.
