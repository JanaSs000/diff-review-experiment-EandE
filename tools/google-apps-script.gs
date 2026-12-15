/**
 * Collects experiment results in a Google Sheet and hands out balanced groups.
 * Used when the app is hosted on GitHub Pages (see README, "Hosting on GitHub Pages").
 *
 * Setup: create a Google Sheet, open Extensions > Apps Script, replace the code with this file,
 * then Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone.
 * Copy the web-app URL into RESULTS_URL in app/config.js.
 *
 * GET  ?action=group&track=code|text&pilot=0|1  -> {"group": 1-4}: the group with the fewest
 *      completed participants in that track, counting people who started in the last 30 minutes.
 * POST body {"participant_id", "pilot", "csv"}   -> appends the CSV rows to the sheet "main" or "pilot".
 */
var PENDING_MINUTES = 30;

function sheetFor_(pilot) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var name = String(pilot) === "1" ? "pilot" : "main";
  return ss.getSheetByName(name) || ss.insertSheet(name);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function completedCounts_(sheet, track) {
  var counts = { 1: 0, 2: 0, 3: 0, 4: 0 };
  var values = sheet.getDataRange().getValues();
  if (values.length < 2) return counts;
  var h = values[0];
  var iPid = h.indexOf("participant_id"), iTrack = h.indexOf("track"), iGroup = h.indexOf("group");
  var seen = {};
  for (var r = 1; r < values.length; r++) {
    var pid = values[r][iPid];
    if (seen[pid] || values[r][iTrack] !== track) continue;
    seen[pid] = true;
    var g = Number(values[r][iGroup]);
    if (counts[g] !== undefined) counts[g]++;
  }
  return counts;
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (p.action !== "group" || (p.track !== "code" && p.track !== "text")) return json_({ error: "bad request" });
  var pilot = p.pilot === "1" ? "1" : "0";
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var counts = completedCounts_(sheetFor_(pilot), p.track);
    var props = PropertiesService.getScriptProperties();
    var now = Date.now();
    var pending = JSON.parse(props.getProperty("pending") || "[]").filter(function (x) {
      return now - x.t < PENDING_MINUTES * 60 * 1000;
    });
    pending.forEach(function (x) { if (x.track === p.track && x.pilot === pilot) counts[x.group]++; });
    var group = 1;
    [2, 3, 4].forEach(function (g) { if (counts[g] < counts[group]) group = g; });
    pending.push({ t: now, track: p.track, pilot: pilot, group: group });
    props.setProperty("pending", JSON.stringify(pending));
    return json_({ group: group });
  } finally {
    lock.releaseLock();
  }
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    var body = JSON.parse(e.postData.contents);
    var rows = Utilities.parseCsv(String(body.csv || ""));
    if (rows.length < 2 || rows[0].indexOf("time_ms") < 0) return json_({ saved: false, error: "not an experiment CSV" });
    var sheet = sheetFor_(body.pilot);
    if (sheet.getLastRow() === 0) sheet.appendRow(rows[0]);
    var header = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
    // a newer app version may send extra columns: add them to the header instead of dropping them
    var extra = rows[0].filter(function (name) { return header.indexOf(name) < 0; });
    if (extra.length) {
      sheet.getRange(1, header.length + 1, 1, extra.length).setValues([extra]);
      header = header.concat(extra);
    }
    // write columns in the sheet's header order, so a changed column order never mixes up data
    var idx = header.map(function (name) { return rows[0].indexOf(name); });
    var out = rows.slice(1).map(function (r) { return idx.map(function (i) { return i < 0 ? "" : r[i]; }); });
    // store every value as text, so ids, times and answers are never reformatted by Sheets
    sheet.getRange(sheet.getLastRow() + 1, 1, out.length, header.length).setNumberFormat("@").setValues(out);

    // this participant is no longer pending
    var props = PropertiesService.getScriptProperties();
    var pending = JSON.parse(props.getProperty("pending") || "[]");
    var track = out[0][header.indexOf("track")], group = Number(out[0][header.indexOf("group")]);
    var pilot = String(body.pilot) === "1" ? "1" : "0";
    for (var i = 0; i < pending.length; i++) {
      if (pending[i].track === track && pending[i].pilot === pilot && pending[i].group === group) { pending.splice(i, 1); break; }
    }
    props.setProperty("pending", JSON.stringify(pending));
    return json_({ saved: true });
  } catch (err) {
    return json_({ saved: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
