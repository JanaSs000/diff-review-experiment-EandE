// Writes materials/scenarios.md: every scenario in both tracks with its ground truth.
// Run from the project root:  node tools/export_materials.js
const fs = require("fs");
const path = require("path");
const root = path.join(__dirname, "..");
const { PRACTICE, SCENARIOS } = require(path.join(root, "app", "scenarios.js"));

const block = (title, lines) => `${title}\n\n\`\`\`\n${lines.join("\n")}\n\`\`\`\n`;
let md = "# Experimental materials\n\nGenerated from `app/scenarios.js` by `tools/export_materials.js`. Do not edit by hand.\n\n";
md += "| Id | Set | Ground truth | Unintended change | Position | Highlighted areas |\n| --- | --- | --- | --- | --- | --- |\n";
for (const s of SCENARIOS) md += `| ${s.id} | ${s.set} | ${s.truth === "correct" ? "Yes (correct)" : "No (incorrect)"} | ${s.kind} | ${s.position || ""} | ${s.hunks} |\n`;
for (const [title, list] of [["Measured scenarios", SCENARIOS], ["Practice scenarios", PRACTICE]]) {
  md += `\n## ${title}\n`;
  for (const s of list) {
    md += `\n### ${s.id}${s.set ? " (set " + s.set + ")" : ""}: ${s.truth}${s.kind !== "none" ? ", unintended change: " + s.kind + " (" + s.position + ")" : ""}\n\n`;
    md += `**Request:** ${s.request}\n\n`;
    md += block("Code, before:", s.code.before) + "\n" + block("Code, after:", s.code.after) + "\n";
    md += block("Text, before:", s.text.before) + "\n" + block("Text, after:", s.text.after);
  }
}
fs.mkdirSync(path.join(root, "materials"), { recursive: true });
fs.writeFileSync(path.join(root, "materials", "scenarios.md"), md);
console.log("Wrote materials/scenarios.md");
