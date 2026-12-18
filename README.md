# Experiment 2: Does the visualization of changes affect review effectiveness?

A controlled experiment comparing two ways of showing a change: a **unified diff** (one column) and a **side-by-side diff** (two columns). Participants decided whether a modification implements a change request without introducing any unintended change. We measured accuracy and response time.

Experimentation & Evaluation 2026, Assignment 2. The report is submitted separately.

## Results at a glance

22 people took part between 11 and 15 December 2026; 17 remained after the cleaning rules (11 code track, 6 text track). Neither hypothesis is supported (paired t-tests, side-by-side minus unified):

| Hypothesis | Pairs | Unified | Side-by-side | Difference [95% CI] | p |
| --- | --- | --- | --- | --- | --- |
| H1 accuracy | 17 | 93% | 84% | −9 pp [−24, 6] | 0.218 |
| H2 time, correct answers | 14 | 17.6 s | 17.4 s | −0.2 s [−3.6, 3.2] | 0.896 |

Most of the −9 pp accuracy difference comes from two unreliable sessions (see [Analysis](#analysis)). Without them, the difference is −2 pp [−11, 8] (p = 0.709, 15 pairs) and the time difference is +0.4 s [−3.0, 3.8] (p = 0.792, 13 pairs). With 17 pairs, the study can reliably detect only large effects, so the results are inconclusive rather than evidence of no difference.

Full tables are in `results/`, figures in `analysis/figures/`. All of them can be regenerated from the data with the commands below.

## Repository contents

```text
.
├── README.md
├── index.html                 # redirected the GitHub Pages address to app/
├── server.py                  # optional local server: serves the app, assigns groups, saves results to data/
├── app/                       # the web application (plain HTML/CSS/JS, no build step)
│   ├── index.html
│   ├── style.css
│   ├── config.js              # study version, practice count, pause length, minimum window width, Latin-square groups
│   ├── scenarios.js           # all experimental materials (code and text twins, ground truth), generated
│   ├── diff.js                # line diff and the two layouts
│   ├── session.js             # task order, counterbalancing, CSV export
│   └── app.js                 # screens and data recording
├── materials/scenarios.md     # readable export of all scenarios, generated
├── data/
│   ├── main/study_data.csv    # the main study: one row per task, all 22 participants
│   └── pilot/                 # pilot data (11 December), used only to set the practice count and time cap
├── analysis/
│   ├── settings.json          # cleaning rules (time cap, minimum time, careless-responding threshold, alpha)
│   ├── pilot.py               # practice count and time cap from the pilot
│   ├── analysis.py            # descriptive statistics, confidence intervals, paired tests, figures
│   ├── requirements.txt
│   └── figures/               # fig0 design, fig1–fig3 main results, fig4 pilot learning curve
├── results/                   # tables written by the analysis scripts
├── tests/                     # material and counterbalancing checks, data simulator, browser walkthrough
└── tools/
    ├── build_scenarios.py     # generates app/scenarios.js
    ├── export_materials.js    # generates materials/scenarios.md
    ├── design_figure.py       # draws analysis/figures/fig0-design.png
    └── google-apps-script.gs  # collected results in a Google Sheet during the study
```

## Requirements

- Python 3.9 or newer with pandas, scipy and matplotlib: `python3 -m pip install -r analysis/requirements.txt`
- Node.js 18 or newer, only for the checks in `tests/` and the scripts in `tools/`.
- A recent browser (Chrome, Firefox, Safari or Edge) on a laptop or desktop, to run the app.
- Optional, only for `tests/browser_walkthrough.py`: `pip install playwright` and Chrome.

## Reproducing the results

Run from the repository root.

```bash
# 1. Check the materials and the app logic
node tests/materials.test.js
node tests/session.test.js

# 2. Main analysis: writes results/*.csv and analysis/figures/fig1–fig3
python3 analysis/analysis.py

# 3. Pilot analysis: writes results/pilot-summary.txt and analysis/figures/fig4
python3 analysis/pilot.py

# 4. Design figure: writes analysis/figures/fig0-design.png
python3 tools/design_figure.py
```

The checks confirm that each set holds 4 correct and 4 incorrect scenarios with one of each kind of unintended change, that counting highlighted areas never reveals the answer, that the code and text versions of every scenario have the same rules, that both layouts show exactly the same removed and added lines, and that every group sees all 16 scenarios once, 8 per layout.

To try the analysis on simulated data instead (never place simulated files in `data/`):

```bash
python3 tests/simulate.py /tmp/sim/main 24
python3 analysis/analysis.py --data /tmp/sim/main --results /tmp/sim/results --figures /tmp/sim/figures
```

## Design

Within subjects: every participant used both layouts, 8 measured tasks each. The answer to "can you comfortably read simple code?" put each participant in the code track or the text track. Inside each track, a 4-group Latin square balanced the scenario set and the order of the layouts:

| Group | Part 1 | Part 2 |
| --- | --- | --- |
| 1 | Set A, unified | Set B, side-by-side |
| 2 | Set A, side-by-side | Set B, unified |
| 3 | Set B, unified | Set A, side-by-side |
| 4 | Set B, side-by-side | Set A, unified |

Each new participant was assigned the group with the fewest completed participants in their track. Task order inside each part was shuffled with a seeded generator; the seed is logged, so every order can be reproduced.

### Session flow

1. Welcome page with neutral instructions and a consent checkbox. The app refuses windows narrower than 1280 px.
2. Background form: can the participant comfortably read simple code (this sets the track), programming experience, familiarity with diff tools, role, age group, gender (both optional via "Prefer not to say"), device.
3. Explanation of both layouts with the same example.
4. 3 practice tasks, alternating layouts and ending on the layout of part 1, with feedback.
5. Part 1: 8 tasks in one layout, no feedback.
6. A 10-second pause.
7. Part 2: 8 tasks in the other layout, no feedback.
8. Closing questions: preferred layout and comments.

### Materials

Every scenario is a price table of 9 rules (a museum, a pool, a taxi, …), rendered once as code and once as sentences from the same rule list. Every change request asks for 2 or 3 changes, so a participant always has to compare each highlighted change with the request.

| | Correct (answer Yes) | Incorrect (answer No) |
| --- | --- | --- |
| 2 highlighted areas | 2 per set: the request changes 2 rules | 2 per set: the request changes 2 rules, and the unintended change hides inside a requested line or on the rule right next to it |
| 3 highlighted areas | 2 per set: the request changes 3 rules | 2 per set: the request changes 2 rules, and the unintended change is on a separate rule (top twice, bottom twice overall) |

Each kind of unintended change (changed value, changed condition, removed rule, added rule) is hidden next to a requested change once and on a separate rule once. The materials are generated by `tools/build_scenarios.py` (writes `app/scenarios.js`) and exported by `node tools/export_materials.js` (writes `materials/scenarios.md`).

### Control variables

| Control variable | Value | How |
| --- | --- | --- |
| Scenario content | Identical in both layouts | Both layouts are built from the same diff |
| Visual style | Same font, size, colours, line numbers and −/+ markers | One stylesheet |
| Screen | Window at least 1280 px wide | Checked before the start and before every task |
| Distractions | One sitting, notifications off | Asked on the welcome page; tab switches and time out of focus are logged per task |
| Practice | 3 tasks | `PRACTICE_COUNT` in `app/config.js`, set after the pilot |
| Feedback | None on measured tasks | Only practice tasks show feedback |
| Timing | From the first paint of the task to the click, `performance.now()` | Measured in the browser, independent of the network |

## Data collection

The study ran online from 11 to 15 December 2026 on GitHub Pages, on the participants' own computers; there were no in-person sessions. Volunteers received the link over several channels (WhatsApp, Outlook email, AirDrop and others). The Google Apps Script in `tools/google-apps-script.gs` received each finished session, assigned groups, and stored one row per task in a Google Sheet, which was exported as `data/main/study_data.csv`. The script was used only during data collection.

### Running the app locally

- **With the local server:** `python3 server.py`, then open http://localhost:8000. Groups are assigned automatically and each session is saved as a CSV file in `data/main/` (pilot: `data/pilot/`). Remove such test files before re-running the analysis.
- **Without a server:** open `app/index.html` directly. The group comes from `?group=` (or is random) and the browser downloads a CSV file at the end.

`app/config.js` still holds the address of the study's results script. When that script is not deployed, saving fails and the app falls back to the CSV download.

| URL parameter | Meaning |
| --- | --- |
| `?group=1` … `?group=4` | Forces a Latin-square group |
| `?pilot=1` | Pilot mode: 6 practice tasks; the file name starts with `exp02_pilot_` |
| `?track=code` / `?track=text` | Forces a track (normally set by the background question) |
| `?pid=P07` | Sets the anonymous participant id (otherwise random, e.g. `P-K7Q2MX`) |

## Pilot

Pilot sessions ran on 11 December 2026 (`data/pilot/`, summary in `results/pilot-summary.txt`, curve in `analysis/figures/fig4-pilot-learning-curve.png`).

- **Code track:** 3 participants with tasks of version 2.0. Accuracy was 96%, close to the ceiling, so for version 3.0 the hidden changes were made subtler and some requests now add or remove a rule. An earlier pilot with 4-rule tasks (version 1.0) was even closer to the ceiling and is not used.
- **Text track:** 2 participants with no programming experience, version 3.0. Accuracy on measured tasks was 81% side-by-side and 94% unified, so there is no ceiling effect.
- **Time cap: 55 s**, 3 times the 16.7 s median of correct answers over all 5 pilots, rounded up to 5 s.
- **Practice count: 3.** The learning-curve rule (the first position after which the median curve stays within 1.2 times the typical time for the next 2 tasks, between 2 and 6) pointed to 6 on this noisy, mixed-version curve. 3 practice tasks were kept to limit session length; the counterbalanced design spreads any remaining learning evenly over both layouts. This is reported as a deviation.

Only data of study version 3.0 is analysed (`study_version` in `analysis/settings.json`).

## Analysis

Cleaning rules, fixed before data collection (`analysis/settings.json`):

| Rule | Effect |
| --- | --- |
| Participant did not complete all 16 measured tasks | Participant excluded |
| Careless responding: the same answer on all 16 tasks, or a median time below 3 s | Participant excluded (rule added on 11 Dec, before the main data collection, after a pilot run answered Yes to every task in about 1.5 s) |
| Time below 1 s | Accidental click: task removed from accuracy and time |
| Tab hidden, or window out of focus for more than 2 s, during the task | Task removed from time, kept for accuracy |
| Time above 55 s | Task removed from time, kept for accuracy |
| Wrong answer | Task removed from the primary time analysis; kept in the sensitivity analysis of time |

Per participant and layout the script computes accuracy (%) and the median response time (s) of valid correct answers, then compares the layouts with paired t-tests (two-sided, α = 0.05), with the Wilcoxon signed-rank test as a check. Tests per track are exploratory.

**Sensitivity analysis added after data collection (15 and 16 Dec).** Two sessions are unreliable in ways the fixed rules do not catch:

- **P-JWWJDB (Firefox): timing failed in part 2.** 7 of the 8 side-by-side times were under 1 s, although the `started_at` times show that most of the tasks were 10–80 s apart. In addition, the second side-by-side task has an earlier `started_at` than the first, which no other session shows. The cause is unknown. Under the rules above, those 7 tasks count as accidental clicks, so this participant's side-by-side accuracy (0%) rests on a single task.
- **P-RKXQVY (Safari): guessing in part 1.** The last 4 side-by-side tasks took 0.8–1.3 s each and started about 1 s apart; in part 2 (unified), every task took 12.7–14.8 s. Only one of the 4 fell under the 1 s rule, so the other 3 stay in, and they give this participant the lowest side-by-side median time (5.5 s).

The main tests keep both participants, as the fixed rules require. `results/table3b-tests-sensitivity.csv` repeats the tests without the participants listed under `sensitivity_exclude` in `analysis/settings.json`, with the reason for each. Without them, the accuracy difference shrinks from −9 pp to −2 pp [−11, 8] (p = 0.709), and the time difference changes from −0.2 s to +0.4 s [−3.0, 3.8] (p = 0.792).

**Participants without time data.** P-5AXURH (Safari) and P-YPYBFD (Chrome) lost window focus once on every one of their 16 tasks, usually for 3–10 s, so every task counts as interrupted and is removed from the time analysis. The focus tracking works as intended in the other sessions, so this is most likely how these two worked (for example with another window open), not a recording fault. Their accuracy is kept. Together with P-JWWJDB, who has no valid correct side-by-side time, this is why H2 has 14 pairs instead of 17.

| File | Content |
| --- | --- |
| `results/table1-sample.csv` | Participants per track and group, experience, preferences, role, age group and gender |
| `results/table2-results.csv` | Accuracy and response time per track and layout: five-number summary, mean, SD and 95% CI of the mean |
| `results/table3-tests.csv` | Paired t-tests (side-by-side minus unified) with 95% CI of the difference, Cohen's d_z, Shapiro-Wilk p of the differences, and Wilcoxon signed-rank |
| `results/table3b-tests-sensitivity.csv` | The same tests without the participants in `sensitivity_exclude` |
| `results/accuracy-by-truth.csv` | Detection of unintended changes vs acceptance of correct changes |
| `results/exclusions.csv` | Tasks removed by each rule, per layout |
| `results/per-participant.csv` | The paired values the tests use |
| `results/pilot-summary.txt` | Pilot learning curve, practice count and time cap |
| `analysis/figures/fig0-design.png` | Design |
| `analysis/figures/fig1-accuracy.png` | Accuracy per participant and layout |
| `analysis/figures/fig2-response-time.png` | Median response time per participant and layout |
| `analysis/figures/fig3-speed-accuracy.png` | Accuracy against time |
| `analysis/figures/fig4-pilot-learning-curve.png` | Pilot learning curve |

Results are rounded to the precision they can support: times in seconds with 1 decimal, accuracy in % with no decimals, test statistics and effect sizes with 2 decimals, p-values with 3 decimals.

## Data dictionary

`data/main/study_data.csv` and the pilot files hold one row per task (3 practice and 16 measured tasks per participant).

| Column | Meaning |
| --- | --- |
| `study_version`, `pilot` | Version of the tasks (3.0 for the main study) and 1 for pilot sessions |
| `participant_id`, `track`, `group`, `group_source`, `seed` | Anonymous id, track, Latin-square group, how the group was set (`server` = the results script or server.py, `url`, or `random`), and the seed of the task order |
| `phase`, `block`, `position_in_block`, `overall_position` | `practice` (block 0) or `measured` (block 1 or 2) and position |
| `scenario_id`, `scenario_set`, `layout` | What was shown and how |
| `truth`, `unintended_kind`, `unintended_position`, `diff_areas` | Ground truth: `correct` or `incorrect`, kind of unintended change (`value`, `condition`, `removed`, `added`, or `none`), its place (`inline`, `adjacent`, `top`, `bottom`), and the number of highlighted areas |
| `answer`, `correct` | `yes`/`no`, and 1 if it matches the ground truth |
| `time_ms` | Response time in milliseconds |
| `interrupted`, `blur_count`, `unfocused_ms` | `interrupted` is 1 if the tab was hidden or the window was out of focus for more than 2 s in total during the task; the number of focus losses and their total duration are logged too |
| `started_at` | When the task was shown (UTC) |
| `can_read_code` … `device` | Background answers: programming years, diff-tool familiarity (1–5), role, age group, gender, device; age group and gender allow "prefer not to say" and are only used to describe the sample |
| `window_width`, `window_height`, `user_agent` | Screen and browser |
| `preferred_layout`, `comments` | Closing questions |

## Environment

**Browsers recorded in `user_agent`** (22 participants; the 17 analysed in brackets):

| Browser | Participants |
| --- | --- |
| Chrome on macOS | 9 (7) |
| Safari on macOS | 9 (7) |
| Firefox on macOS | 2 (1) |
| Chrome on Windows | 2 (2) |

Of the 17 analysed, 15 used a laptop screen and 2 an external monitor; window widths ranged from 1363 to 1800 px.

**Analysis:** the results in this repository were produced with Python 3.9.6, pandas 2.3.3, scipy 1.13.1 and matplotlib 3.9.4. The scripts were also tested with Python 3.13, pandas 3.0.5, scipy 1.18.1 and matplotlib 3.11.2.
