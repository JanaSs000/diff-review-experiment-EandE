// Checks the experimental materials and the diff logic.
// Run from the project root:  node tests/materials.test.js
const assert = require("assert");
const path = require("path");
const { PRACTICE, SCENARIOS } = require(path.join(__dirname, "..", "app", "scenarios.js"));
const { diffLines, unifiedRows, sideBySideRows, hunkCount } = require(path.join(__dirname, "..", "app", "diff.js"));

let failures = 0;
function check(name, fn) {
  try { fn(); console.log("PASS " + name); }
  catch (e) { failures++; console.log("FAIL " + name + ": " + e.message); }
}

const all = PRACTICE.concat(SCENARIOS);

check("16 measured scenarios with unique ids", () => {
  assert.strictEqual(SCENARIOS.length, 16);
  assert.strictEqual(new Set(all.map(s => s.id)).size, all.length);
});

for (const set of ["A", "B"]) {
  check(`set ${set}: 4 correct, 4 incorrect, one of each kind`, () => {
    const s = SCENARIOS.filter(x => x.set === set);
    assert.strictEqual(s.length, 8);
    assert.strictEqual(s.filter(x => x.truth === "correct").length, 4);
    const kinds = s.filter(x => x.truth === "incorrect").map(x => x.kind).sort();
    assert.deepStrictEqual(kinds, ["added", "condition", "removed", "value"]);
  });
}

check("highlighted areas never give the answer away: per set, 2 correct and 2 incorrect with 2 areas, 2 of each with 3", () => {
  for (const set of ["A", "B"]) {
    for (const truth of ["correct", "incorrect"]) {
      const h = SCENARIOS.filter(x => x.set === set && x.truth === truth).map(x => x.hunks).sort();
      assert.deepStrictEqual(h, [2, 2, 3, 3], `${set} ${truth}`);
    }
  }
});

check("each kind is hidden next to a requested change once and on a separate rule once; separate ones are top twice, bottom twice", () => {
  const merged = p => p === "inline" || p === "adjacent";
  for (const kind of ["value", "condition", "removed", "added"]) {
    const pos = SCENARIOS.filter(x => x.kind === kind).map(x => merged(x.position) ? "next to" : "separate").sort();
    assert.deepStrictEqual(pos, ["next to", "separate"], kind);
  }
  const sep = SCENARIOS.filter(x => x.truth === "incorrect" && !merged(x.position)).map(x => x.position).sort();
  assert.deepStrictEqual(sep, ["bottom", "bottom", "top", "top"]);
});

for (const s of all) {
  for (const track of ["code", "text"]) {
    check(`${s.id} ${track}: ${s.truth} has the expected number of changed hunks`, () => {
      const ops = diffLines(s[track].before, s[track].after);
      assert.strictEqual(hunkCount(ops), s.hunks);
      if (s.truth === "incorrect") {
        const nextTo = s.position === "inline" || s.position === "adjacent";
        assert.ok(nextTo ? s.hunks === 2 : s.hunks === 3, "a hidden change next to a requested one adds no area; a separate one adds one");
      }
    });
  }
  check(`${s.id}: code has one rule per text line (plus the def line)`, () => {
    assert.strictEqual(s.code.before.length - 1, s.text.before.length);
    assert.strictEqual(s.code.after.length - 1, s.text.after.length);
  });
  check(`${s.id}: both layouts show the same removed and added lines`, () => {
    for (const track of ["code", "text"]) {
      const ops = diffLines(s[track].before, s[track].after);
      const u = unifiedRows(ops);
      const sb = sideBySideRows(ops);
      const uDel = u.filter(r => r.kind === "del").map(r => r.text);
      const uAdd = u.filter(r => r.kind === "add").map(r => r.text);
      const sDel = sb.filter(r => r.left.kind === "del").map(r => r.left.text);
      const sAdd = sb.filter(r => r.right.kind === "add").map(r => r.right.text);
      assert.deepStrictEqual(uDel, sDel);
      assert.deepStrictEqual(uAdd, sAdd);
      // the left column rebuilds "before", the right column rebuilds "after"
      assert.deepStrictEqual(sb.filter(r => r.left.kind !== "empty").map(r => r.left.text), s[track].before);
      assert.deepStrictEqual(sb.filter(r => r.right.kind !== "empty").map(r => r.right.text), s[track].after);
    }
  });
}

check("every scenario has 8 to 10 rules", () => {
  for (const s of all) {
    for (const track of ["code", "text"]) {
      for (const v of ["before", "after"]) {
        const len = s[track][v].length;
        const rules = track === "code" ? len - 1 : len;
        assert.ok(rules >= 8 && rules <= 10, `${s.id} ${track} ${v} has ${rules} rules`);
      }
    }
  }
});

console.log(failures === 0 ? "\nAll checks passed." : `\n${failures} check(s) failed.`);
process.exit(failures === 0 ? 0 : 1);
