# /// script
# dependencies = ["matplotlib"]
# ///
"""The figure set, for print: vector PDF and 300 dpi PNG. Run with: uv run scripts/17_figures.py

  fig1_headline      empirical share, eight core journals and the 67-journal panel, with benchmarks
  fig2_composition   the mix of research styles: core journals 1900 to 2026, panel 1980 to 2026
  fig3_settings      the 1980s and 2020s under each judgement call
  fig4_benchmark     this study against Hamermesh's hand counts, under both schemes and both models
  fig5_journals      every journal, 1980s against 2020s

Captions are in README.md. Colours: the validated default categorical palette (dataviz skill), one colour per style.
"""
import csv, json, math, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from lib import DATA, RESULTS
from shares import compute, load

OUT = RESULTS / "figures"
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
STYLE_COL = {"theoretical": "#257de0", "empirical": "#f47230", "econometric": "#00b894", "essay": "#f2a600"}
CORE_COL, PANEL_COL = "#f47230", INK
HAM = {1963: 47.5, 1973: 41.0, 1983: 37.5, 1993: 60.5, 2003: 59.5, 2011: 72.0, 2024: 70.5}

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 8,
    "axes.labelsize": 8, "axes.titlesize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.dpi": 300, "figure.dpi": 150,
    "axes.spines.top": False, "axes.spines.right": False, "lines.solid_capstyle": "round",
})


def frame(ax, y=True):
    if y: ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    meta = {"pdf": {"CreationDate": None, "Producer": None}, "png": {"Software": None}}
    for ext in ("pdf", "png"):  # no timestamps, so a rebuild gives identical files
        fig.savefig(OUT / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03, metadata=meta[ext])
    plt.close(fig); print("wrote", OUT / f"{name}.pdf")


def smooth(rows, key, k=2, start=None, end=None):
    pts = {r["bucket"]: (key(r), r["n"]) for r in rows if not math.isnan(key(r))}
    xs, ys = [], []
    for y in sorted(pts):
        if (start and y < start) or (end and y > end): continue
        win = [pts[j] for j in range(y - k, y + k + 1) if j in pts]
        n = sum(w[1] for w in win); xs.append(y); ys.append(100 * sum(v * m for v, m in win) / n)
    return xs, ys


def panel_label(ax, s):
    ax.text(-0.08, 1.04, s, transform=ax.transAxes, fontsize=10, fontweight="bold", color=INK, va="bottom")


def fig1(D):
    fig, ax = plt.subplots(figsize=(7, 3.4)); frame(ax)
    emp = lambda r: r["empirical"]
    series = {}
    for name, start, col in (("core8", 1950, CORE_COL), ("panel", 1982, PANEL_COL)):
        base = compute(D, dict(journals=name), "year")
        cal = compute(D, dict(journals=name, model="opus-calibrated"), "year")
        x, y = smooth(base, emp, start=start, end=2024); series[name] = (x, y)
        cx, cy = smooth(cal, emp, start=start, end=1989)
        bx, by = smooth(base, emp, start=start, end=1989)
        ax.fill_between(bx, by, cy, color=col, alpha=0.13, linewidth=0)
        ax.plot(x, y, color=col, linewidth=1.8, zorder=3)
    x, y = series["panel"]; ax.text(x[-1] + 1.2, y[-1] - 2.5, "67-journal\npanel", color=PANEL_COL, fontsize=7.5, va="center", clip_on=False)
    x, y = series["core8"]; ax.text(x[-1] + 1.2, y[-1] + 3.5, "Eight core\njournals", color=CORE_COL, fontsize=7.5, va="center", clip_on=False, fontweight="bold")
    hx, hy = zip(*HAM.items())
    ax.scatter(hx, hy, s=26, facecolor=SURF, edgecolor=INK, linewidth=1.1, zorder=4, label="Hamermesh (2025), hand counts, AER, JPE, QJE")
    ax.plot([1980, 1995], [50, 50], color=INK2, linewidth=2.4, solid_capstyle="butt", alpha=0.55, zorder=2)
    ax.plot([2013, 2015], [61, 61], color=INK2, linewidth=2.4, solid_capstyle="butt", alpha=0.55, zorder=2)
    ax.plot([], [], color=INK2, linewidth=2.4, alpha=0.55, label="Angrist et al. (2017), unweighted level as stated")
    ax.fill_between([], [], [], color=CORE_COL, alpha=0.18, linewidth=0, label="Shaded, before 1990: shift if labels are calibrated to Claude Opus 5.5")
    ax.set_xlim(1949, 2025); ax.set_ylim(0, 100); ax.set_xticks(range(1950, 2021, 10))
    ax.set_ylabel("Empirical share of research articles (%)"); ax.set_xlabel("Year")
    ax.legend(frameon=False, loc="upper left", handlelength=1.6, borderaxespad=0.2)
    save(fig, "fig1_headline")


def fig2(D):
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.0), gridspec_kw=dict(width_ratios=[1.7, 1], wspace=0.08), sharey=True)
    order = ["descriptive", "empirical", "econometric", "theoretical", "verbal", "essay"]
    names = {"descriptive": "Descriptive", "empirical": "Empirical", "econometric": "Econometric", "theoretical": "Theoretical",
             "verbal": "Verbal theory", "essay": "Other prose"}
    col = dict(STYLE_COL, descriptive="#f9b48f", verbal="#9dc8f7", essay=STYLE_COL["essay"])
    part = {"descriptive": lambda m: m["_descriptive"], "empirical": lambda m: m["empirical"] - m["_descriptive"],
            "econometric": lambda m: m["econometric"], "theoretical": lambda m: m["theoretical"] - m["_verbal"],
            "verbal": lambda m: m["_verbal"], "essay": lambda m: m["essay"]}
    for ax, (name, start, lab) in zip(axes, (("core8", 1905, "a  Eight core journals"), ("panel", 1982, "b  67-journal panel"))):
        rows = compute(D, dict(journals=name, essays="kinds"), "year")
        xs = None; ys = []
        for st in order:
            x, y = smooth(rows, lambda r, st=st: part[st](r["mix"]), start=start, end=2024)
            xs = x; ys.append(y)
        ax.stackplot(xs, ys, colors=[col[s] for s in order], alpha=0.9, edgecolor=SURF, linewidth=1.0)
        ax.set_xlim(xs[0], xs[-1]); ax.set_ylim(0, 100)
        ax.set_title(lab, loc="left", color=INK, fontweight="bold", pad=4)
        ax.spines["left"].set_visible(name == "core8"); ax.set_xlabel("Year")
        if name == "core8":
            ax.set_ylabel("Share of research articles (%)")
            ax.set_xticks(range(1910, 2021, 20))
            where = {"descriptive": 1925, "essay": 1925, "verbal": 1925, "theoretical": 1990, "empirical": 1985, "econometric": 1996}
            for st, at in where.items():  # each label where its band is wide
                i = xs.index(at); k = order.index(st)
                if st == "verbal":  # too narrow to hold its name: label in the open, with a leader line
                    yv = sum(y[i] for y in ys[:k]) + ys[k][i] / 2
                    ax.annotate(names[st], xy=(at, yv), xytext=(1919, 52), fontsize=7, fontweight="bold", color=INK, ha="center", va="center",
                                arrowprops=dict(arrowstyle="-", color=INK, linewidth=0.7, shrinkA=6, shrinkB=0))
                    ax.plot([at], [yv], marker="o", markersize=2.2, color=INK, zorder=5)
                    continue
                ax.text(at, sum(y[i] for y in ys[:k]) + ys[k][i] / 2, names[st], fontsize=7, ha="center", va="center", fontweight="bold", linespacing=0.95,
                        color=SURF if st in ("empirical", "theoretical", "econometric") else INK)
        else:
            ax.tick_params(axis="y", length=0); ax.set_xticks(range(1985, 2026, 10))
            cum = 0; i = xs.index(1990)
            for st, y in zip(order, ys):
                if y[i] > 4:
                    ax.text(1990, cum + y[i] / 2, names[st], color=SURF if st in ("empirical", "theoretical", "econometric") else INK,
                            fontsize=7, ha="center", va="center", fontweight="bold")
                cum += y[i]
    fig.text(0.5, -0.09, "Five-year centred means. Prose (discursive) work split by kind; not-research items left out; works without an abstract corrected for title-only labels.",
             ha="center", fontsize=6.8, color=INK2)
    save(fig, "fig2_composition")


def fig3():
    rows = list(csv.DictReader(open(RESULTS / "settings_grid.csv")))
    names = {"baseline": "Baseline", "definition=narrow": "Empirical only as main contribution",
             "definition=data-only": "Model fitted to data counts as theory", "essays=theory": "Essays counted as theory",
             "correction=off": "No title-only correction", "weights=angrist": "Journals weighted (Angrist et al.)",
             "rules=off": "No not-research rules", "sample=abstract-only": "Only works with an abstract",
             "journals=core8": "Eight core journals only", "pp=in": "AER Papers and Proceedings kept",
             "model=opus-calibrated": "Calibrated to Claude Opus 5.5 before 1990",
             "essays=kinds": "Prose split: verbal theory, descriptive empirical"}
    rows = [r for r in rows if r["change"] in names] + [r for r in rows if r["change"].startswith("correction=off, essays")]
    fig, ax = plt.subplots(figsize=(5.6, 3.5))
    n = len(rows); base = rows[0]
    ax.axvline(float(base["1980-1989"]), color=INK2, linewidth=0.8, linestyle=(0, (4, 3)), zorder=1)
    ax.axvline(float(base["2021-2026"]), color=INK2, linewidth=0.8, linestyle=(0, (4, 3)), zorder=1)
    for i, r in enumerate(rows):
        y = n - 1 - i; a, b = float(r["1980-1989"]), float(r["2021-2026"])
        ax.plot([a, b], [y, y], color="#bdbdbd", linewidth=1.6, zorder=2)
        ax.scatter([a], [y], s=28, facecolor=SURF, edgecolor=CORE_COL, linewidth=1.3, zorder=3)
        ax.scatter([b], [y], s=28, facecolor=CORE_COL, edgecolor=SURF, linewidth=0.8, zorder=3)
        ax.text(81, y, f"+{b - a:.0f}", va="center", ha="left", fontsize=7.5, color=INK)
        label = names.get(r["change"], "Angrist et al.'s choices combined")
        ax.text(-0.01, y, label, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.5,
                color=INK, fontweight="bold" if i == 0 else "normal")
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlim(20, 80); ax.set_ylim(-0.7, n - 0.3)
    ax.grid(axis="x", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    ax.set_xlabel("Empirical share of research articles, 67-journal panel (%)")
    ax.text(81, n - 0.3, "Rise", fontsize=7.5, color=INK2, va="bottom")
    ax.scatter([], [], s=28, facecolor=SURF, edgecolor=CORE_COL, linewidth=1.3, label="1980 to 1989")
    ax.scatter([], [], s=28, facecolor=CORE_COL, label="2021 to 2026")
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, handletextpad=0.3, borderaxespad=0.1)
    save(fig, "fig3_settings")


def fig4():
    t = json.load(open(RESULTS / "hamermesh_tests.json"))
    L, S = t["length_and_correction"], t["his_scheme"]
    years = [int(y) for y in L]
    fig, ax = plt.subplots(figsize=(5.6, 3.0)); frame(ax)
    marks = [("Hamermesh (2025), hand counts", lambda y: L[str(y)]["hamermesh"], dict(marker="o", s=42, facecolor=SURF, edgecolor=INK, linewidth=1.3), 0),
             ("This study (Haiku 5.5, five styles)", lambda y: L[str(y)]["ours"], dict(marker="o", s=26, color=STYLE_COL["empirical"]), -0.9),
             ("Haiku 5.5, Hamermesh's scheme", lambda y: S[str(y)].get("haiku_empirical"), dict(marker="s", s=22, color=STYLE_COL["econometric"]), 0.9),
             ("Opus 5.5, Hamermesh's scheme", lambda y: S[str(y)].get("opus_empirical"), dict(marker="D", s=22, color=STYLE_COL["theoretical"]), 1.8)]
    for i, y in enumerate(years):
        vals = [f(y) for _, f, _, _ in marks if f(y) is not None]
        ax.plot([i, i], [min(vals), max(vals)], color="#d0d0d0", linewidth=1, zorder=1)
    for label, f, kw, dx in marks:
        xs = [i + dx * 0.08 for i, y in enumerate(years) if f(y) is not None]
        ys = [f(y) for y in years if f(y) is not None]
        ax.scatter(xs, ys, zorder=3, label=label, **kw)
    ax.set_xticks(range(len(years))); ax.set_xticklabels(years)
    ax.set_xlim(-0.5, len(years) - 0.5); ax.set_ylim(0, 100)
    ax.set_ylabel("Empirical share (%)")
    ax.legend(frameon=False, loc="upper left", ncol=2, handletextpad=0.2, columnspacing=1.2, borderaxespad=0.1)
    fig.text(0.01, -0.04, "AER, JPE and QJE, Hamermesh's years. Hamermesh's values read from his Figure 2 (about ±1.5 points). "
             "Opus run for 1963 to 1983 only.", fontsize=6.8, color=INK2)
    save(fig, "fig4_benchmark")


def fig5(D):
    js = list(csv.DictReader(open(DATA / "journals.csv")))
    rows = []
    for j in js:
        res = {r["bucket"]: r for r in compute(D, dict(journals="panel", only=j["openalex_id"]))}
        a, b = res.get("1980-1989"), res.get("2021-2026")
        if a and b and a["n_core"] >= 30 and b["n_core"] >= 30 and not math.isnan(a["empirical"]) and not math.isnan(b["empirical"]):
            rows.append((j["openalex_name"], j["core"] == "True", 100 * a["empirical"], 100 * b["empirical"]))
    rows.sort(key=lambda r: r[3])
    fig, ax = plt.subplots(figsize=(5.6, 0.155 * len(rows) + 0.9))
    for i, (name, core, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color="#cfcfcf", linewidth=1.2, zorder=1)
        ax.scatter([a], [i], s=16, facecolor=SURF, edgecolor=CORE_COL, linewidth=1.0, zorder=2, clip_on=False)
        ax.scatter([b], [i], s=16, facecolor=CORE_COL, edgecolor=SURF, linewidth=0.6, zorder=3, clip_on=False)
        import re
        fix = {"Monthly labor review": "Monthly Labor Review", "Journal of money credit and banking": "Journal of Money, Credit and Banking",
               "Canadian Journal of Economics/Revue canadienne d économique": "Canadian Journal of Economics"}
        short = ("Canadian Journal of Economics" if name.startswith("Canadian Journal of Economics") else fix.get(name, name)).replace("The ", "")
        for a_, b_ in (("Journal", "J."), ("Review", "Rev."), ("Economics", "Econ."), ("Economic", "Econ."), ("American", "Am."), ("International", "Int.")):
            short = re.sub(rf"\b{a_}\b", b_, short)
        ax.text(-1.5, i, short, ha="right", va="center", fontsize=6.4, color=INK, fontweight="bold" if core else "normal")
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 100); ax.set_ylim(-0.8, len(rows) - 0.2)
    ax.grid(axis="x", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    ax.set_xlabel("Empirical share of research articles (%)")
    ax.scatter([], [], s=16, facecolor=SURF, edgecolor=CORE_COL, linewidth=1.0, label="1980 to 1989")
    ax.scatter([], [], s=16, facecolor=CORE_COL, label="2021 to 2026")
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, handletextpad=0.3, borderaxespad=0.1)
    fig.text(0.5, 0.0, f"{len(rows)} journals with at least 30 theoretical, empirical or econometric articles in both periods; core journals in bold. Sorted by 2021 to 2026.",
             ha="center", fontsize=6.8, color=INK2, transform=fig.transFigure)
    save(fig, "fig5_journals")


def main():
    D = load()
    fig1(D); fig2(D); fig3(); fig4(); fig5(D)


if __name__ == "__main__":
    main()
