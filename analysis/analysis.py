"""Analysis for Assignment 2: unified vs side-by-side diff.

Usage (from the project root):
    python3 analysis/analysis.py                 # reads data/main/*.csv
    python3 analysis/analysis.py --data some/dir  # another folder of CSV files

Outputs go to results/ (tables as CSV) and analysis/figures/ (PNG).
Every rule used here is described in README.md and was fixed before data collection.
"""
import argparse
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYOUTS = ["unified", "side-by-side"]
LAYOUT_LABEL = {"unified": "Unified", "side-by-side": "Side-by-side"}
TRACKS = ["code", "text"]


# ---------------------------------------------------------------- formatting
# Precision rules (see README): times in s with 1 decimal, accuracy in % with 0 decimals,
# test statistics and effect sizes with 2 decimals, p-values with 3 decimals.
def _nz(text):
    # avoid printing "-0" or "-0.0" for values that round to zero
    return text[1:] if text.startswith("-") and float(text) == 0 else text


def f_s(x):
    return "" if pd.isna(x) else _nz(f"{x:.1f}")


def f_pct(x):
    return "" if pd.isna(x) else _nz(f"{x:.0f}")


def f_2(x):
    return "" if pd.isna(x) else f"{x:.2f}"


def f_p(p):
    if pd.isna(p):
        return ""
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def mean_ci(values, conf=0.95):
    v = pd.Series(values).dropna().to_numpy(dtype=float)
    n = len(v)
    if n < 2:
        return (v.mean() if n else np.nan), np.nan, np.nan
    m = v.mean()
    half = stats.t.ppf(0.5 + conf / 2, n - 1) * v.std(ddof=1) / np.sqrt(n)
    return m, m - half, m + half


# ---------------------------------------------------------------- loading and cleaning
def load(data_dir, study_version):
    files = sorted(glob.glob(os.path.join(data_dir, "*.csv")))
    if not files:
        sys.exit(f"No CSV files found in {data_dir}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df = df.drop_duplicates(subset=["participant_id", "phase", "overall_position"])
    df = df[df["study_version"].astype(str) == str(study_version)]  # older versions used other tasks
    df = df[(df["pilot"] == 0) & (df["phase"] == "measured")].copy()
    df["time_s"] = df["time_ms"] / 1000.0
    return df, len(files)


def clean(df, settings):
    """Applies the cleaning rules and returns (tasks, exclusion counts, excluded participants)."""
    counts = df.groupby("participant_id").size()
    incomplete = counts[counts != 16].index.tolist()
    # careless responding: the same answer on all 16 tasks, or a median time below careless_median_s
    per = df.groupby("participant_id").agg(answers=("answer", "nunique"), median_s=("time_s", "median"))
    careless = per[(per["answers"] == 1) | (per["median_s"] < settings["careless_median_s"])].index.tolist()
    incomplete = sorted(set(incomplete) | set(careless))
    df = df[~df["participant_id"].isin(incomplete)].copy()

    df["too_fast"] = df["time_s"] < settings["min_time_s"]
    df["over_cap"] = df["time_s"] > settings["time_cap_s"]
    df["was_interrupted"] = df["interrupted"] == 1
    df["wrong"] = df["correct"] == 0

    # accuracy uses every task except accidental clicks
    df["use_accuracy"] = ~df["too_fast"]
    # time (all answers) drops accidental clicks, interruptions and over-cap times
    df["use_time_all"] = ~(df["too_fast"] | df["over_cap"] | df["was_interrupted"])
    # primary time analysis additionally keeps only correct answers
    df["use_time"] = df["use_time_all"] & ~df["wrong"]

    rules = [
        ("Time below minimum (accidental click): removed from accuracy and time", "too_fast"),
        ("Tab switch or window blur: removed from time", "was_interrupted"),
        ("Time above cap: removed from time", "over_cap"),
        ("Wrong answer: removed from primary time analysis", "wrong"),
    ]
    rows = []
    for label, col in rules:
        row = {"rule": label}
        for lay in LAYOUTS:
            row[f"tasks_{lay}"] = int(df.loc[df["layout"] == lay, col].sum())
        rows.append(row)
    excl = pd.DataFrame(rows)
    return df, excl, incomplete


def per_participant(df):
    out = []
    for (pid, track, lay), g in df.groupby(["participant_id", "track", "layout"]):
        acc = g[g["use_accuracy"]]
        out.append({
            "participant_id": pid,
            "track": track,
            "layout": lay,
            "accuracy_pct": 100.0 * acc["correct"].mean() if len(acc) else np.nan,
            "hit_rate_pct": 100.0 * acc.loc[acc["truth"] == "incorrect", "correct"].mean(),
            "correct_rejection_pct": 100.0 * acc.loc[acc["truth"] == "correct", "correct"].mean(),
            "median_time_s": g.loc[g["use_time"], "time_s"].median(),
            "median_time_all_s": g.loc[g["use_time_all"], "time_s"].median(),
            "n_time_tasks": int(g["use_time"].sum()),
        })
    return pd.DataFrame(out)


# ---------------------------------------------------------------- tables
def counts(s, col, levels):
    """Number of participants per level of a background question (blank if not asked)."""
    if col not in s.columns:
        return {f"{col}_{lv}": "" for lv in levels}
    return {f"{col}_{lv}": int((s[col].astype(str) == lv).sum()) for lv in levels}


def table_sample(df):
    p = df.drop_duplicates("participant_id")
    rows = []
    for scope in TRACKS + ["all"]:
        s = p if scope == "all" else p[p["track"] == scope]
        rows.append({
            "track": scope,
            "participants": len(s),
            **{f"group_{g}": int((s["group"] == g).sum()) for g in [1, 2, 3, 4]},
            "programming_years_mode": s["programming_years"].mode().iloc[0] if len(s) else "",
            "diff_familiarity_median_1to5": s["diff_familiarity"].median() if len(s) else np.nan,
            "prefers_unified": int((s["preferred_layout"] == "unified").sum()),
            "prefers_side_by_side": int((s["preferred_layout"] == "side-by-side").sum()),
            "no_preference": int((s["preferred_layout"] == "none").sum()),
            **counts(s, "role", ["bachelor", "master", "phd", "professional", "other"]),
            **counts(s, "age_group", ["<20", "20-24", "25-29", "30-39", "40-49", "50+", "prefer_not"]),
            **counts(s, "gender", ["woman", "man", "nonbinary", "self", "prefer_not"]),
        })
    return pd.DataFrame(rows)


def table_results(pp):
    """Five-number summary plus mean, SD and 95% CI of the per-participant values,
    for each track, layout and measure (accuracy in %, median correct time in s)."""
    measures = [("Accuracy (%)", "accuracy_pct", f_pct), ("Time, correct answers (s)", "median_time_s", f_s)]
    rows = []
    for scope in TRACKS + ["all"]:
        s = pp if scope == "all" else pp[pp["track"] == scope]
        for label, col, fmt in measures:
            for lay in LAYOUTS:
                x = s.loc[s["layout"] == lay, col].dropna()
                m, lo, hi = mean_ci(x)
                rows.append({
                    "track": scope, "measure": label, "layout": LAYOUT_LABEL[lay], "n": len(x),
                    "min": fmt(x.min()), "q1": fmt(x.quantile(0.25)), "median": fmt(x.median()),
                    "q3": fmt(x.quantile(0.75)), "max": fmt(x.max()),
                    "mean": fmt(m), "sd": fmt(x.std(ddof=1)), "mean_95ci": f"[{fmt(lo)}, {fmt(hi)}]",
                })
    return pd.DataFrame(rows)


def paired_tests(pp, alpha):
    """Paired comparisons, difference = side-by-side minus unified."""
    measures = [
        ("H1 accuracy", "accuracy_pct", "percentage points", f_pct),
        ("H2 time (correct answers)", "median_time_s", "s", f_s),
        ("Sensitivity: time (all answers)", "median_time_all_s", "s", f_s),
    ]
    rows = []
    for scope in ["all"] + TRACKS:
        s = pp if scope == "all" else pp[pp["track"] == scope]
        wide = s.pivot(index="participant_id", columns="layout")
        for name, col, unit, fmt in measures:
            pair = wide[col].dropna()
            if len(pair) < 3:
                continue
            u, sbs = pair["unified"].to_numpy(), pair["side-by-side"].to_numpy()
            d = sbs - u
            m, lo, hi = mean_ci(d)
            sd = d.std(ddof=1)
            t_res = stats.ttest_rel(sbs, u)
            dz = m / sd if sd > 0 else np.nan
            shapiro_p = stats.shapiro(d).pvalue if len(d) >= 3 and np.ptp(d) > 0 else np.nan
            try:
                w = stats.wilcoxon(sbs, u)
                w_stat, w_p = w.statistic, w.pvalue
            except ValueError:  # all differences zero
                w_stat, w_p = np.nan, np.nan
            rows.append({
                "scope": scope if scope != "all" else "both tracks",
                "analysis": name + (" (exploratory)" if scope != "all" else ""),
                "n_pairs": len(d),
                "unit": unit,
                "mean_unified": fmt(u.mean()),
                "mean_side_by_side": fmt(sbs.mean()),
                "mean_difference_sbs_minus_unified": fmt(m),
                "difference_95ci": f"[{fmt(lo)}, {fmt(hi)}]",
                "t": f_2(t_res.statistic),
                "df": len(d) - 1,
                "p_t_test": f_p(t_res.pvalue),
                "cohens_dz": f_2(dz),
                "shapiro_p_differences": f_p(shapiro_p),
                "wilcoxon_W": f_2(w_stat),
                "p_wilcoxon": f_p(w_p),
                "reject_H0_at_alpha": "yes" if t_res.pvalue < alpha else "no",
            })
    return pd.DataFrame(rows)


def accuracy_by_truth(pp):
    rows = []
    for scope in TRACKS + ["all"]:
        s = pp if scope == "all" else pp[pp["track"] == scope]
        for lay in LAYOUTS:
            x = s[s["layout"] == lay]
            hm, hl, hh = mean_ci(x["hit_rate_pct"])
            cm, cl, ch = mean_ci(x["correct_rejection_pct"])
            rows.append({
                "track": scope, "layout": LAYOUT_LABEL[lay],
                "unintended_change_detected_pct": f_pct(hm), "detected_95ci": f"[{f_pct(hl)}, {f_pct(hh)}]",
                "clean_change_accepted_pct": f_pct(cm), "accepted_95ci": f"[{f_pct(cl)}, {f_pct(ch)}]",
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- figures
COLORS = {"unified": "#2f6db3", "side-by-side": "#d17a22"}


def fig_accuracy(pp, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    for ax, track in zip(axes, TRACKS):
        s = pp[pp["track"] == track].pivot(index="participant_id", columns="layout", values="accuracy_pct")
        for _, r in s.iterrows():
            ax.plot([0, 1], [r.get("unified"), r.get("side-by-side")], color="#b0b7bf", lw=1, alpha=0.6, zorder=1)
        for i, lay in enumerate(LAYOUTS):
            ax.scatter(np.full(len(s), i), s[lay], color=COLORS[lay], s=28, zorder=2)
            m, lo, hi = mean_ci(s[lay])
            ax.errorbar(i + 0.18, m, yerr=[[m - lo], [hi - m]], fmt="D", color="black", capsize=4, ms=5, zorder=3)
        ax.set_xticks([0, 1], [LAYOUT_LABEL[x] for x in LAYOUTS])
        ax.set_xlim(-0.4, 1.5)
        ax.set_title(f"{track.capitalize()} track (n = {len(s)})")
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("Accuracy per participant (%)")
    axes[0].set_ylim(0, 105)
    fig.suptitle("Accuracy by layout; lines join each participant, diamonds show mean with 95% CI", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_time(pp, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    for ax, track in zip(axes, TRACKS):
        s = pp[pp["track"] == track]
        data = [s.loc[s["layout"] == lay, "median_time_s"].dropna() for lay in LAYOUTS]
        bp = ax.boxplot(data, widths=0.5, patch_artist=True, medianprops={"color": "black"})
        for patch, lay in zip(bp["boxes"], LAYOUTS):
            patch.set_facecolor(COLORS[lay])
            patch.set_alpha(0.35)
        for i, d in enumerate(data):
            ax.scatter(np.full(len(d), i + 1) + np.random.default_rng(i).uniform(-0.08, 0.08, len(d)), d, s=14, color=COLORS[LAYOUTS[i]], zorder=3)
        ax.set_xticks([1, 2], [LAYOUT_LABEL[x] for x in LAYOUTS])
        ax.set_title(f"{track.capitalize()} track")
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("Median response time per participant (s)\ncorrect answers only")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_tradeoff(pp, path):
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    markers = {"code": "o", "text": "s"}
    for track in TRACKS:
        for lay in LAYOUTS:
            s = pp[(pp["track"] == track) & (pp["layout"] == lay)]
            ax.scatter(s["median_time_s"], s["accuracy_pct"], color=COLORS[lay], marker=markers[track],
                       alpha=0.75, label=f"{LAYOUT_LABEL[lay]}, {track} track")
    ax.set_xlabel("Median response time per participant (s)")
    ax.set_ylabel("Accuracy per participant (%)")
    ax.set_ylim(0, 105)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "main"))
    ap.add_argument("--results", default=os.path.join(ROOT, "results"))
    ap.add_argument("--figures", default=os.path.join(ROOT, "analysis", "figures"))
    args = ap.parse_args()

    with open(os.path.join(ROOT, "analysis", "settings.json")) as fh:
        settings = json.load(fh)
    os.makedirs(args.results, exist_ok=True)
    os.makedirs(args.figures, exist_ok=True)

    raw, n_files = load(args.data, settings["study_version"])
    df, excl, incomplete = clean(raw, settings)
    pp = per_participant(df)
    # sensitivity analysis: the same tests without participants whose data looks unreliable (decided after collection)
    sens_ids = [k for k in settings.get("sensitivity_exclude", {}) if not k.startswith("_")]

    outputs = {
        "table1-sample.csv": table_sample(df),
        "table2-results.csv": table_results(pp),
        "table3-tests.csv": paired_tests(pp, settings["alpha"]),
        "table3b-tests-sensitivity.csv": paired_tests(pp[~pp["participant_id"].isin(sens_ids)], settings["alpha"]),
        "exclusions.csv": excl,
        "accuracy-by-truth.csv": accuracy_by_truth(pp),
        "per-participant.csv": pp.round(3),
    }
    for name, table in outputs.items():
        table.to_csv(os.path.join(args.results, name), index=False)

    fig_accuracy(pp, os.path.join(args.figures, "fig1-accuracy.png"))
    fig_time(pp, os.path.join(args.figures, "fig2-response-time.png"))
    fig_tradeoff(pp, os.path.join(args.figures, "fig3-speed-accuracy.png"))

    print(f"Read {n_files} file(s): {raw['participant_id'].nunique()} participants, {len(raw)} measured tasks.")
    print(f"Excluded {len(incomplete)} incomplete or careless participant(s): {', '.join(incomplete) or 'none'}.")
    print(f"Time cap {settings['time_cap_s']} s, minimum time {settings['min_time_s']} s.\n")
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(outputs["table2-results.csv"].to_string(index=False))
        print()
        cols = ["scope", "analysis", "n_pairs", "mean_difference_sbs_minus_unified", "difference_95ci", "t", "df", "p_t_test", "cohens_dz", "p_wilcoxon"]
        print(outputs["table3-tests.csv"][cols].to_string(index=False))
        print(f"\nSensitivity: without {', '.join(sens_ids) or 'nobody'} (see settings.json)")
        print(outputs["table3b-tests-sensitivity.csv"][cols].to_string(index=False))
    print(f"\nTables written to {args.results}, figures to {args.figures}.")


if __name__ == "__main__":
    main()
