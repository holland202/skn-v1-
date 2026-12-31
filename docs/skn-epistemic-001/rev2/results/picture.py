"""The picture of the 14 answers, read from report.txt.   python3 picture.py      -> answers.png. Requires matplotlib."""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
BACK, INK, SOFT, GRID, BAND, LINE = "#191919", "#efefef", "#9c9c9c", "#383838", "#2b2b2b", "#338ced"
WORDS = {"Q1": ("Believe the best claim, instead of starting from nothing", "12% chance of a faulty reading and a changing world"),
         "Q2": ("Go to the best claim and measure, instead of believing it", "3% chance of a faulty reading"),
         "Q3": ("Go to a random teammate, not to the best claim", "3% chance of a faulty reading, it measures there either way"),
         "Q4": ("Go to a random teammate, not to the best claim", "changing world, it measures there either way"),
         "Q5": ("Try a second place if the claim doesn't fit, instead of just one", "3% chance of a faulty reading"),
         "Q6": ("Try a second place if the claim doesn't fit, instead of always", "3% chance of a faulty reading"),
         "Q7": ("Try a second place if the claim doesn't fit, instead of just one", "changing world")}
SAY = {"BETTER": "better", "WORSE": "worse", "UNDECIDED": "undecided", "NO RELEVANT DIFFERENCE": "no relevant difference"}


def main():
    rows = re.findall(r"^(Q\d) (FIRST|TEAM) +\w+ +\w+ - \w+ +([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\] ([A-Z ]+?) \|", (HERE / "report.txt").read_text(), re.M)
    assert len(rows) == 14
    plt.rcParams.update({"figure.facecolor": BACK, "axes.facecolor": BACK, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "axes.edgecolor": GRID, "font.size": 11})
    fig, ax = plt.subplots(figsize=(13, 8.2)); ax.axvspan(-0.005, 0.005, color=BAND, zorder=0); ax.axvline(0, color=SOFT, lw=1, zorder=1)
    for q, m, mean, low, high, word in rows:
        y = -(int(q[1]) - 1) * 1.25 - (0.42 if m == "TEAM" else 0); mean, low, high = map(float, (mean, low, high)); first = m == "FIRST"
        ax.plot([low, high], [y, y], color=LINE, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(mean, y, "o", ms=9, mfc=LINE if first else BACK, mec=LINE, mew=2, zorder=3, label=("the newcomer's first ten steps" if first else "the whole team, steps 21 to 200") if q == "Q1" else None)
        ax.text(0.0610, y, f"{mean:+.4f}", va="center", ha="right", fontsize=10.5); ax.text(0.0625, y, SAY[word], va="center", fontsize=10.5, color=INK if word in ("BETTER", "WORSE") else SOFT)
        if first: ax.text(-0.0400, y - 0.09, WORDS[q][0], va="center", ha="right", fontsize=11); ax.text(-0.0400, y - 0.42, WORDS[q][1], va="center", ha="right", fontsize=9.5, color=SOFT)
        print(q, m, f"{mean:+.4f}", word)
    ax.set_xlim(-0.038, 0.0535); ax.set_ylim(-8.25, 0.75); ax.set_yticks([]); ax.set_xticks([-0.03, -0.02, -0.01, 0, 0.01, 0.02, 0.03, 0.04, 0.05]); ax.tick_params(length=0); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
    ax.set_xlabel("difference in the true value of the places   (grey: too small to matter, fixed beforehand)")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.385, 0.945), ncol=2, frameon=False, labelcolor=INK, fontsize=10.5)
    fig.suptitle("Go where the best claim is, but look for yourself", x=0.02, y=0.985, ha="left", fontsize=15)
    fig.text(0.02, 0.012, "SKN-EPISTEMIC-001, version 2. Simulation, 4,000 worlds, lines are the intervals (at most 1 percent error for all 14 together). Best claim: the highest number on offer.", color=SOFT, fontsize=9.5)
    fig.subplots_adjust(left=0.40, right=0.795, top=0.90, bottom=0.105); fig.savefig(HERE / "answers.png", dpi=140)


if __name__ == "__main__": main()
