"""Correct the shares of works labelled from the title alone.

For each stratum (journals that lack abstracts before 2016 vs the rest, crossed with four periods), the works that have
an abstract were labelled twice: with it (the main run) and without it (09_title_all.py). That gives
M[a][b] = P(title-only label a | label with abstract b). For the works with no abstract in the same stratum we see only
the title-only distribution o; the corrected distribution p solves o = M p, found by iterative Bayesian unfolding
(nonnegative, sums to one). Assumes the title's information about style is the same for works with and without an
abstract in a stratum; not testable here.

Out: results/corrected_by_period_v4.csv, results/corrected_by_year_v4.csv, results/title_confusion_v4.json
"""
import csv, gzip, json, re, collections
from lib import DATA, RESULTS

RUN = "v4"
STYLES = ["theoretical", "empirical", "econometric", "essay", "not_research"]
PERIODS = [(1900, 1979), (1980, 1999), (2000, 2015), (2016, 2026)]
REPORT = [(1900, 1919), (1920, 1939), (1940, 1959), (1960, 1979), (1980, 1989), (1990, 1999),
          (2000, 2009), (2010, 2015), (2016, 2020), (2021, 2026)]


def style_of(r):
    if r["result"]["type"] != "succeeded": return None
    t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
    try:
        s = json.loads(re.search(r"\{[^{}]*\}", t, re.S).group())["style"]
        return s if s in STYLES else None
    except Exception:
        return None


def unfold(o, M, iters=200):
    n = sum(o.values())
    p = {b: (o.get(b, 0) + 1) / (n + len(STYLES)) for b in STYLES}  # start near the observed mix, never at zero
    for _ in range(iters):
        new = collections.Counter()
        for a, oa in o.items():
            z = sum(M[a][b] * p[b] for b in STYLES)
            if z:
                for b in STYLES: new[b] += oa * M[a][b] * p[b] / z
        tot = sum(new.values()); p = {b: new[b] / tot for b in STYLES}
    return p


def shares(c):
    research = sum(c[s] for s in STYLES[:4]); core = research - c["essay"]
    d = lambda x, y: x / y if y else float("nan")
    return dict(essay_share=d(c["essay"], research), empirical_headline=d(c["empirical"], core),
                empirical_angrist=d(c["empirical"], research), theoretical_headline=d(c["theoretical"], core))


def main():
    labels = {r["id"]: r for r in csv.DictReader(open(DATA / f"labels_{RUN}.csv"))}
    corpus = list(csv.DictReader(open(DATA / "corpus.csv")))
    # strata: journals where under 20% of 1980-2015 works have an abstract
    by_j = collections.defaultdict(list)
    for r in corpus:
        if 1980 <= int(r["year"]) <= 2015: by_j[r["journal_id"]].append(r["has_abstract"] == "True")
    scarce = {j for j, v in by_j.items() if sum(v) / len(v) < 0.2}
    period = lambda y: next(i for i, (a, b) in enumerate(PERIODS) if a <= y <= b)
    stratum = lambda r: (r["journal_id"] in scarce, period(int(r["year"])))

    title = {}
    for line in gzip.open(DATA / f"title_all_raw_{RUN}.jsonl.gz", "rt"):
        if line.strip():
            r = json.loads(line); title[r["custom_id"]] = style_of(r)
    counts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # stratum -> b -> a
    for i, a in title.items():
        L = labels.get(i)
        if not a or not L or not L["model"] or L["rule"]: continue
        counts[stratum(L)][L["model"]][a] += 1
    M = {}
    for s, cb in counts.items():
        M[s] = {a: {b: (cb[b][a] / sum(cb[b].values()) if sum(cb[b].values()) else (1.0 if a == b else 0.0)) for b in STYLES} for a in STYLES}
    json.dump({f"scarce={k[0]} period={PERIODS[k[1]]}": dict(n={b: sum(cb.values()) for b, cb in counts[k].items()},
               agreement=sum(counts[k][b][b] for b in STYLES) / max(1, sum(sum(cb.values()) for cb in counts[k].values())))
               for k in M}, open(RESULTS / f"title_confusion_{RUN}.json", "w"), indent=2)

    def build(rows, key):
        out = []
        groups = collections.defaultdict(list)
        for r in rows: groups[key(r)].append(r)
        for g, rs in sorted(groups.items()):
            raw = collections.Counter(r["final"] for r in rs)
            corr = collections.Counter(r["final"] for r in rs if r["has_abstract"] == "True" or r["rule"])
            nab = collections.defaultdict(collections.Counter)
            for r in rs:
                if r["has_abstract"] == "False" and not r["rule"]: nab[stratum(r)][r["final"]] += 1
            for s, o in nab.items():
                n = sum(o.values()); p = unfold(o, M[s]) if s in M else {b: o[b] / n for b in STYLES}
                for b in STYLES: corr[b] += n * p[b]
            rs_ = shares(raw); cs = shares(corr)
            out.append(dict(bucket=g, n=len(rs), without_abstract=sum(r["has_abstract"] == "False" for r in rs) / len(rs),
                            **{f"raw_{k}": round(v, 4) for k, v in rs_.items()}, **{f"corrected_{k}": round(v, 4) for k, v in cs.items()}))
        return out

    ok = [r for r in labels.values() if r["final"] and r["aer_pp"] == "False"]
    rep = lambda r: next(f"{a}-{b}" for a, b in REPORT if a <= int(r["year"]) <= b)
    for name, key in [("by_period", rep), ("by_year", lambda r: int(r["year"]))]:
        rows = []
        for series, sub in [("panel", [r for r in ok if int(r["year"]) >= 1980]), ("core8", [r for r in ok if r["core"] == "True"])]:
            rows += [dict(series=series, **x) for x in build(sub, key)]
        with open(RESULTS / f"corrected_{name}_{RUN}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote corrected series")


if __name__ == "__main__":
    main()
