/*
  HUMANIX TECH LAB - Filament Humidity Guard  (firmware v1.4)
  ESP32-C3 SuperMini + DHT22 + 0.91" OLED + button + 14500 Li-ion

  What it does
  - Wakes every 5 minutes, reads the DHT22, stores the reading in RTC memory, sleeps again.
  - Every 30 minutes (6 readings) it connects to Wi-Fi and uploads all stored readings to your
    Google Sheet (Apps Script Web App). If Wi-Fi fails, readings are kept and sent next time.
  - Press the button: the OLED wakes for 12 s and shows humidity, temperature, dew point,
    filament status, battery and Wi-Fi status.
  - Hold the button 5 s (from sleep, no RESET needed): opens the phone setup page.
    Keep holding 15 s: FULL RESET (erases Wi-Fi + settings), then opens setup.
    Setup page also opens by itself after EVERY new code upload (old settings erased),
    and whenever no Web App URL is saved.
    (Wi-Fi network "FHG-Setup"), where you enter Wi-Fi, the Web App URL, secret key and device name.

  Arduino IDE settings: Board "ESP32C3 Dev Module", USB CDC On Boot "Enabled", Flash Mode "DIO"
  Libraries: "DHT sensor library" (Adafruit) + "Adafruit Unified Sensor", "Adafruit SSD1306",
             "Adafruit GFX Library", "WiFiManager" (by tzapu)

  Wiring
    OLED   VCC->3V3  GND->GND  SDA->GPIO6  SCL->GPIO7
    DHT22  VCC->3V3  GND->GND  DATA->GPIO10
    Button GPIO3 -> button -> GND   (internal pull-up used)
    Battery  TP4056 OUT+ -> 1M -> GPIO1 -> 1M -> GND, 100nF GPIO1->GND
    Power  TP4056 OUT+ -> 1N5819 (stripe to ESP32) -> 5V pin, OUT- -> GND

  NOTE: while the board sleeps, USB disappears. To upload new code: hold BOOT, tap RESET,
  release BOOT, then upload. After any RESET the board stays awake 30 s.
*/
#include <Wire.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include <WiFiManager.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>
#include "driver/gpio.h"
#include "esp_sleep.h"

// ---------------- pins & timing ----------------
#define SDA_PIN      6
#define SCL_PIN      7
#define DHT_PIN      10
#define BTN_PIN      3
#define BAT_PIN      1
#define LED_PIN      8              // onboard blue LED (on when LOW)
#define READ_EVERY_S 300            // one reading every 5 minutes
#define UPLOAD_EVERY 6              // upload every 6 readings = 30 minutes
#define MAX_BUF      96             // up to 8 hours of readings kept if Wi-Fi is down
#define SHOW_MS      12000          // OLED on-time after button press
#define X_OFF        14             // left margin: 14 px = about 11% of the 128 px width
#define FW_VERSION   "1.4"

// ---------------- data kept during deep sleep ----------------
struct Reading { int16_t t10; uint16_t rh10; uint16_t bat_mv; };
RTC_DATA_ATTR Reading buf[MAX_BUF];
RTC_DATA_ATTR int bufCount = 0;
RTC_DATA_ATTR int sinceUpload = 0;
RTC_DATA_ATTR uint32_t bootCount = 0;
RTC_DATA_ATTR int lastUploadOk = -1;          // -1 never, 0 failed, 1 ok
RTC_DATA_ATTR uint8_t lastFil = 1;             // filament shown on OLED (0 PLA,1 PETG,2 TPU,3 Nylon)

Adafruit_SSD1306 oled(128, 32, &Wire, -1);
DHT dht(DHT_PIN, DHT22);
Preferences prefs;
String cfgUrl, cfgKey, cfgDev;
bool oledOk = false;

const char *FIL[] = {"PLA", "PETG", "TPU", "Nylon"};
const float LIM[] = {50, 40, 35, 25};          // humidity limits (guidelines)

// ---------------- helpers ----------------
float dewPoint(float t, float rh) {
  const float a = 17.62, b = 243.12;
  float g = log(rh / 100.0) + a * t / (b + t);
  return b * g / (a - g);
}

int batteryMv() {                               // 0 if no divider connected
  uint32_t s = 0;
  for (int i = 0; i < 16; i++) s += analogReadMilliVolts(BAT_PIN);
  int mv = (s / 16) * 2;                        // two equal resistors -> x2
  return mv < 2500 ? 0 : mv;
}

int batteryPct(int mv) {                        // simple Li-ion curve
  if (mv <= 0) return -1;
  const int V[] = {3300, 3500, 3600, 3700, 3750, 3800, 3900, 4000, 4100, 4200};
  const int P[] = {0, 5, 10, 25, 40, 50, 65, 80, 92, 100};
  if (mv <= V[0]) return 0;
  for (int i = 1; i < 10; i++) if (mv <= V[i]) return P[i-1] + (P[i] - P[i-1]) * (mv - V[i-1]) / (V[i] - V[i-1]);
  return 100;
}

void loadConfig() {
  prefs.begin("fhg", true);
  cfgUrl = prefs.getString("url", "");
  cfgKey = prefs.getString("key", "change-this-secret");
  cfgDev = prefs.getString("dev", "Room");
  prefs.end();
}

void oledBegin() {
  if (oledOk) return;
  oledOk = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (oledOk) { oled.ssd1306_command(SSD1306_DISPLAYON); oled.setTextColor(SSD1306_WHITE); }
}

// First line: bolder (2 px strokes) and 1 px taller (9 px instead of 8, about +12%)
void drawTitle(const String &t) {
  GFXcanvas1 c(128, 8);
  c.setTextSize(1); c.setTextColor(1); c.setCursor(0, 0); c.print(t);
  for (int r = 0; r < 8; r++) for (int x = 0; x < 127; x++) if (c.getPixel(x, r)) {
    int xx = x + X_OFF; if (xx + 1 >= 128) continue;
    int y = r <= 3 ? r : r + 1;                 // row 3 is drawn twice -> taller letters
    oled.drawPixel(xx, y, SSD1306_WHITE); oled.drawPixel(xx + 1, y, SSD1306_WHITE);
    if (r == 3) { oled.drawPixel(xx, 4, SSD1306_WHITE); oled.drawPixel(xx + 1, 4, SSD1306_WHITE); }
  }
}

void show(const String &small, const String &big, int size = 2) {
  oledBegin();
  if (!oledOk) return;
  oled.clearDisplay();
  drawTitle(small);
  oled.setTextSize(size); oled.setCursor(X_OFF, size == 2 ? 14 : 12); oled.print(big);
  oled.display();
}

void oledOff() {
  if (!oledOk) oledOk = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (oledOk) { oled.clearDisplay(); oled.display(); oled.ssd1306_command(SSD1306_DISPLAYOFF); }
}

bool readSensor(float &t, float &h) {
  dht.begin();
  delay(2100);                                  // DHT22 needs ~2 s
  for (int i = 0; i < 3; i++) {
    h = dht.readHumidity(); t = dht.readTemperature();
    if (!isnan(h) && !isnan(t) && h >= 0 && h <= 100) return true;
    delay(2100);
  }
  return false;
}

void storeReading(float t, float h, int mv) {
  if (bufCount >= MAX_BUF) {                    // full: drop the oldest
    memmove(&buf[0], &buf[1], sizeof(Reading) * (MAX_BUF - 1));
    bufCount = MAX_BUF - 1;
  }
  buf[bufCount++] = { (int16_t)lroundf(t * 10), (uint16_t)lroundf(h * 10), (uint16_t)mv };
  sinceUpload++;
}

// ---------------- Wi-Fi upload ----------------
bool uploadAll() {
  if (cfgUrl.length() < 20 || bufCount == 0) return false;
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);           // ESP32-C3 SuperMini Wi-Fi fix
  WiFi.begin();                                 // uses credentials saved by WiFiManager
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) delay(100);
  if (WiFi.status() != WL_CONNECTED) { WiFi.mode(WIFI_OFF); return false; }

  String body = "{\"key\":\"" + cfgKey + "\",\"device\":\"" + cfgDev + "\",\"fw\":\"" FW_VERSION "\",\"readings\":[";
  for (int i = 0; i < bufCount; i++) {
    int age = (bufCount - 1 - i) * READ_EVERY_S;
    int mv = buf[i].bat_mv;
    body += "{\"temp\":" + String(buf[i].t10 / 10.0, 1) + ",\"rh\":" + String(buf[i].rh10 / 10.0, 1) +
            ",\"bat\":" + (mv ? String(batteryPct(mv)) : String("\"\"")) +
            ",\"batv\":" + (mv ? String(mv / 1000.0, 2) : String("\"\"")) +
            ",\"age_s\":" + String(age) + "}";
    if (i < bufCount - 1) body += ",";
  }
  body += "]}";

  WiFiClientSecure client; client.setInsecure();
  HTTPClient http;
  http.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS);
  http.setTimeout(15000);
  bool ok = false;
  if (http.begin(client, cfgUrl)) {
    http.addHeader("Content-Type", "application/json");
    int code = http.POST(body);
    String resp = http.getString();
    Serial.printf("Upload HTTP %d: %s\n", code, resp.c_str());
    ok = (code == 200 && resp.indexOf("\"ok\":true") >= 0);
    http.end();
  }
  WiFi.disconnect(true); WiFi.mode(WIFI_OFF);
  if (ok) { bufCount = 0; sinceUpload = 0; }
  return ok;
}

// ---------------- setup portal (phone) ----------------
void runPortal() {
  show("Setup: join Wi-Fi", "FHG-Setup", 2);
  WiFiManager wm;
  WiFiManagerParameter pUrl("url", "Google Web App URL", cfgUrl.c_str(), 200);
  WiFiManagerParameter pKey("key", "Secret key", cfgKey.c_str(), 40);
  WiFiManagerParameter pDev("dev", "Device name (Room / Dry box / Dryer)", cfgDev.c_str(), 30);
  wm.addParameter(&pUrl); wm.addParameter(&pKey); wm.addParameter(&pDev);
  wm.setConfigPortalTimeout(300);
  wm.setWiFiAPChannel(1);                                   // fixed channel 1: easier for phones to find
  wm.setAPCallback([](WiFiManager *w) { WiFi.setTxPower(WIFI_POWER_8_5dBm); });  // ESP32-C3 SuperMini Wi-Fi fix
  wm.setTitle("Humanix Filament Humidity Guard");
  bool ok = wm.startConfigPortal("FHG-Setup");
  prefs.begin("fhg", false);
  prefs.putString("url", pUrl.getValue()); prefs.putString("key", pKey.getValue()); prefs.putString("dev", pDev.getValue());
  prefs.end();
  loadConfig();
  show(ok ? "Wi-Fi saved" : "Setup timeout", ok ? "OK" : "Retry", 2);
  delay(2000);
  WiFi.mode(WIFI_OFF);
}

// ---------------- new upload -> fresh setup ----------------
const char BUILD_ID[] = __DATE__ " " __TIME__;   // changes on every compile/upload
bool isNewUpload() {
  prefs.begin("fhgbuild", false);
  String old = prefs.getString("id", "");
  bool isNew = (old != BUILD_ID);
  if (isNew) prefs.putString("id", BUILD_ID);
  prefs.end();
  return isNew;
}

void eraseSettings() {
  prefs.begin("fhg", false); prefs.clear(); prefs.end();
  WiFiManager wm; wm.resetSettings();             // forget saved Wi-Fi
  bufCount = 0; sinceUpload = 0; lastUploadOk = -1; lastFil = 1;
  loadConfig();
}

// ---------------- long press: setup / full reset ----------------
bool handleLongPress() {                        // true if setup was opened
  uint32_t p0 = millis(); bool told = false;
  while (digitalRead(BTN_PIN) == LOW && millis() - p0 < 15000) {
    if (!told && millis() - p0 >= 5000) { show("Release = Setup", "15s=RESET", 2); told = true; }
    delay(20);
  }
  uint32_t held = millis() - p0;
  if (held < 5000) return false;
  if (held >= 15000) {                          // full reset
    show("Full reset", "ERASING", 2);
    eraseSettings();
    delay(1500);
    while (digitalRead(BTN_PIN) == LOW) delay(20);
  }
  runPortal();
  return true;
}

// ---------------- button screen ----------------
void showPages(float t, float h, bool ok, int mv) {
  uint32_t t0 = millis(); int page = 0; uint32_t last = 0; bool prev = HIGH;
  while (millis() - t0 < SHOW_MS) {
    bool b = digitalRead(BTN_PIN);
    if (prev == HIGH && b == LOW) {             // short press inside screen: next filament
      lastFil = (lastFil + 1) % 4; page = 3; last = 0; t0 = millis();
    }
    prev = b;
    if (millis() - last > 2200 || last == 0) {
      last = millis();
      if (!ok) { show("Sensor", "DHT ERR"); }
      else switch (page) {
        case 0: show("Humidity", String(h, 1) + "% RH"); break;
        case 1: show("Temperature", String(t, 1) + " C"); break;
        case 2: show("Dew point", String(dewPoint(t, h), 1) + " C"); break;
        case 3: show(String(FIL[lastFil]) + " (press=next)", h > LIM[lastFil] ? "DRY IT" : "OK"); break;
        case 4: {
          int p = batteryPct(mv);
          show("Battery / Wi-Fi", (p >= 0 ? String(p) + "% " : String("USB ")) +
               (lastUploadOk == 1 ? "WiFi" : lastUploadOk == 0 ? "Fail" : "--"), 2);
          break;
        }
      }
      page = (page + 1) % 5;
    }
    delay(20);
  }
}

// ---------------- sleep ----------------
void goToSleep(uint32_t seconds) {
  oledOff();
  digitalWrite(LED_PIN, HIGH);                  // blue LED off
  gpio_hold_en((gpio_num_t)LED_PIN);
  gpio_deep_sleep_hold_en();
  gpio_pullup_en((gpio_num_t)BTN_PIN);         // keep button pin high while sleeping
  gpio_hold_en((gpio_num_t)BTN_PIN);
  esp_sleep_enable_timer_wakeup((uint64_t)seconds * 1000000ULL);
  esp_deep_sleep_enable_gpio_wakeup(1ULL << BTN_PIN, ESP_GPIO_WAKEUP_GPIO_LOW);
  Serial.flush();
  esp_deep_sleep_start();
}

void setup() {
  gpio_hold_dis((gpio_num_t)LED_PIN);
  gpio_hold_dis((gpio_num_t)BTN_PIN);
  pinMode(LED_PIN, OUTPUT); digitalWrite(LED_PIN, HIGH);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  analogReadResolution(12);
  analogSetPinAttenuation(BAT_PIN, ADC_11db);
  bootCount++;
  loadConfig();

  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  bool byButton = (cause == ESP_SLEEP_WAKEUP_GPIO);
  bool byTimer  = (cause == ESP_SLEEP_WAKEUP_TIMER);
  bool fresh    = !byButton && !byTimer;        // power-on or RESET

  if (fresh) {
    delay(1500);                                // time for USB serial
    Serial.println("\nHumanix Filament Humidity Guard v" FW_VERSION);
    show("Humanix Tech Lab", "Humidity", 2);
    delay(1500);
    // new code uploaded -> erase old settings and ask everything again
    if (isNewUpload()) {
      Serial.println("New firmware upload: erasing settings, opening setup");
      show("New firmware", "SETUP", 2);
      delay(1500);
      eraseSettings();
      runPortal();
    }
    // no Web App URL saved -> setup portal
    if (digitalRead(BTN_PIN) != LOW && cfgUrl.length() < 20) runPortal();
  }

  // button held at wake-up or startup -> setup / full reset
  if ((byButton || fresh) && digitalRead(BTN_PIN) == LOW) {
    if (handleLongPress()) fresh = true;
    else if (fresh && cfgUrl.length() < 20) runPortal();
  }

  int mv = batteryMv();
  float t = NAN, h = NAN;
  bool ok = readSensor(t, h);
  if (ok) Serial.printf("T=%.1f C  RH=%.1f %%  dew=%.1f C  bat=%d mV\n", t, h, dewPoint(t, h), mv);
  else Serial.println("DHT22 read failed");

  if (byTimer || fresh) { if (ok) storeReading(t, h, mv); }

  bool lowBat = mv > 0 && mv < 3350;
  if (!lowBat && (sinceUpload >= UPLOAD_EVERY || fresh || bufCount >= MAX_BUF - 2)) {
    if (fresh) show("Uploading...", cfgDev, 2);
    int r = uploadAll() ? 1 : 0;
    if (cfgUrl.length() >= 20) lastUploadOk = r;
  }

  if (byButton || fresh) {
    if (lowBat) { show("Battery low", "CHARGE", 2); delay(3000); }
    showPages(t, h, ok, mv);
    if (fresh) {                                // stay awake 30 s after RESET (for uploading code)
      show("Sleeping in 30s", "BOOT=upload", 1);
      delay(30000);
    }
  }

  // very low battery: sleep longer, no Wi-Fi
  goToSleep(mv > 0 && mv < 3250 ? 3600 : READ_EVERY_S);
}

void loop() {}
