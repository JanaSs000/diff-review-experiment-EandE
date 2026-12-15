// Checks the counterbalancing and CSV logic.  Run:  node tests/session.test.js
const assert = require("assert");
const path = require("path");
const app = p => require(path.join(__dirname, "..", "app", p));
const { CONFIG, GROUPS } = app("config.js");
const { PRACTICE, SCENARIOS } = app("scenarios.js");
const { buildPlan, toCSV, CSV_COLUMNS } = app("session.js");

let failures = 0;
const check = (name, fn) => { try { fn(); console.log("PASS " + name); } catch (e) { failures++; console.log("FAIL " + name + ": " + e.message); } };

for (const group of [1, 2, 3, 4]) {
  for (const practiceCount of [CONFIG.PRACTICE_COUNT, CONFIG.PILOT_PRACTICE_COUNT]) {
    check(`group ${group}, ${practiceCount} practice tasks`, () => {
      const plan = buildPlan({ group, seed: 12345, practiceCount, practice: PRACTICE, scenarios: SCENARIOS, groups: GROUPS });
      const measured = plan.filter(t => t.phase === "measured");
      const practice = plan.filter(t => t.phase === "practice");
      assert.strictEqual(practice.length, practiceCount);
      assert.strictEqual(measured.length, 16);
      assert.strictEqual(new Set(measured.map(t => t.scenario.id)).size, 16, "every scenario exactly once");
      assert.strictEqual(measured.filter(t => t.layout === "unified").length, 8);
      for (const b of [1, 2]) {
        const blk = measured.filter(t => t.block === b);
        assert.strictEqual(blk.length, 8);
        assert.ok(blk.every(t => t.layout === GROUPS[group][b - 1].layout && t.scenario.set === GROUPS[group][b - 1].set));
      }
      const u = practice.filter(t => t.layout === "unified").length;
      assert.ok(Math.abs(u - (practiceCount - u)) <= 1, "practice balanced over layouts (within 1)");
      assert.strictEqual(practice[practice.length - 1].layout, GROUPS[group][0].layout, "last practice task uses the block-1 layout");
      assert.deepStrictEqual(plan.map(t => t.overall), plan.map((_, i) => i + 1));
    });
  }
}

check("Latin square: across the 4 groups each set meets each layout in each block position once", () => {
  const seen = new Set();
  for (const g of [1, 2, 3, 4]) GROUPS[g].forEach((b, i) => seen.add(`${i}-${b.set}-${b.layout}`));
  assert.strictEqual(seen.size, 8);
});

check("same seed gives the same order, different seed a different one", () => {
  const ids = seed => buildPlan({ group: 1, seed, practiceCount: 2, practice: PRACTICE, scenarios: SCENARIOS, groups: GROUPS }).map(t => t.scenario.id).join();
  assert.strictEqual(ids(7), ids(7));
  assert.notStrictEqual(ids(7), ids(8));
});

check("CSV escapes commas, quotes and newlines", () => {
  const csv = toCSV([{ participant_id: "P-1", comments: 'a, "b"\nc' }]);
  const lines = csv.split("\n");
  assert.strictEqual(lines[0], CSV_COLUMNS.join(","));
  assert.ok(csv.includes('"a, ""b""\nc"'));
});

console.log(failures === 0 ? "\nAll checks passed." : `\n${failures} check(s) failed.`);
process.exit(failures === 0 ? 0 : 1);
