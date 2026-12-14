"""Build the series in ANALYSIS_PLAN.md from the raw labels and the rules.

Out: data/labels.csv            final label per work (model, rule, final)
     results/series_by_year.csv  shares by year, for the panel and the core journals
     results/series_by_period.csv
     results/figure_headline.png
"""
import csv, gzip, json, re, collections, math
from lib import DATA, RESULTS
from rules import rule
import os
RUN = os.environ.get("RUN", "v4")

STYLES = ["theoretical", "empirical", "econometric", "essay", "not_research"]
PERIODS = [(1900, 1919), (1920, 1939), (1940, 1959), (1960, 1979), (1980, 1989), (1990, 1999),
           (2000, 2009), (2010, 2015), (2016, 2020), (2021, 2026)]


def parse(r):
    res = r["result"]
    if res["type"] != "succeeded":
        return None, None, None
    text = "".join(b.get("text", "") for b in res["message"]["content"] if b["type"] == "text")
    m = re.search(r"\{.*\}", text, re.S)
    try:
        j = json.loads(m.group())
        return (j["style"] if j["style"] in STYLES else None), j.get("confidence"), j.get("model_and_data")
    except Exception:
        return None, None, None


def shares(rows):
    c = collections.Counter(r["final"] for r in rows)
    research = sum(c[s] for s in STYLES[:4]); core = research - c["essay"]
    out = dict(n=len(rows), not_research=c["not_research"], research=research,
               essay_share=c["essay"] / research if research else math.nan,
               empirical_headline=c["empirical"] / core if core else math.nan,
               empirical_angrist=c["empirical"] / research if research else math.nan,
               theoretical_headline=c["theoretical"] / core if core else math.nan,
               econometric_headline=c["econometric"] / core if core else math.nan)
    out["empirical_headline_se"] = math.sqrt(out["empirical_headline"] * (1 - out["empirical_headline"]) / core) if core else math.nan
    return out


def main():
    corpus = {r["id"]: r for r in csv.DictReader(open(DATA / "corpus.csv"))}
    weights = {j["openalex_id"]: float(j["importance"]) for j in csv.DictReader(open(DATA / "journals.csv"))}
    titles = {}
    import gzip
    from lib import LOCAL
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line); titles[w["id"]] = w["title"]
    labels = {}
    for line in gzip.open(DATA / f"labels_raw_{RUN}.jsonl.gz", "rt"):
        r = json.loads(line); labels[r["custom_id"]] = parse(r)
    rows = []
    for i, c in corpus.items():
        model, conf, mad = labels.get(i, (None, None, None))
        pages = int(c["pages"]) if c["pages"] else None
        hit = rule(titles.get(i, ""), int(c["year"]), pages)
        final = "not_research" if hit else model
        rows.append(dict(id=i, year=int(c["year"]), journal_id=c["journal_id"], core=c["core"] == "True",
                         aer_pp=c["aer_pp"] == "True", has_abstract=c["has_abstract"] == "True",
                         model=model or "", confidence=conf or "", model_and_data="" if mad is None else bool(mad), rule=hit or "", final=final or ""))
    with open(DATA / f"labels_{RUN}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    ok = [r for r in rows if r["final"] and not r["aer_pp"]]
    print(f"{len(rows)} works, {sum(1 for r in rows if not r['model'])} without a parsed model label, "
          f"{sum(r['aer_pp'] for r in rows)} AER P&P left out")

    def series(name, subset, key):
        groups = collections.defaultdict(list)
        for r in subset: groups[key(r)].append(r)
        return [dict(series=name, bucket=k, **shares(v)) for k, v in sorted(groups.items())]

    panel = [r for r in ok if r["year"] >= 1980]
    core = [r for r in ok if r["core"]]
    by_year, by_period = [], []
    period = lambda r: next(f"{a}-{b}" for a, b in PERIODS if a <= r["year"] <= b)
    for name, sub in [("panel", panel), ("panel_with_abstract", [r for r in panel if r["has_abstract"]]),
                      ("panel_without_abstract", [r for r in panel if not r["has_abstract"]]), ("core8", core)]:
        by_year += series(name, sub, lambda r: r["year"])
        by_period += series(name, sub, period)
    # journal-importance weighted (Angrist Table A2 weights), panel only
    groups = collections.defaultdict(lambda: collections.Counter())
    for r in panel:
        groups[r["year"]][r["final"]] += weights.get(r["journal_id"], 0)
    for y, c in sorted(groups.items()):
        core_w = c["theoretical"] + c["empirical"] + c["econometric"]
        by_year.append(dict(series="panel_weighted", bucket=y, n=None, empirical_headline=c["empirical"] / core_w if core_w else math.nan,
                            empirical_angrist=c["empirical"] / (core_w + c["essay"]) if core_w else math.nan))
    for path, data in [(RESULTS / f"series_by_year_{RUN}.csv", by_year), (RESULTS / f"series_by_period_{RUN}.csv", by_period)]:
        keys = sorted({k for d in data for k in d}, key=lambda k: (k not in ("series", "bucket", "n"), k))
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(data)
    print("wrote series for run", RUN)


if __name__ == "__main__":
    main()
