// Settings for the study. Values marked PILOT are fixed after the pilot and
// must not change once real data collection starts.
const CONFIG = {
  STUDY_VERSION: "3.0", // 3.0 = final tasks after the 11 Dec pilot; older data must not be analysed

  // PILOT: number of practice tasks in the real run (even, so both layouts are practised).
  // Chosen from the pilot learning curve; see analysis/pilot.py.
  PRACTICE_COUNT: 3, // set from the pilot on 11 Dec (results/pilot-summary.txt)

  // In pilot mode (?pilot=1) all practice tasks are shown, so the learning curve can be seen.
  PILOT_PRACTICE_COUNT: 6,

  // Pause between the two blocks, in seconds.
  PAUSE_SECONDS: 10,

  // Minimum window width in pixels, so the side-by-side layout is never squeezed.
  MIN_WIDTH: 1280,

  // Google Apps Script web-app URL that collects results in a Google Sheet (see tools/google-apps-script.gs).
  // Leave empty to use server.py instead (or, when opened as a file, a CSV download).
  RESULTS_URL: "https://script.google.com/macros/s/AKfycbwWFN7bvI7cIDsUJr9jm5e6GI_Qr5DTm7M2B2gJAiwWULL378r4CHMrKgWxfrH7da_6/exec",

  // Shown on the last page if saving online fails: where participants send their CSV file.
  SUBMIT_INSTRUCTIONS: "Please send the downloaded file to the experimenter (by email or the chat you received the link in).",
};

// Latin square: which set is shown in which layout, and which layout comes first.
const GROUPS = {
  1: [{ set: "A", layout: "unified" }, { set: "B", layout: "side-by-side" }],
  2: [{ set: "A", layout: "side-by-side" }, { set: "B", layout: "unified" }],
  3: [{ set: "B", layout: "unified" }, { set: "A", layout: "side-by-side" }],
  4: [{ set: "B", layout: "side-by-side" }, { set: "A", layout: "unified" }],
};

if (typeof module !== "undefined") module.exports = { CONFIG, GROUPS };
