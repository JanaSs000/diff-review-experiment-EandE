// Line-based diff (longest common subsequence) and the two layouts built from it.
// Both layouts are computed from the same list of operations, so they always
// show exactly the same change.

function diffLines(before, after) {
  const n = before.length, m = after.length;
  const L = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      L[i][j] = before[i] === after[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    }
  }
  const ops = [];
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (before[i] === after[j]) { ops.push({ type: "same", a: i + 1, b: j + 1, text: before[i] }); i++; j++; }
    else if (L[i + 1][j] >= L[i][j + 1]) { ops.push({ type: "del", a: i + 1, text: before[i] }); i++; }
    else { ops.push({ type: "add", b: j + 1, text: after[j] }); j++; }
  }
  while (i < n) { ops.push({ type: "del", a: i + 1, text: before[i] }); i++; }
  while (j < m) { ops.push({ type: "add", b: j + 1, text: after[j] }); j++; }
  return ops;
}

// Unified: one column. Inside each changed hunk, removed lines come first, then added lines.
function unifiedRows(ops) {
  const rows = [];
  let k = 0;
  while (k < ops.length) {
    if (ops[k].type === "same") { rows.push({ kind: "same", a: ops[k].a, b: ops[k].b, text: ops[k].text }); k++; continue; }
    const dels = [], adds = [];
    while (k < ops.length && ops[k].type !== "same") { (ops[k].type === "del" ? dels : adds).push(ops[k]); k++; }
    dels.forEach(o => rows.push({ kind: "del", a: o.a, b: null, text: o.text }));
    adds.forEach(o => rows.push({ kind: "add", a: null, b: o.b, text: o.text }));
  }
  return rows;
}

// Side-by-side: two columns. Inside each changed hunk, removed and added lines are paired
// row by row; a side with fewer lines gets empty cells.
function sideBySideRows(ops) {
  const rows = [];
  let k = 0;
  while (k < ops.length) {
    if (ops[k].type === "same") {
      rows.push({ left: { kind: "same", n: ops[k].a, text: ops[k].text }, right: { kind: "same", n: ops[k].b, text: ops[k].text } });
      k++; continue;
    }
    const dels = [], adds = [];
    while (k < ops.length && ops[k].type !== "same") { (ops[k].type === "del" ? dels : adds).push(ops[k]); k++; }
    for (let r = 0; r < Math.max(dels.length, adds.length); r++) {
      const d = dels[r], a = adds[r];
      rows.push({
        left: d ? { kind: "del", n: d.a, text: d.text } : { kind: "empty", n: null, text: "" },
        right: a ? { kind: "add", n: a.b, text: a.text } : { kind: "empty", n: null, text: "" },
      });
    }
  }
  return rows;
}

// Number of changed hunks (used by the material checks).
function hunkCount(ops) {
  let count = 0, inHunk = false;
  for (const o of ops) {
    if (o.type === "same") inHunk = false;
    else if (!inHunk) { count++; inHunk = true; }
  }
  return count;
}

if (typeof module !== "undefined") module.exports = { diffLines, unifiedRows, sideBySideRows, hunkCount };
