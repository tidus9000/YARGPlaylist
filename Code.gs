// Google Apps Script bound to the "Request a song" form's responses sheet.
// Deployed as a web app: Execute as Me, Who has access: Anyone.
// Live URL: https://script.google.com/macros/s/AKfycbxhJCChXehX-L9aHmFXwg2I_xI9LAsECT3Tf3lkXMDpV_RtysZHYbShol9X-GZeaeEj/exec
// After editing, redeploy with Deploy > Manage deployments > Edit > New version (keeps the same URL).

const GID = 1761944699; // the form responses tab

function sheet_() {
  return SpreadsheetApp.getActive().getSheets().find(s => s.getSheetId() === GID);
}

// GET -> JSON array of [timestampMs, "Title – Artist"]
function doGet() {
  const rows = sheet_().getDataRange().getValues().slice(1)
    .filter(r => r[1])
    .map(r => [new Date(r[0]).getTime(), String(r[1])]);
  return ContentService.createTextOutput(JSON.stringify(rows))
    .setMimeType(ContentService.MimeType.JSON);
}

// POST form-encoded song=... -> appends a row
function doPost(e) {
  const song = String(e.parameter.song || '').trim().slice(0, 200);
  if (!song) return ContentService.createTextOutput('{"ok":false}');
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  sheet_().appendRow([new Date(), song]);
  lock.releaseLock();
  return ContentService.createTextOutput('{"ok":true}')
    .setMimeType(ContentService.MimeType.JSON);
}
