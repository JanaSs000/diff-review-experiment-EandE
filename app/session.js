// Session logic with no DOM access, so it can be tested with Node.

// Small seeded random generator (mulberry32), so every task order can be reproduced from the logged seed.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle(list, rand) {
  const a = list.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// Builds the ordered list of tasks for one participant.
// Practice tasks alternate layouts and end on the layout of block 1.
function buildPlan({ group, seed, practiceCount, practice, scenarios, groups }) {
  const blocks = groups[group];
  if (!blocks) throw new Error("Unknown group " + group);
  const rand = mulberry32(seed);
  const tasks = [];

  const first = blocks[0].layout;
  const other = first === "unified" ? "side-by-side" : "unified";
  practice.slice(0, practiceCount).forEach((s, i) => {
    const layout = (practiceCount - i) % 2 === 0 ? other : first;
    tasks.push({ phase: "practice", block: 0, position: i + 1, scenario: s, layout });
  });

  blocks.forEach((b, bi) => {
    const items = shuffle(scenarios.filter(s => s.set === b.set), rand);
    items.forEach((s, i) => tasks.push({ phase: "measured", block: bi + 1, position: i + 1, scenario: s, layout: b.layout }));
  });

  tasks.forEach((t, i) => { t.overall = i + 1; });
  return tasks;
}

function csvCell(v) {
  if (v === null || v === undefined) return "";
  const s = String(v);
  return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

const CSV_COLUMNS = [
  "study_version", "participant_id", "pilot", "track", "group", "group_source", "seed",
  "phase", "block", "position_in_block", "overall_position",
  "scenario_id", "scenario_set", "layout", "truth", "unintended_kind", "unintended_position", "diff_areas",
  "answer", "correct", "time_ms", "interrupted", "blur_count", "unfocused_ms", "started_at",
  "can_read_code", "programming_years", "diff_familiarity", "role", "age_group", "gender", "device",
  "window_width", "window_height", "user_agent", "preferred_layout", "comments",
];

function toCSV(rows) {
  const lines = [CSV_COLUMNS.join(",")];
  for (const r of rows) lines.push(CSV_COLUMNS.map(c => csvCell(r[c])).join(","));
  return lines.join("\n") + "\n";
}

if (typeof module !== "undefined") module.exports = { mulberry32, shuffle, buildPlan, toCSV, CSV_COLUMNS };
