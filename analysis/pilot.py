"""Pilot analysis: justifies the number of practice tasks and the response-time cap.

Run the app with ?pilot=1 (6 practice tasks before the 16 measured ones), put the
pilot CSV files in data/pilot/, then run from the project root:

    python3 analysis/pilot.py

Rule for the practice count (fixed before the pilot):
  1. Divide every response time by that participant's median time on the measured tasks,
     so fast and slow participants are comparable (1.0 = their typical speed).
  2. Take the median of these relative times across participants at each position.
  3. N = the first position after which the next 2 positions both stay at or below 1.2
     (within 20% of typical speed), with a minimum of 2 and a maximum of 6.

Rule for the time cap: 3 x the median time of correct measured answers in the pilot,
rounded up to the next 5 s.
"""
import argparse
import glob
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THRESHOLD = 1.2
LOOKAHEAD = 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "pilot"))
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.data, "*.csv")))
    if not files:
        sys.exit(f"No pilot CSV files found in {args.data}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df = df.drop_duplicates(subset=["participant_id", "phase", "overall_position"])  # same rows saved twice
    with open(os.path.join(ROOT, "analysis", "settings.json")) as fh:
        versions = [str(v) for v in json.load(fh)["pilot_study_versions"]]
    # 2.0 had the same 9-rule format as the final 3.0 tasks; 1.0 (4-rule tasks) is left out
    df = df[df["study_version"].astype(str).isin(versions)]
    df["time_s"] = df["time_ms"] / 1000.0
    df = df[df["interrupted"] == 0]

    typical = df[df["phase"] == "measured"].groupby("participant_id")["time_s"].median()
    df["relative_time"] = df["time_s"] / df["participant_id"].map(typical)
    curve = df.groupby("overall_position")["relative_time"].median()

    positions = list(curve.index)
    n = None
    for p in positions:
        nxt = [q for q in positions if p < q <= p + LOOKAHEAD]
        if len(nxt) == LOOKAHEAD and all(curve[q] <= THRESHOLD for q in nxt):
            n = p
            break
    if n is None:
        n = 6
    n_even = min(6, max(2, n))

    correct_measured = df[(df["phase"] == "measured") & (df["correct"] == 1)]["time_s"]
    cap = 5 * math.ceil(3 * correct_measured.median() / 5)

    os.makedirs(os.path.join(ROOT, "analysis", "figures"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4))
    for pid, g in df.groupby("participant_id"):
        g = g.sort_values("overall_position")
        ax.plot(g["overall_position"], g["relative_time"], color="#b0b7bf", lw=1, marker="o", ms=3)
    ax.plot(curve.index, curve.values, color="#2f6db3", lw=2.5, marker="o", label="Median across pilot participants")
    ax.axhline(THRESHOLD, color="#d17a22", ls="--", lw=1, label=f"{THRESHOLD:.1f} x typical time")
    practice_n = int(df.loc[df["phase"] == "practice", "overall_position"].max() or 0)
    ax.axvspan(0.5, practice_n + 0.5, color="#eeeeee", zorder=0, label="Practice tasks in the pilot")
    ax.axvline(n_even + 0.5, color="black", lw=1)
    ax.text(n_even + 0.6, ax.get_ylim()[1] * 0.95, f"chosen practice count = {n_even}", va="top", fontsize=9)
    ax.set_xlabel("Task position in the session")
    ax.set_ylabel("Response time relative to the\nparticipant's typical time (x)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "analysis", "figures", "fig4-pilot-learning-curve.png"), dpi=200)

    acc = df[df["phase"] == "measured"].groupby("layout")["correct"].mean() * 100
    lines = [
        f"Pilot participants: {df['participant_id'].nunique()} ({', '.join(sorted(df['track'].unique()))})",
        "Median relative time per position: " + ", ".join(f"{p}: {v:.2f}" for p, v in curve.items()),
        f"Times level off after position {n}; practice count set to {n_even} (between 2 and 6).",
        f"Median time of correct measured answers: {correct_measured.median():.1f} s; time cap = {cap} s.",
        "Pilot accuracy by layout (%): " + ", ".join(f"{k} {v:.0f}" for k, v in acc.items()),
        "If accuracy is near 100% in both layouts, make the unintended changes subtler (ceiling effect).",
        f"Next: set PRACTICE_COUNT = {n_even} in app/config.js and time_cap_s = {cap} in analysis/settings.json.",
    ]
    with open(os.path.join(ROOT, "results", "pilot-summary.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
