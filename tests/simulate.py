"""Writes SIMULATED participant files, only to test the analysis scripts.

Never mix these files with real data. Example (from the project root):
    python3 tests/simulate.py /tmp/sim/main 24
    python3 tests/simulate.py /tmp/sim/pilot 4 --pilot
    python3 analysis/analysis.py --data /tmp/sim/main --results /tmp/sim/results --figures /tmp/sim/figures
"""
import argparse
import csv
import os
import random

COLUMNS = [
    "study_version", "participant_id", "pilot", "track", "group", "group_source", "seed",
    "phase", "block", "position_in_block", "overall_position",
    "scenario_id", "scenario_set", "layout", "truth", "unintended_kind", "unintended_position", "diff_areas",
    "answer", "correct", "time_ms", "interrupted", "blur_count", "unfocused_ms", "started_at",
    "can_read_code", "programming_years", "diff_familiarity", "role", "age_group", "gender", "device",
    "window_width", "window_height", "user_agent", "preferred_layout", "comments",
]
GROUPS = {1: [("A", "unified"), ("B", "side-by-side")], 2: [("A", "side-by-side"), ("B", "unified")],
          3: [("B", "unified"), ("A", "side-by-side")], 4: [("B", "side-by-side"), ("A", "unified")]}
TRUTH = {f"S{i:02d}": ("correct" if i in (1, 6, 7, 8, 9, 14, 15, 16) else "incorrect") for i in range(1, 17)}
SET = {f"S{i:02d}": ("A" if i <= 8 else "B") for i in range(1, 17)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("n", type=int)
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = random.Random(1)
    practice_n = 6 if a.pilot else 2
    for k in range(a.n):
        pid = f"SIM{k:02d}"
        track = "code" if k % 2 == 0 else "text"
        group = (k // 2) % 4 + 1
        speed = rng.uniform(8, 20)
        skill = rng.uniform(0.7, 0.95)
        rows, pos = [], 0
        for i in range(practice_n):
            pos += 1
            lay = "unified" if i % 2 == 0 else "side-by-side"
            rows.append(dict(phase="practice", block=0, position_in_block=i + 1, overall_position=pos,
                             scenario_id=f"P{i + 1}", scenario_set="", layout=lay, truth="correct"))
        for b, (s, lay) in enumerate(GROUPS[group], start=1):
            ids = [x for x in SET if SET[x] == s]
            rng.shuffle(ids)
            for i, sid in enumerate(ids):
                pos += 1
                rows.append(dict(phase="measured", block=b, position_in_block=i + 1, overall_position=pos,
                                 scenario_id=sid, scenario_set=s, layout=lay, truth=TRUTH[sid]))
        for r in rows:
            learn = 1 + 1.5 * 0.5 ** (r["overall_position"] - 1)
            effect = 0.85 if r["layout"] == "side-by-side" else 1.0
            t = speed * learn * effect * rng.lognormvariate(0, 0.3)
            if rng.random() < 0.02:
                t *= 6  # occasional very long time
            p_ok = min(0.99, skill + (0.05 if r["layout"] == "side-by-side" else 0))
            ok = rng.random() < p_ok
            ans_yes = (r["truth"] == "correct") == ok
            r.update(study_version="3.0", participant_id=pid, pilot=int(a.pilot), track=track, group=group,
                     group_source="url", seed=1, unintended_kind="", unintended_position="", diff_areas=1,
                     answer="yes" if ans_yes else "no", correct=int(ok), time_ms=f"{t * 1000:.1f}",
                     interrupted=int(rng.random() < 0.02), blur_count=0, unfocused_ms=0, started_at="",
                     can_read_code="yes" if track == "code" else "no", programming_years="3-5" if track == "code" else "0",
                     diff_familiarity=rng.randint(1, 5), role="master", age_group=rng.choice(["20-24", "25-29"]), gender=rng.choice(["woman", "man"]), device="laptop", window_width=1440,
                     window_height=900, user_agent="simulated", preferred_layout=rng.choice(["unified", "side-by-side", "none"]),
                     comments="")
        name = f"exp02_{'pilot_' if a.pilot else ''}{pid}.csv"
        with open(os.path.join(a.out, name), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
    print(f"Wrote {a.n} simulated files to {a.out}")


if __name__ == "__main__":
    main()
