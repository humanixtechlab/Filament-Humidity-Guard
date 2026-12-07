# Help and support

This project is free and open. Anyone can use, print and modify it.

## Where to ask
- **Bug or build problem:** [open an issue](../../issues/new/choose)
- **Question or idea:** use [Discussions](../../discussions)
- **Video comments:** the Humanix Tech Lab YouTube channel

## Before you ask, please include
1. Firmware version (shown at the top of the `.ino`, currently v1.4)
2. Board and Arduino IDE settings: `ESP32C3 Dev Module`, USB CDC On Boot `Enabled`, Flash Mode `DIO`
3. A clear photo of your wiring and a Serial Monitor screenshot (115200 baud)
4. What you expected and what happened

## Quick fixes
| Problem | Try this |
|---|---|
| No `FHG-Setup` Wi-Fi network | Hold the button 5 s from sleep. Hold 15 s for a full reset |
| Upload fails | Hold BOOT, tap RESET, release BOOT, upload again |
| OLED blank | Check SDA = GPIO6, SCL = GPIO7, and the address `0x3C` |
| Humidity reads `nan` | Check DHT22 DATA on GPIO10 and 3V3 power |
| Nothing on dashboard | Wait 30 min for the first upload; check the Web App URL and secret key |
| Display half-height | Square 0.96" screens need `oled(128, 64, ...)` in the sketch |

Never post your Web App URL or secret key in public.
