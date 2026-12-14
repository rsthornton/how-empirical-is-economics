"""Rerun the shares under any choice of the judgement calls, or all one-at-a-time changes from the baseline.

usage: python3 13_settings.py [--definition broad|narrow|data-only] [--essays out|theory] [--correction on|off]
                              [--weights none|angrist] [--rules on|off] [--sample all|abstract-only]
                              [--journals panel|core8] [--pp out|in] [--by period|year]
       python3 13_settings.py --grid
Prints a table. --grid writes results/settings_grid.csv and results/settings_grid.md.
No model is called: everything is computed from the stored labels.
"""
import argparse, csv
from lib import RESULTS
from shares import BASELINE, CHOICES, compute, corrected, load

COLS = ["1980-1989", "1990-1999", "2000-2009", "2010-2015", "2021-2026"]
WHY = dict(definition="what counts as empirical", essays="where discursive works (essays) go", correction="title-only correction",
           weights="journal weights", rules="not-research rules", sample="works without an abstract",
           journals="journal set", pp="AER Papers and Proceedings", model="which model's reading, before 1990")


def pct(x): return f"{100 * x:.0f}"


def grid(D):
    runs = [("baseline", {})]
    for k, opts in CHOICES.items():
        for v in opts[1:]:
            if v == "top3": continue  # a check against Hamermesh, not an alternative panel
            runs.append((f"{k}={v}", {k: v}))
    runs.append(("correction=off, essays=theory, weights=angrist (Angrist et al.'s choices)",
                 dict(correction="off", essays="theory", weights="angrist")))
    rows = []
    for name, cfg in runs:
        full = {**BASELINE, **cfg}
        res = {r["bucket"]: r for r in compute(D, full)}
        rows.append(dict(change=name, correction_applied=corrected(full),
                         **{c: round(100 * res[c]["empirical"], 1) if c in res else "" for c in COLS},
                         rise=round(100 * (res["2021-2026"]["empirical"] - res["1980-1989"]["empirical"]), 1)))
        print(name, [rows[-1][c] for c in COLS], "rise", rows[-1]["rise"], flush=True)
    with open(RESULTS / "settings_grid.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    base = rows[0]
    md = ["| Change from the baseline | " + " | ".join(c.replace("-", "–") for c in COLS) + " | Rise, 1980s to 2020s |",
          "|---" * (len(COLS) + 2) + "|"]
    for r in rows:
        cells = [f"{r[c]:.0f}" + ("" if r is base else f" ({round(r[c] - base[c]):+d})".replace("(+0)", "(0)")) for c in COLS]
        star = "" if r["correction_applied"] or r is base else " †"
        md.append(f"| {r['change']}{star} | " + " | ".join(cells) + f" | {r['rise']:+.0f} |")
    md.append("\nEmpirical share of research articles, percent; in brackets, the change from the baseline in points. "
              "† no title-only correction (it is measured for the broad definition on the full sample only); "
              "compare those rows with correction=off.")
    (RESULTS / "settings_grid.md").write_text("\n".join(md) + "\n")
    print("wrote", RESULTS / "settings_grid.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k, opts in CHOICES.items():
        ap.add_argument(f"--{k}", choices=opts, default=BASELINE[k], help=WHY[k])
    ap.add_argument("--by", choices=["period", "year"], default="period")
    ap.add_argument("--grid", action="store_true", help="every one-at-a-time change from the baseline")
    a = ap.parse_args()
    D = load()
    if a.grid:
        return grid(D)
    cfg = {k: getattr(a, k) for k in CHOICES}
    print("settings:", ", ".join(f"{k}={v}" for k, v in cfg.items()), "" if corrected(cfg) else "(no title-only correction)")
    print(f"{'bucket':>10} {'n':>7} {'empirical':>9} {'essays':>7}")
    for r in compute(D, cfg, a.by):
        print(f"{r['bucket']:>10} {r['n']:>7} {pct(r['empirical']):>8}% {pct(r['essay_share']):>6}%")


if __name__ == "__main__":
    main()
