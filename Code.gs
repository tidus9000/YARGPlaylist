// Google Apps Script bound to the "Request a song" form's responses sheet.
// Deployed as a web app: Execute as Me, Who has access: Anyone.
// Live URL: https://script.google.com/macros/s/AKfycbxhJCChXehX-L9aHmFXwg2I_xI9LAsECT3Tf3lkXMDpV_RtysZHYbShol9X-GZeaeEj/exec
// After editing, redeploy with Deploy > Manage deployments > Edit > New version (keeps the same URL).

const GID = 1761944699; // the form responses tab

function sheet_() {
  return SpreadsheetApp.getActive().getSheets().find(s => s.getSheetId() === GID);
}

// Same normalisation as norm() in index.html, so "Take On Me – a-ha" matches however it was typed.
function norm_(s) {
  return String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g, '');
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// GET -> JSON array of [timestampMs, "Title – Artist"]
function doGet() {
  const rows = sheet_().getDataRange().getValues().slice(1)
    .filter(r => r[1])
    .map(r => [new Date(r[0]).getTime(), String(r[1])]);
  return json_(rows);
}

// POST form-encoded:
//   song=...                -> appends a row
//   action=remove&song=...  -> deletes every row for that song
function doPost(e) {
  const song = String(e.parameter.song || '').trim().slice(0, 200);
  if (!song) return json_({ ok: false });
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    const sh = sheet_();
    if (e.parameter.action === 'remove') {
      const key = norm_(song);
      const values = sh.getDataRange().getValues();
      let removed = 0;
      // Bottom-up so deleting a row doesn't shift the ones still to check. Row 1 is the header.
      for (let i = values.length - 1; i >= 1; i--) {
        if (norm_(values[i][1]) === key) { sh.deleteRow(i + 1); removed++; }
      }
      return json_({ ok: true, removed });
    }
    sh.appendRow([new Date(), song]);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}
