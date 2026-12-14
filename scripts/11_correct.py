"""The headline series, raw and corrected for title-only labels, from the share engine (scripts/shares.py).

Correction: for each stratum (journals where under 20% of 1980-2015 works have an abstract vs the rest, crossed with
1900-79, 1980-99, 2000-15, 2016-26), every work with an abstract was labelled twice, with it (the main run) and without
it (09_title_all.py). That gives M[a][b] = P(title-only label a | label with abstract b). Within each journal and
period, the title-only counts of works with no abstract are unfolded through their stratum's M (iterative Bayesian
unfolding). Assumes the title says as much about style for works without an abstract as for works with one in the
same stratum; not testable here.

Also, when the Opus sample exists, the series calibrated to Opus before 1990 (shares.py, model=opus-calibrated).

Out: results/corrected_by_period_v4.csv, results/corrected_by_year_v4.csv, results/title_confusion_v4.json
"""
import csv, json
from lib import RESULTS
from shares import STRATA_PERIODS, STYLES, compute, load


def main():
    D = load()
    json.dump({f"scarce={k[0]} period={STRATA_PERIODS[k[1]]}": dict(
        n_with_abstract={b: sum(c.values()) for b, c in cb.items()},
        agreement=round(sum(cb[b][b] for b in STYLES) / max(1, sum(sum(c.values()) for c in cb.values())), 3))
        for k, cb in D["counts"].items()}, open(RESULTS / "title_confusion_v4.json", "w"), indent=2)
    for by in ("period", "year"):
        rows = []
        for series in ("panel", "core8"):
            out = {}
            for tag, corr in (("raw", "off"), ("corrected", "on")):
                for essays, name in (("out", "empirical_headline"), ("theory", "empirical_angrist")):
                    for r in compute(D, dict(journals=series, correction=corr, essays=essays), by):
                        o = out.setdefault(r["bucket"], dict(series=series, bucket=r["bucket"], n=r["n"]))
                        o[f"{tag}_{name}"] = round(r["empirical"], 4)
                        o[f"{tag}_essay_share"] = round(r["essay_share"], 4)
            if D["MM"]:
                for r in compute(D, dict(journals=series, model="opus-calibrated"), by):
                    out[r["bucket"]]["calibrated_empirical_headline"] = round(r["empirical"], 4)
            rows += list(out.values())
        with open(RESULTS / f"corrected_by_{by}_v4.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote corrected series")


if __name__ == "__main__":
    main()
