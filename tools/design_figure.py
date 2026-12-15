"""Draws the design figure for the report (Field & Hole style): analysis/figures/fig0-design.png.

Usage: python3 tools/design_figure.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

UNI, SBS = "#4C72B0", "#DD8452"
GROUPS = [  # (first set, first layout, second set, second layout)
    ("A", "Unified", "B", "Side-by-side"),
    ("A", "Side-by-side", "B", "Unified"),
    ("B", "Unified", "A", "Side-by-side"),
    ("B", "Side-by-side", "A", "Unified"),
]


def box(ax, x, y, w, h, text, color, text_color="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=color, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=text_color, fontsize=9)


fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(-0.4, 6.2)
ax.axis("off")

box(ax, 0.0, 2.3, 1.5, 1.4, "Participants\n(volunteers)", "#555555")
ax.text(1.75, 3.0, "can read\ncode?", ha="left", va="center", fontsize=8.5, color="#333333")
for track, y in [("Code track\n(yes)", 4.5), ("Text track\n(no)", 1.5)]:
    box(ax, 2.9, y - 0.5, 1.4, 1.0, track, "#888888")
    ax.annotate("", xy=(2.9, y), xytext=(1.5, 3.0), arrowprops=dict(arrowstyle="->", color="#666666"))
    for i, (s1, l1, s2, l2) in enumerate(GROUPS):
        gy = y + 0.55 - i * 0.37
        ax.annotate("", xy=(5.0, gy + 0.13), xytext=(4.3, y), arrowprops=dict(arrowstyle="->", color="#999999", lw=0.8))
        box(ax, 5.0, gy, 1.2, 0.28, f"G{i + 1}: practice", "#BBBBBB", "black")
        box(ax, 6.3, gy, 1.65, 0.28, f"Set {s1}: {l1}", UNI if l1 == "Unified" else SBS)
        box(ax, 8.05, gy, 1.65, 0.28, f"Set {s2}: {l2}", UNI if l2 == "Unified" else SBS)

ax.text(5.6, 6.0, "3 tasks,\nfeedback", ha="center", va="center", fontsize=8)
ax.text(7.125, 6.0, "Block 1: 8 tasks", ha="center", va="center", fontsize=8.5)
ax.text(8.875, 6.0, "Block 2: 8 tasks", ha="center", va="center", fontsize=8.5)
ax.text(0.0, -0.25, "Within-subjects (repeated measures): every participant sees both layouts. Layout order and scenario set "
        "are counterbalanced (4-group Latin square per track);\ntask order within a block is random.",
        ha="left", va="center", fontsize=8, color="#333333")

out = os.path.join(os.path.dirname(__file__), "..", "analysis", "figures", "fig0-design.png")
fig.savefig(out, dpi=200, bbox_inches="tight")
print("Wrote", os.path.normpath(out))
