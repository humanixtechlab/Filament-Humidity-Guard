<p align="center">
  <img src="assets/banner.png" alt="Filament Humidity Guard by Humanix Tech Lab" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/MCU-ESP32--C3%20SuperMini-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32-C3">
  <img src="https://img.shields.io/badge/Sensor-DHT22-0F9F84?style=for-the-badge" alt="DHT22">
  <img src="https://img.shields.io/badge/Arduino-IDE-00878F?style=for-the-badge&logo=arduino&logoColor=white" alt="Arduino">
  <img src="https://img.shields.io/badge/Dashboard-Google%20Apps%20Script-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Google Apps Script">
  <img src="https://img.shields.io/badge/Firmware-v1.4-F97316?style=for-the-badge" alt="Firmware v1.4">
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge" alt="MIT License">
</p>

<p align="center">
  <b>A pocket-sized, battery-powered humidity monitor for 3D-printer filament.</b><br>
  It sits in your room or dry box, logs the air every 5 minutes, and tells you, on its screen and on a live web dashboard,<br>
  whether your PLA, PETG, TPU or Nylon needs drying <i>before</i> you start a print.
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-gallery">Gallery</a> •
  <a href="#-how-it-works">How it works</a> •
  <a href="#-hardware">Hardware</a> •
  <a href="#-3d-printable-case-final-cad-files">3D files</a> •
  <a href="#-build-it">Build it</a> •
  <a href="#-live-dashboard">Dashboard</a> •
  <a href="#-repository-layout">Files</a>
</p>

---

## 💧 Why

Filament is **hygroscopic**: it pulls water out of the air. Wet filament pops, strings, gets weak layers and rough surfaces, and you usually only find out halfway through a print.
Most people guess. This device **measures** the air your spools live in and gives a clear answer: **`OK`** or **`DRY IT`**.

<p align="center">
  <img src="assets/product_hero_dark.jpg" width="80%" alt="Filament Humidity Guard showing 75.4% RH">
</p>

## ✨ Features

| | |
|---|---|
| 🌡️ **Accurate readings** | DHT22 sensor: temperature + relative humidity, read every 5 minutes |
| 🧮 **Physics built in** | Dew point, absolute humidity (g/m³) and condensation margin are calculated from each reading |
| 🧵 **Filament verdicts** | Per-filament limits (PLA 50 %, PETG 40 %, TPU 35 %, Nylon 25 % RH) → `OK` / `DRY IT` |
| 📟 **On-device screen** | Press the button: humidity → temperature → dew point → filament verdict → battery / Wi-Fi |
| 🌐 **Live web dashboard** | Free Google Sheet + Apps Script: history graphs, KPIs, filament tabs, alerts, works on any phone or PC |
| 🔋 **Deep-sleep battery life** | Sleeps between readings, uploads in batches every 30 min, keeps up to 8 h of data if Wi-Fi drops |
| 📱 **Phone setup** | No code edits: hold the button 5 s → join `FHG-Setup` Wi-Fi → enter Wi-Fi, Web App URL, key, device name |
| 🔌 **One USB-C port** | Charges the 14500 Li-ion cell; a Schottky diode keeps USB programming safe |
| 🖨️ **3D-printed case** | Compact two-colour PLA case with raised logo, modelled in Fusion 360 |

## 📸 Gallery

One photo for each stage of the project.

<table>
  <tr>
    <td width="50%"><img src="assets/product_front_dry_it.jpg" alt="Finished device with DRY IT verdict"></td>
    <td width="50%"><img src="assets/product_usb_c.jpg" alt="USB-C charging port"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Finished product:</b> PETG at this humidity → <code>DRY IT</code></sub></td>
    <td align="center"><sub><b>USB-C</b> charging on the side</sub></td>
  </tr>
  <tr>
    <td><img src="assets/product_setup.jpg" alt="Wi-Fi setup mode"></td>
    <td><img src="assets/assembly_2_modules_into_case.jpg" alt="Inside the case"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Setup mode:</b> join <code>FHG-Setup</code> from your phone</sub></td>
    <td align="center"><sub><b>Inside the case:</b> ESP32-C3, TP4056, 14500 cell and OLED</sub></td>
  </tr>
  <tr>
    <td><img src="assets/build_3_soldering.jpg" alt="Soldering the electronics"></td>
    <td><img src="assets/assembly_4_front_panel_fit.jpg" alt="Fitting the front panel"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Making:</b> soldering the modules</sub></td>
    <td align="center"><sub><b>Assembly:</b> the black front panel fits on last</sub></td>
  </tr>
  <tr>
    <td><img src="assets/coding_arduino_upload.jpg" alt="Arduino IDE upload"></td>
    <td><img src="assets/dashboard.jpg" alt="Live web dashboard"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Code:</b> firmware uploaded from Arduino IDE</sub></td>
    <td align="center"><sub><b>Web UI:</b> KPIs, history graph and filament gauge</sub></td>
  </tr>
  <tr>
    <td><img src="hardware/FHG_Wiring_Diagram.png" alt="Wiring diagram"></td>
    <td align="center"><img src="assets/mobile_setup_portal.jpg" width="38%" alt="Phone setup page"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Circuit:</b> wiring diagram (5V and 3.3V kept separate)</sub></td>
    <td align="center"><sub><b>Mobile:</b> Wi-Fi setup page on your phone (secrets blurred)</sub></td>
  </tr>
</table>

Circuit diagrams are in [Hardware](#-hardware).

## 🔬 How it works

```mermaid
flowchart LR
    A[⏰ Wake every 5 min] --> B[🌡️ Read DHT22]
    B --> C[💾 Store in RTC memory]
    C --> D{6 readings?}
    D -- no --> S[😴 Deep sleep]
    D -- yes --> E[📶 Wi-Fi on]
    E --> F[📤 POST batch to Apps Script]
    F --> G[(📊 Google Sheet)]
    G --> H[🌐 Live dashboard]
    F --> S
    BTN[🔘 Button press] --> O[📟 OLED pages] --> S
```

**The physics.** Relative humidity alone does not tell the full story, so the device and dashboard also work out:

- **Dew point** (Magnus formula, a = 17.62, b = 243.12 °C): the temperature at which the air's water vapour starts to condense.
  `γ = ln(RH/100) + a·T/(b+T)`, `Td = b·γ / (a − γ)`
- **Condensation margin** = `T − Td`. Under 3 °C, water can condense on a cold spool, so the dashboard raises an alert.
- **Absolute humidity** (g/m³): the actual mass of water in each cubic metre of air. Unlike RH, it stays the same when the room warms up or cools down.

## 🛠️ Hardware

<p align="center">
  <img src="hardware/FHG_Wiring_Diagram.png" alt="Wiring diagram" width="100%">
</p>

<details>
<summary><b>📐 Show the schematic</b></summary>
<br>
<p align="center"><img src="hardware/FHG_Schematic.png" alt="Schematic" width="100%"></p>
</details>

### Bill of materials

| Ref | Part | Qty | Notes |
|---|---|:-:|---|
| U2 | ESP32-C3 SuperMini | 1 | Remove the red power LED for longer battery life |
| U3 | DHT22 (AM2302) module, 3-pin | 1 | Module version has the data pull-up built in |
| U4 | SSD1306 I²C OLED (0x3C) | 1 | See the display note below |
| U1 | TP4056 USB-C charger with protection (DW01) | 1 | The only USB-C port on the case |
| BT1 | 14500 Li-ion cell, 3.7 V 500 mAh | 1 | |
| D1 | 1N5819 Schottky diode | 1 | Stripe (cathode) toward the ESP32 5V pin |
| R1, R2 | 1 MΩ resistor | 2 | Battery voltage divider |
| C1 | 100 nF ceramic capacitor (104) | 1 | Steadies the battery ADC reading |
| SW1 | 6 × 6 mm tactile button | 1 | Wake / setup / reset |

### Pin map

| ESP32-C3 pin | Connects to |
|---|---|
| **5V** | TP4056 OUT+ through 1N5819 (only the ESP32 uses 5V) |
| **3V3** | OLED VCC and DHT22 VCC |
| **GND** | All grounds |
| **GPIO1** (ADC) | Battery divider mid-point (1 MΩ / 1 MΩ + 100 nF) |
| **GPIO3** | Button to GND (internal pull-up) |
| **GPIO6** | OLED SDA |
| **GPIO7** | OLED SCL |
| **GPIO10** | DHT22 DATA |
| GPIO8 | On-board LED |

> **Display note:** the firmware drives the OLED as **128 × 32** (`Adafruit_SSD1306 oled(128, 32, …)`, line 65).
> If you use a 128 × 64 panel and the text looks stretched, change that line to `oled(128, 64, …)`.

More detail, design notes and the code that draws these diagrams are in [`hardware/`](hardware/).

## 🧊 3D-printable case: final CAD files

<p align="center">
  <img src="assets/cad_v4_render.jpg" width="60%" alt="Final v4 case CAD model">
</p>

Everything you need to print the exact case in the photos, **free to download and use**. Click any `.stl` to spin it in 3D right here on GitHub.

| Part | Colour | File |
|---|---|---|
| Shell | White | [`Shell_White_v4.stl`](case/v4/Shell_White_v4.stl) |
| Front panel (raised text and logo) | Black, white text | [`FrontPlate_FINAL_Text1mm_Posts48.stl`](case/v4/FrontPlate_FINAL_Text1mm_Posts48.stl) |
| Button cap | White | [`ButtonCap_FaceDown_HQ.stl`](case/v4/ButtonCap_FaceDown_HQ.stl) |
| Button retainer | White | [`ButtonRetainer_White.stl`](case/v4/ButtonRetainer_White.stl) |
| Side strips | Black | [`TopStrip_Black.stl`](case/v4/TopStrip_Black.stl), [`BottomStrip_Black.stl`](case/v4/BottomStrip_Black.stl) |
| Logo and code inlays | Black | [`BoltInlay_Black.stl`](case/v4/BoltInlay_Black.stl), [`ProgInlay_Slash_Black.stl`](case/v4/ProgInlay_Slash_Black.stl), [`ProgInlay_ChevronLeft_v2.stl`](case/v4/ProgInlay_ChevronLeft_v2.stl), [`ProgInlay_ChevronRight_v2.stl`](case/v4/ProgInlay_ChevronRight_v2.stl) |
| **Editable CAD (STEP)** | | [`FilamentHumidityGuard_Case_v4.step`](case/v4/FilamentHumidityGuard_Case_v4.step) |
| **Fusion 360 file (F3D)** | | [`FilamentHumidityGuard_Case_v4_Fusion.f3d`](case/v4/FilamentHumidityGuard_Case_v4_Fusion.f3d) |
| Bambu Studio project | | [`Shell_White.3mf`](case/v4/Shell_White.3mf) |

Print settings: 0.08 mm layers, 3 walls, PLA+. Full print notes are in [`case/README.md`](case/README.md).

## 🔧 Build it

### 1 · Solder the electronics
Follow the wiring diagram and pin map above. Keep wires short so everything fits the case.

### 2 · Flash the firmware
1. Install the **ESP32** board package in the Arduino IDE.
2. Install the libraries: **DHT sensor library** (Adafruit), **Adafruit Unified Sensor**, **Adafruit SSD1306**, **Adafruit GFX Library**, **WiFiManager** (tzapu).
3. Open [`firmware/FilamentHumidityGuard/FilamentHumidityGuard.ino`](firmware/FilamentHumidityGuard/FilamentHumidityGuard.ino).
4. Board **ESP32C3 Dev Module** · USB CDC On Boot **Enabled** · Flash Mode **DIO** → Upload.

> The board sleeps most of the time, so its USB port disappears. To upload again: hold **BOOT**, tap **RESET**, release **BOOT**, then upload.

### 3 · Create your free dashboard
Full step-by-step guide: [`docs/SETUP.md`](docs/SETUP.md). The short version:

1. Make a new **Google Sheet** → *Extensions → Apps Script*.
2. Paste [`web/Code.gs`](web/Code.gs) and set **your own** `SECRET` key.
3. Add an HTML file named `Index` and paste [`web/Index.html`](web/Index.html).
4. *Deploy → New deployment → Web app* (Execute as **Me**, access **Anyone**). Copy the `/exec` URL.

### 4 · Connect the device
Hold the button **5 s** → on your phone join **`FHG-Setup`** → open `192.168.4.1` → enter Wi-Fi, the Web App URL, your key and a device name → **Save**.
The first readings appear on the dashboard within 30 minutes.

### 5 · Print the case
STL files are in [`case/v4/`](case/v4/) (final), plus the earlier v3 STL and STEP in [`case/v3/`](case/v3/). Free to download, print and remix.

## 📊 Live dashboard

<p align="center">
  <img src="assets/dashboard.jpg" alt="Live dashboard" width="100%">
</p>

One link does two jobs: the device **posts** readings to it, and anyone who **opens** it in a browser sees the dashboard.
You get a plain-English verdict, six KPI cards with sparklines, a humidity / temperature / dew-point graph (6 h · 24 h · 7 d), a gauge against your filament's limit, condensation alerts, and support for several devices (Room, Dry box, Dryer…).

## 🎛️ Using it

| Action | Result |
|---|---|
| Short press | Screen on for 12 s, cycles: Humidity → Temperature → Dew point → Filament → Battery / Wi-Fi |
| Press again on the filament page | Next filament (PLA → PETG → TPU → Nylon) |
| Hold 5 s | Wi-Fi setup portal (`FHG-Setup`) |
| Hold 15 s | Full reset (erases Wi-Fi and settings), then setup |

## 📁 Repository layout

```text
Filament-Humidity-Guard/
├── firmware/FilamentHumidityGuard/   Arduino sketch (ESP32-C3), v1.4
├── web/                              Google Apps Script backend (Code.gs) + dashboard (Index.html)
├── hardware/                         Schematic, wiring diagram, BOM, design notes
├── case/                             3D-printable case (STL + STEP, free to download)
├── SUPPORT.md                        Help, quick fixes, where to ask
├── docs/                             Step-by-step setup guide
└── assets/                           Photos and images used in this README
```

## 🔒 Privacy & security

- The key in this repo is a placeholder: `change-this-secret`. **Set your own** in `Code.gs` and on the device.
- Your Web App URL and key are stored only in your Google account and in the device's flash. Never commit them.
- Humidity limits are guidelines. Always check your filament maker's advice.

## 🗺️ Roadmap

- [ ] Measured battery-life results
- [ ] Filament weight-gain experiment (how much water a spool really absorbs)
- [ ] Support for more sensors (SHT4x)

## 🆘 Help and support

Stuck or found a bug? You are not alone.

- 🐛 [Open an issue](../../issues/new/choose) for bugs, build problems or questions
- 💬 Ask in [Discussions](../../discussions) or on the YouTube video comments
- 📖 Start with [`docs/SETUP.md`](docs/SETUP.md); most problems are covered in [`SUPPORT.md`](SUPPORT.md)
- 📷 Include your photos, a screenshot of the Serial Monitor and your firmware version

## 🤝 Contributing

Issues and pull requests are welcome. If you build one, share a photo!

## 📜 License

Released under the [MIT License](LICENSE). © 2026 Humanix Tech Lab.

<p align="center">
  <br>
  <b>Made with ☕ and solder by Humanix Tech Lab</b><br>
  <sub>If this project helped you, please ⭐ star the repo.</sub>
</p>
