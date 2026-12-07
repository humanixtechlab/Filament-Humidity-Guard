/**
 * HUMANIX TECH LAB - Filament Humidity Guard (v1.2, DHT22 only)
 * Google Apps Script: stores readings in THIS Google Sheet and serves the dashboard.
 * One link (the Web App URL) is used by the ESP32 (POST) and by people viewing (open in browser).
 *
 * Setup: in your Google Sheet open Extensions -> Apps Script, paste this file,
 * add an HTML file named "Index" with Index.html, change SECRET, then Deploy -> Web app.
 */
// REQUIRED: replace the text below with your own secret key. The same key goes in the device setup page.
//   Length: 12 to 40 characters (the device setup page accepts at most 40).
//   Use only letters, numbers and hyphens. No spaces, quotes or symbols. Capitals matter.
//   Example (make your own, do not copy it): 'tiger-lamp-4827-fhg'
const SECRET = 'change-this-secret';
const SHEET  = 'Readings';
const HEAD   = ['Timestamp', 'Device', 'Temp_C', 'Humidity_pct', 'Battery_pct', 'Battery_V', 'Epoch_ms'];
// Time zone for the Sheet timestamps (optional, the dashboard uses the viewer's own time). Examples:
//   'UTC'               -> zero offset (GMT)
//   'America/New_York'  -> US East (use 'America/Los_Angeles' for US West)
//   'Asia/Kolkata'      -> India (IST)
const TZ     = 'Asia/Kolkata';

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();   // the Sheet this script belongs to
  if (ss.getSpreadsheetTimeZone() !== TZ) ss.setSpreadsheetTimeZone(TZ);
  let s = ss.getSheetByName(SHEET);
  if (!s) {
    s = ss.insertSheet(SHEET);
    s.appendRow(HEAD);
    s.setFrozenRows(1);
    s.getRange(1, 1, 1, HEAD.length).setFontWeight('bold');
  }
  return s;
}

const num_ = v => { if (v === '' || v === null || v === undefined) return ''; const n = Number(v); return isFinite(n) ? n : ''; };
const out_ = o => ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);

/** ESP32 sends: {"key":"...","device":"Room","fw":"1.2","readings":[{"temp":27.1,"rh":64.2,"bat":92,"batv":4.05,"age_s":0}, ...]}
 *  age_s = how many seconds ago the reading was taken (readings saved while Wi-Fi was down). */
function doPost(e) {
  let b;
  try { b = JSON.parse(e.postData.contents); } catch (err) { return out_({ ok: false, err: 'bad json' }); }
  if (b.key !== SECRET) return out_({ ok: false, err: 'bad key' });
  const list = Array.isArray(b.readings) ? b.readings.slice(0, 600) : [b];
  const now = Date.now();
  const dev = String(b.device || 'Room').slice(0, 30);
  const rows = list.map(r => { const ms = now - (Number(r.age_s) || 0) * 1000;
    return [Utilities.formatDate(new Date(ms), TZ, 'yyyy-MM-dd HH:mm:ss'), dev,
            num_(r.temp), num_(r.rh), num_(r.bat), num_(r.batv), ms]; });
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const s = sheet_();
    s.getRange(s.getLastRow() + 1, 1, rows.length, HEAD.length).setValues(rows);
  } finally { lock.releaseLock(); }
  return out_({ ok: true, saved: rows.length });
}

/** Opening the Web App link in a browser shows the dashboard. */
function doGet() {
  sheet_();
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('Filament Humidity Guard')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

/** Called by the dashboard: readings of the last N days, all devices. */
function getData(days) {
  days = Math.min(Number(days) || 7, 31);
  const s = sheet_();
  const n = s.getLastRow() - 1;
  if (n < 1) return [];
  const want = Math.min(n, days * 288 * 4);            // up to 4 devices at 5-min interval
  const v = s.getRange(s.getLastRow() - want + 1, 1, want, HEAD.length).getValues();
  const cut = Date.now() - days * 864e5;
  return v.map(r => ({ t: Number(r[6]) || (r[0] instanceof Date ? r[0].getTime() : 0), dev: String(r[1]), T: r[2], rh: r[3], b: r[4] }))
          .filter(o => o.t >= cut && o.rh !== '');
}
