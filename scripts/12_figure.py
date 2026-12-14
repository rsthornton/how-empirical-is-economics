# /// script
# dependencies = ["matplotlib"]
# ///
"""The headline figure. Run with: uv run scripts/12_figure.py

Lines: empirical share of research articles (essays left out), corrected for title-only labels, 5-year centred mean.
Points: Hamermesh's hand counts (AER, JPE, QJE) and Angrist et al.'s published unweighted levels.
Out: results/figure_headline.png, results/figure_headline.svg
"""
import csv, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from lib import RESULTS

BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
HAMERMESH = {1963: 47.5, 1973: 41.0, 1983: 37.5, 1993: 60.5, 2003: 59.5, 2011: 72.0, 2024: 70.5}
ANGRIST = [(1980, 1995, 50.0), (2013, 2015, 61.0)]  # "about 50 percent from 1980 to 1995 ... a little over 60 percent"


def series(name, start, col="corrected_empirical_headline", end=2024):
    rows = [r for r in csv.DictReader(open(RESULTS / "corrected_by_year_v4.csv")) if r["series"] == name]
    pts = {int(r["bucket"]): (float(r[col]) * 100, int(r["n"])) for r in rows
           if r.get(col) not in (None, "", "nan") and int(r["bucket"]) <= end}
    xs, ys = [], []
    for y in sorted(pts):
        if y < start or y > min(end, 2024): continue
        win = [pts[k] for k in range(y - 2, y + 3) if k in pts]
        n = sum(w[1] for w in win)
        xs.append(y); ys.append(sum(v * m for v, m in win) / n)
    return xs, ys


def main():
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(INK2)
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    x, y = series("core8", 1950)
    ax.plot(x, y, color=ORANGE, linewidth=2, solid_capstyle="round")
    band = False
    for name, color, start in (("core8", ORANGE, 1950), ("panel", BLUE, 1982)):
        try:
            cx, cy = series(name, start, "calibrated_empirical_headline", end=1989)
        except KeyError:
            continue
        bx, by = series(name, start, end=1989)
        ax.fill_between(bx, by, cy, color=color, alpha=0.18, linewidth=0); band = True
    if band:
        ax.fill_between([], [], [], color=INK2, alpha=0.25, label="Before 1990: range to labels calibrated to a stronger model")
    ax.text(1957, y[7] + 4, "Eight core journals", color=INK, fontsize=8.5, ha="center", va="bottom")
    x, y = series("panel", 1982)
    ax.plot(x, y, color=BLUE, linewidth=2, solid_capstyle="round")
    ax.text(x[-1] + 1, y[-1], "67-journal panel", color=INK, fontsize=8.5, ha="left", va="center")
    hx, hy = zip(*HAMERMESH.items())
    ax.scatter(hx, hy, s=34, facecolor="white", edgecolor=INK, linewidth=1.3, zorder=3, label="Hamermesh, hand counts (AER, JPE, QJE)")
    for a, b, v in ANGRIST:
        ax.plot([a, b], [v, v], color=INK2, linewidth=3, solid_capstyle="butt", alpha=0.7)
    ax.plot([], [], color=INK2, linewidth=3, alpha=0.7, label="Angrist et al. 2017, unweighted level as stated")
    ax.set_xlim(1948, 2032); ax.set_ylim(0, 100)
    ax.set_ylabel("Empirical share of research articles (%)", color=INK, fontsize=9)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.set_title("How empirical is published economics? 1950 to 2024", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK)
    fig.text(0.01, 0.01, "Essays and non-research items left out. Labels by Claude Haiku 5.5 from title and abstract, corrected for works "
             "without an abstract; 5-year centred mean.\nShading before 1990: how far labels calibrated to Claude Opus 5.5 move the series. Before 1990 both sit below Hamermesh's counts (METHODS).",
             fontsize=6.8, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    for ext in ("png", "svg"): fig.savefig(RESULTS / f"figure_headline.{ext}")
    print("wrote", RESULTS / "figure_headline.png")


if __name__ == "__main__":
    main()
