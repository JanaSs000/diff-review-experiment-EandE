// Web application for Assignment 2: unified vs side-by-side diff.
// Runs entirely in the browser; results are downloaded as a CSV file.
(function () {
  const app = document.getElementById("app");
  const params = new URLSearchParams(window.location.search);

  const state = {
    participantId: params.get("pid") || makeId(),
    pilot: params.get("pilot") === "1",
    group: null,
    groupSource: null,
    seed: Math.floor(Math.random() * 2 ** 31),
    background: {},
    track: null,
    plan: [],
    index: 0,
    rows: [],
    closing: {},
    current: null, // { start, interrupted, blurCount }
  };

  // Where groups come from and results go:
  //   CONFIG.RESULTS_URL set   -> the Google Apps Script web app (GitHub Pages hosting)
  //   served over http(s)      -> server.py on the experimenter's laptop
  //   opened as a file         -> random group (or ?group=) and a CSV download
  // If the online part fails, the app falls back to a random group and a CSV download.
  const serverMode = window.location.protocol.startsWith("http");
  const sheetMode = !!CONFIG.RESULTS_URL;

  const g = parseInt(params.get("group"), 10);
  if (GROUPS[g]) { state.group = g; state.groupSource = "url"; }

  async function assignGroup() {
    if (state.group) return;
    if (sheetMode || serverMode) {
      try {
        const q = `track=${state.track}&pilot=${state.pilot ? 1 : 0}`;
        const url = sheetMode ? `${CONFIG.RESULTS_URL}?action=group&${q}` : `api/group?${q}`;
        const r = await fetch(url, { cache: "no-store" });
        const j = await r.json();
        if (GROUPS[j.group]) { state.group = j.group; state.groupSource = "server"; return; }
      } catch (e) { /* fall back to random */ }
    }
    state.group = 1 + Math.floor(Math.random() * 4);
    state.groupSource = "random";
  }

  // ---------- helpers ----------
  function makeId() {
    const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    let s = "P-";
    for (let i = 0; i < 6; i++) s += chars[Math.floor(Math.random() * chars.length)];
    return s;
  }
  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function show(html) { app.innerHTML = html; window.scrollTo(0, 0); }
  function on(id, ev, fn) { const el = document.getElementById(id); if (el) el.addEventListener(ev, fn); }
  function wideEnough() { return window.innerWidth >= CONFIG.MIN_WIDTH; }

  // ---------- interruption tracking (the human version of "background load") ----------
  // A task counts as interrupted if the tab was hidden, or the window was out of focus
  // for more than UNFOCUSED_LIMIT_MS in total. Short focus losses (a second monitor,
  // a notification, a browser extension) are logged but do not count.
  const UNFOCUSED_LIMIT_MS = 2000;
  let blurredAt = null;
  document.addEventListener("visibilitychange", () => { if (document.hidden && state.current) state.current.hidden = true; });
  window.addEventListener("blur", () => {
    blurredAt = performance.now();
    if (state.current) state.current.blurCount++;
  });
  window.addEventListener("focus", () => {
    if (blurredAt !== null && state.current) state.current.unfocusedMs += performance.now() - Math.max(blurredAt, state.current.start);
    blurredAt = null;
  });

  // ---------- diff rendering ----------
  function renderDiff(scenario, track, layout) {
    const lines = scenario[track];
    const ops = diffLines(lines.before, lines.after);
    const cls = "diff " + track;
    if (layout === "unified") {
      const rows = unifiedRows(ops).map(r => {
        const sign = r.kind === "del" ? "−" : r.kind === "add" ? "+" : "";
        const c = r.kind === "same" ? "" : r.kind;
        return `<tr><td class="num ${c}">${r.a ?? ""}</td><td class="num ${c}">${r.b ?? ""}</td>` +
          `<td class="sign ${c}">${sign}</td><td class="${c}">${esc(r.text)}</td></tr>`;
      }).join("");
      return `<table class="${cls}"><thead><tr><td class="num">Old</td><td class="num">New</td><td class="sign"></td><td>Before and after</td></tr></thead><tbody>${rows}</tbody></table>`;
    }
    const rows = sideBySideRows(ops).map(r => {
      const cell = (x, sideSign) => {
        const c = x.kind === "same" ? "" : x.kind;
        const sign = x.kind === "del" || x.kind === "add" ? sideSign : "";
        return `<td class="num ${c}">${x.n ?? ""}</td><td class="sign ${c}">${sign}</td><td class="${c}">${esc(x.text)}</td>`;
      };
      return `<tr>${cell(r.left, "−")}<td class="sep"></td>${cell(r.right, "+")}</tr>`;
    }).join("");
    return `<table class="${cls}"><colgroup><col style="width:44px"><col style="width:22px"><col><col style="width:0"><col style="width:44px"><col style="width:22px"><col></colgroup>` +
      `<thead><tr><td class="num"></td><td class="sign"></td><td>Before</td><td class="sep"></td><td class="num"></td><td class="sign"></td><td>After</td></tr></thead><tbody>${rows}</tbody></table>`;
  }

  const legend = `<p class="legend"><span class="chip del">− removed</span> &nbsp; <span class="chip add">+ added</span></p>`;
  const QUESTION = "Does this modification implement the request without introducing any unintended changes?";

  // ---------- screens ----------
  function welcome() {
    if (!wideEnough()) return tooNarrow(welcome);
    show(`
      <h1>Reviewing changes: a short study</h1>
      <p>Thank you for helping with our course project in Experimentation &amp; Evaluation.</p>
      <p>You will see a series of short changes made to a set of rules. For each one you decide whether the change does what was asked, and nothing else. The study takes about 10 minutes.</p>
      <h2>Before you start</h2>
      <ul>
        <li>Use a laptop or desktop computer and keep this window wide.</li>
        <li>Sit somewhere quiet and do the whole study in one go.</li>
        <li>Please turn off notifications and do not switch to other tabs or apps until the end.</li>
        <li>Work as accurately and as quickly as you comfortably can.</li>
      </ul>
      <h2>Your data</h2>
      <p>Participation is voluntary and anonymous: we record your answers, how long each one takes and a few background questions, under a random code (${esc(state.participantId)}). No names or emails are stored. You can stop at any time by closing this page.</p>
      <p><label><input type="checkbox" id="consent"> I have read the above and agree to take part.</label></p>
      <div class="actions"><button id="start" disabled>Start</button></div>
      ${state.pilot ? '<p class="muted">Pilot mode</p>' : ""}
    `);
    on("consent", "change", e => { document.getElementById("start").disabled = !e.target.checked; });
    on("start", "click", backgroundForm);
  }

  function tooNarrow(next) {
    show(`<div class="warning"><h1>Please make this window wider</h1>
      <p>This study needs a window at least ${CONFIG.MIN_WIDTH} pixels wide (yours is ${window.innerWidth}). Please maximise the window or use a laptop or desktop computer. Phones and tablets are not supported.</p></div>`);
    const handler = () => { if (wideEnough()) { window.removeEventListener("resize", handler); next(); } };
    window.addEventListener("resize", handler);
  }

  function radio(name, label, options) {
    return `<div class="q"><span class="qt">${label}</span>` +
      options.map(o => `<label class="opt"><input type="radio" name="${name}" value="${esc(o[0])}"> ${esc(o[1])}</label>`).join("") + `</div>`;
  }

  function backgroundForm() {
    show(`
      <h1>About you</h1>
      <form id="bg">
        ${radio("can_read_code", "Can you comfortably read simple code, such as a short Python function?", [["yes", "Yes"], ["no", "No"]])}
        ${radio("programming_years", "How many years of programming experience do you have?", [["0", "None"], ["<1", "Less than 1 year"], ["1-2", "1 to 2 years"], ["3-5", "3 to 5 years"], [">5", "More than 5 years"]])}
        ${radio("diff_familiarity", "How familiar are you with tools that show changes between two versions (for example GitHub, Git, or Track Changes in Word)?", [["1", "1 - Never used them"], ["2", "2"], ["3", "3"], ["4", "4"], ["5", "5 - Use them every week"]])}
        ${radio("role", "What describes you best?", [["bachelor", "Bachelor student"], ["master", "Master student"], ["phd", "PhD student or researcher"], ["professional", "Working professional"], ["other", "Other"]])}
        ${radio("age_group", "How old are you?", [["<20", "Under 20"], ["20-24", "20 to 24"], ["25-29", "25 to 29"], ["30-39", "30 to 39"], ["40-49", "40 to 49"], ["50+", "50 or older"], ["prefer_not", "Prefer not to say"]])}
        ${radio("gender", "What is your gender?", [["woman", "Woman"], ["man", "Man"], ["nonbinary", "Non-binary"], ["self", "Other"], ["prefer_not", "Prefer not to say"]])}
        ${radio("device", "Which device are you using?", [["laptop", "Laptop screen"], ["external", "Laptop or desktop with an external monitor"]])}
      </form>
      <div class="actions"><button id="next" disabled>Continue</button></div>
    `);
    const form = document.getElementById("bg");
    const names = ["can_read_code", "programming_years", "diff_familiarity", "role", "age_group", "gender", "device"];
    form.addEventListener("change", () => {
      document.getElementById("next").disabled = !names.every(n => form.querySelector(`input[name="${n}"]:checked`));
    });
    on("next", "click", async () => {
      document.getElementById("next").disabled = true;
      names.forEach(n => { state.background[n] = form.querySelector(`input[name="${n}"]:checked`).value; });
      const forced = params.get("track");
      state.track = forced === "code" || forced === "text" ? forced : (state.background.can_read_code === "yes" ? "code" : "text");
      await assignGroup();
      state.plan = buildPlan({
        group: state.group, seed: state.seed,
        practiceCount: state.pilot ? CONFIG.PILOT_PRACTICE_COUNT : CONFIG.PRACTICE_COUNT,
        practice: PRACTICE, scenarios: SCENARIOS, groups: GROUPS,
      });
      introduction();
    });
  }

  function introduction() {
    const example = {
      code: { before: ["def shoe_price(size):", "    if size < 30: return 40", "    return 80"], after: ["def shoe_price(size):", "    if size < 30: return 45", "    return 80"] },
      text: { before: ["Children's shoes (below size 30) cost CHF 40.", "All other shoes cost CHF 80."], after: ["Children's shoes (below size 30) cost CHF 45.", "All other shoes cost CHF 80."] },
    };
    const what = state.track === "code" ? "a short piece of code" : "a short set of rules";
    show(`
      <h1>How it works</h1>
      <p>Each task shows a <b>change request</b> and a <b>modification</b> of ${what}. The modification is shown in one of two ways. Both show exactly the same information: removed lines are marked <span class="legend"><span class="chip del">−</span></span>, added lines are marked <span class="legend"><span class="chip add">+</span></span>.</p>
      <div class="request"><div class="label">Change request</div>Raise the price of children's shoes from CHF 40 to CHF 45; keep everything else unchanged.</div>
      <h2>Layout 1: one column</h2>
      ${renderDiff(example, state.track, "unified")}
      <h2>Layout 2: two columns</h2>
      ${renderDiff(example, state.track, "side-by-side")}
      <p>For every task, answer the question: <i>${QUESTION}</i></p>
      <ul>
        <li><b>Yes</b> if the modification makes the requested change and nothing else.</li>
        <li><b>No</b> if anything else was changed, removed or added.</li>
      </ul>
      <p>The example above would be a <b>Yes</b>. Some modifications are correct and some are not.</p>
      <p>You will first do ${state.plan.filter(t => t.phase === "practice").length} practice tasks, where we tell you if your answer was right. After that, there is no feedback.</p>
      <div class="actions"><button id="next">Start practice</button></div>
    `);
    on("next", "click", nextTask);
  }

  function nextTask() {
    if (state.index >= state.plan.length) return closing();
    const t = state.plan[state.index];
    const prev = state.plan[state.index - 1];
    if (t.phase === "measured" && (!prev || prev.phase === "practice")) return blockIntro(t, "The practice is over. From now on there is no feedback.");
    if (t.phase === "measured" && prev && prev.block !== t.block) return pause(t);
    renderTask(t);
  }

  function blockIntro(t, text) {
    show(`<h1>Part ${t.block} of 2</h1><p>${text}</p><p>The next 8 tasks use the <b>${t.layout === "unified" ? "one-column" : "two-column"}</b> layout.</p>
      <div class="actions"><button id="next">Continue</button></div>`);
    on("next", "click", () => renderTask(t));
  }

  function pause(t) {
    let left = CONFIG.PAUSE_SECONDS;
    show(`<h1>Short break</h1><p>Part 1 is done. Take a short breath before part 2.</p>
      <p>The next 8 tasks use the <b>${t.layout === "unified" ? "one-column" : "two-column"}</b> layout.</p>
      <div class="actions"><button id="next" disabled>Continue (<span id="left">${left}</span>)</button></div>`);
    const timer = setInterval(() => {
      left--;
      const el = document.getElementById("left");
      if (el) el.textContent = left;
      if (left <= 0) {
        clearInterval(timer);
        const b = document.getElementById("next");
        b.disabled = false; b.textContent = "Continue";
      }
    }, 1000);
    on("next", "click", () => renderTask(t));
  }

  function renderTask(t) {
    if (!wideEnough()) return tooNarrow(() => renderTask(t));
    const label = t.phase === "practice"
      ? `Practice task ${t.position} of ${state.plan.filter(x => x.phase === "practice").length}`
      : `Part ${t.block} of 2 · Task ${t.position} of 8`;
    show(`
      <div class="progress">${label}</div>
      <div class="request"><div class="label">Change request</div>${esc(t.scenario.request)}</div>
      ${renderDiff(t.scenario, state.track, t.layout)}
      ${legend}
      <p class="question">${QUESTION}</p>
      <div class="actions answer-buttons"><button id="yes">Yes</button><button id="no">No</button></div>
      <div id="fb"></div>
    `);
    // Start timing once the task has actually been painted.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      state.current = { start: performance.now(), startedAt: new Date().toISOString(), hidden: false, blurCount: 0, unfocusedMs: 0 };
      if (!document.hasFocus()) blurredAt = performance.now();
    }));
    const answer = a => {
      if (!state.current) return; // clicked before the first paint finished
      const time = performance.now() - state.current.start;
      if (blurredAt !== null) state.current.unfocusedMs += performance.now() - Math.max(blurredAt, state.current.start);
      record(t, a, time);
      document.getElementById("yes").disabled = true;
      document.getElementById("no").disabled = true;
      state.index++;
      if (t.phase === "practice") return practiceFeedback(t, a);
      nextTask();
    };
    on("yes", "click", () => answer("yes"));
    on("no", "click", () => answer("no"));
  }

  function practiceFeedback(t, a) {
    const right = (a === "yes") === (t.scenario.truth === "correct");
    const expl = t.scenario.truth === "correct"
      ? "Only the requested change was made, so the right answer was Yes."
      : "Something besides the requested change was modified, so the right answer was No.";
    document.getElementById("fb").innerHTML =
      `<div class="feedback ${right ? "ok" : "bad"}"><b>${right ? "Correct." : "Not quite."}</b> ${expl}</div>
       <div class="actions"><button id="cont">Continue</button></div>`;
    on("cont", "click", nextTask);
  }

  function record(t, answer, timeMs) {
    const s = t.scenario;
    state.rows.push({
      study_version: CONFIG.STUDY_VERSION,
      participant_id: state.participantId,
      pilot: state.pilot ? 1 : 0,
      track: state.track,
      group: state.group,
      group_source: state.groupSource,
      seed: state.seed,
      phase: t.phase,
      block: t.block,
      position_in_block: t.position,
      overall_position: t.overall,
      scenario_id: s.id,
      scenario_set: s.set || "",
      layout: t.layout,
      truth: s.truth,
      unintended_kind: s.kind,
      unintended_position: s.position || "",
      diff_areas: s.hunks,
      answer: answer,
      correct: (answer === "yes") === (s.truth === "correct") ? 1 : 0,
      time_ms: timeMs.toFixed(1),
      interrupted: state.current.hidden || state.current.unfocusedMs > UNFOCUSED_LIMIT_MS ? 1 : 0,
      blur_count: state.current.blurCount,
      unfocused_ms: state.current.unfocusedMs.toFixed(0),
      started_at: state.current.startedAt,
      can_read_code: state.background.can_read_code,
      programming_years: state.background.programming_years,
      diff_familiarity: state.background.diff_familiarity,
      role: state.background.role,
      age_group: state.background.age_group,
      gender: state.background.gender,
      device: state.background.device,
      window_width: window.innerWidth,
      window_height: window.innerHeight,
      user_agent: navigator.userAgent,
    });
    state.current = null;
    backup();
  }

  function backup() {
    try { localStorage.setItem("exp02_" + state.participantId, JSON.stringify(state.rows)); } catch (e) { /* storage may be disabled */ }
  }

  function closing() {
    show(`
      <h1>Almost done</h1>
      <form id="cl">
        ${radio("preferred_layout", "Which layout did you find easier to work with?", [["unified", "One column"], ["side-by-side", "Two columns"], ["none", "No preference"]])}
        <div class="q"><span class="qt">Was anything unclear or confusing? (optional)</span><textarea id="comments" rows="3"></textarea></div>
      </form>
      <div class="actions"><button id="next" disabled>Finish</button></div>
    `);
    const form = document.getElementById("cl");
    form.addEventListener("change", () => {
      document.getElementById("next").disabled = !form.querySelector('input[name="preferred_layout"]:checked');
    });
    on("next", "click", () => {
      const pref = form.querySelector('input[name="preferred_layout"]:checked').value;
      const comments = document.getElementById("comments").value.trim();
      state.rows.forEach(r => { r.preferred_layout = pref; r.comments = comments; });
      backup();
      done();
    });
  }

  function download() {
    const blob = new Blob([toCSV(state.rows)], { type: "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `exp02_${state.pilot ? "pilot_" : ""}${state.participantId}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  async function done() {
    if (sheetMode || serverMode) {
      show(`<h1>Saving your answers…</h1>`);
      try {
        const body = JSON.stringify({ participant_id: state.participantId, pilot: state.pilot ? 1 : 0, csv: toCSV(state.rows) });
        // text/plain avoids a CORS preflight, which Google Apps Script does not answer
        const r = sheetMode
          ? await fetch(CONFIG.RESULTS_URL, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body })
          : await fetch("api/submit", { method: "POST", headers: { "Content-Type": "application/json" }, body });
        const j = r.ok ? await r.json().catch(() => ({})) : {};
        if (r.ok && j.saved) {
          show(`
            <h1>Thank you!</h1>
            <p>Your answers have been saved. You can close this page now.</p>
            <p class="muted">We do not share which layout we expected to work better, so that other participants are not influenced. Please do not discuss the tasks with people who have not taken part yet.</p>
          `);
          return;
        }
      } catch (e) { /* fall back to a download */ }
    }
    show(`
      <h1>Thank you!</h1>
      <p>Your answers have been saved to a file called <b>exp02_${state.pilot ? "pilot_" : ""}${esc(state.participantId)}.csv</b> in your downloads.</p>
      <p>${esc(CONFIG.SUBMIT_INSTRUCTIONS)}</p>
      <div class="actions"><button id="again" class="secondary">Download the file again</button></div>
      <p class="muted">We do not share which layout we expected to work better, so that other participants are not influenced. Please do not discuss the tasks with people who have not taken part yet.</p>
    `);
    on("again", "click", download);
    download();
  }

  welcome();
})();
