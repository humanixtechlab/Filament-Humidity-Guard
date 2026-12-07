# Setup guide

This guide takes you from a soldered device to readings on your own live dashboard. It takes about 15 minutes and costs nothing: the dashboard runs on your free Google account.

## 1. Google Sheet + Apps Script

1. Go to Google Drive → **New → Google Sheets**. Name it `Filament Humidity Guard`.
2. In the Sheet: **Extensions → Apps Script**. Rename the project `FHG Backend`.
3. Delete the sample code in `Code.gs` and paste [`web/Code.gs`](../web/Code.gs).
4. Change the `SECRET` line to **your own key**:
   - 12 to 40 characters
   - letters, numbers and hyphens only (no spaces, quotes or symbols); capitals matter
   - example format (make your own): `tiger-lamp-4827-fhg`
5. Optional: set `TZ` to your time zone (for example `America/New_York`, `Europe/London`, `Asia/Kolkata`).
6. Click **+ → HTML**, name the file exactly `Index`, and paste [`web/Index.html`](../web/Index.html). Save (Ctrl + S).

No Sheet ID is needed: the script uses the Sheet it belongs to.

## 2. Deploy as a Web App

1. **Deploy → New deployment →** gear icon **→ Web app**.
2. Execute as: **Me**. Who has access: **Anyone**. Click **Deploy**.
3. Authorise: choose your account → **Advanced → Go to FHG Backend (unsafe) → Allow**.
   (Google shows this warning for every personal script that has not been through Google's review.)
4. Copy the **Web App URL** (it ends in `/exec`). Open it in a browser: this is your dashboard.

> After any code change: **Deploy → Manage deployments → pencil → Version: New version → Deploy**. The URL stays the same.

## 3. Connect the device

1. Upload the firmware (see the main README). After every new upload the device opens its setup page by itself.
   Later, hold the button **5 s** to open it again.
2. On your phone, join the Wi-Fi network **`FHG-Setup`**.
   - Turn mobile data off and choose **Stay connected** if the phone says there is no internet.
3. Open **http://192.168.4.1** → **Configure WiFi**.
4. Enter your Wi-Fi name and password, the **Web App URL**, your **secret key** and a **device name** (for example `Room`, `Dry box`, `Dryer`). Tap **Save**.

The setup page stays open for 5 minutes. The device then reads every 5 minutes and uploads every 30 minutes.

## 4. Personalise the dashboard

In `Index.html`, edit the `SPOOLS` list with your opened spools:

```js
const SPOOLS = [
  ['My PLA white', 'PLA', 'Room', '2026-12-01'],   // name, type, device, date opened
];
```

## Sheet columns

`Timestamp, Device, Temp_C, Humidity_pct, Battery_pct, Battery_V, Epoch_ms`

## Troubleshooting

| Problem | Fix |
|---|---|
| Phone will not stay on `FHG-Setup` | Mobile data off, choose *Stay connected*, open `192.168.4.1` by hand |
| Dashboard empty | Wait 30 minutes for the first upload; check that the key on the device matches `SECRET` |
| OLED shows `Fail` on the Wi-Fi page | Wrong Wi-Fi password or URL: hold 5 s and enter them again |
| Can't upload new code | Hold **BOOT**, tap **RESET**, release **BOOT**, then upload |
| `DHT ERR` on screen | Check the DHT22 DATA wire on GPIO10 and its 3V3 / GND |
