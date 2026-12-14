"""Compare this study's labels with published classifications.

Hamermesh (2025), IZA DP 17863, Figure 2: full-length articles in AER, JPE, QJE, hand-classified.
Empirical there = empirical with borrowed data + with own data + experiment. Values read from the bars (about ±1.5).
Angrist et al. (2017), AER P&P 107(5), text of p. 294-295: unweighted empirical share about 50% in 1980-1995 and
a little over 60% by 2015; journal-weighted about one third in the early-mid 1980s and over 55% by 2015.

Out: results/benchmark_hamermesh.csv
"""
import csv, collections
import os
RUN = os.environ.get("RUN", "v4")
from lib import DATA, RESULTS

HAMERMESH = {  # year: (theory, theory with simulation, empirical borrowed, empirical own, experiment), percent
    1963: (50.5, 1.5, 39.0, 8.5, 0.0), 1973: (54.5, 4.0, 37.0, 4.0, 0.0), 1983: (57.5, 4.0, 35.0, 2.0, 0.5),
    1993: (32.0, 7.0, 48.0, 9.0, 3.5), 2003: (29.0, 11.0, 38.5, 17.5, 3.5), 2011: (19.0, 9.0, 30.0, 34.0, 8.0),
    2024: (21.0, 8.5, 14.5, 38.0, 18.0)}
TOP3 = {"American Economic Review", "Journal of Political Economy", "The Quarterly Journal of Economics"}


def main():
    ids = {j["openalex_id"] for j in csv.DictReader(open(DATA / "journals.csv")) if j["openalex_name"] in TOP3}
    rows = [r for r in csv.DictReader(open(DATA / f"labels_{RUN}.csv"))
            if r["journal_id"] in ids and r["aer_pp"] == "False" and r["final"] not in ("", "not_research")]
    out = []
    for y, h in HAMERMESH.items():
        e = [r for r in rows if abs(int(r["year"]) - y) <= 1]
        c = collections.Counter(r["final"] for r in e)
        n = len(e)
        out.append(dict(year=y, hamermesh_empirical=sum(h[2:]), hamermesh_theory=h[0] + h[1],
                        ours_empirical_essays_as_theory=round(100 * c["empirical"] / n, 1),
                        ours_empirical_essays_out=round(100 * c["empirical"] / (n - c["essay"]), 1),
                        ours_essay_share=round(100 * c["essay"] / n, 1), ours_n=n))
    with open(RESULTS / f"benchmark_hamermesh_{RUN}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for o in out: print(o)


if __name__ == "__main__":
    main()
