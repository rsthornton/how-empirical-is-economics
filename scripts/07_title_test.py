"""Does labelling from the title alone bias the journals that lack abstracts?

Elsevier journals have almost no abstracts in OpenAlex before about 2016, and most have them after.
Take their works from 2016 on that have an abstract, label them again with the abstract hidden, and compare
with the full-run label of the same work. Same model, prompt and settings as 04_classify.py.

usage: python3 07_title_test.py submit | status | fetch | score
"""
import csv, gzip, json, random, sys, collections
import os
RUN = os.environ.get("RUN", "v4")
from lib import DATA, LOCAL, RESULTS
import importlib
clf = importlib.import_module("04_classify")

SEED, N = 7, 4000


def sample():
    rows = list(csv.DictReader(open(DATA / "corpus.csv")))
    by_j = collections.defaultdict(list)
    for r in rows: by_j[r["journal_id"]].append(r)
    # journals where under 20% of 1980-2015 works have an abstract
    low = {j for j, rs in by_j.items()
           if (lambda e: e and sum(r["has_abstract"] == "True" for r in e) / len(e) < 0.2)([r for r in rs if 1980 <= int(r["year"]) <= 2015])}
    pool = [r["id"] for r in rows if r["journal_id"] in low and int(r["year"]) >= 2016 and r["has_abstract"] == "True"]
    return set(random.Random(SEED).sample(pool, min(N, len(pool)))), low


def submit():
    ids, low = sample()
    reqs = []
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["id"] in ids:
                reqs.append(clf.request(dict(w, abstract="")))
    d = json.loads(clf.call("", {"requests": reqs}))
    json.dump({"id": d["id"], "n": len(reqs), "journals": sorted(low)}, open(LOCAL / f"title_test_{clf.RUN}.json", "w"))
    print("submitted", d["id"], len(reqs), "from", len(low), "journals")


def status():
    b = json.load(open(LOCAL / f"title_test_{clf.RUN}.json"))
    d = json.loads(clf.call(f"/{b['id']}")); print(d["processing_status"], d["request_counts"])
    return d["processing_status"] == "ended"


def fetch():
    b = json.load(open(LOCAL / f"title_test_{clf.RUN}.json"))
    with gzip.open(DATA / f"title_test_raw_{clf.RUN}.jsonl.gz", "wt") as out:
        out.write(clf.call(f"/{b['id']}/results"))
    print("fetched")


def score():
    import re
    full = {r["id"]: r for r in csv.DictReader(open(DATA / f"labels_{RUN}.csv"))}
    pairs = []
    for line in gzip.open(DATA / f"title_test_raw_{clf.RUN}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["result"]["type"] != "succeeded": continue
        t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
        style = json.loads(re.search(r"\{.*\}", t, re.S).group())["style"]
        f = full[r["custom_id"]]
        if f["rule"]: continue
        pairs.append((style, f["model"]))
    n = len(pairs)
    agree = sum(a == b for a, b in pairs) / n
    def emp(i):
        core = [p[i] for p in pairs if p[i] in ("theoretical", "empirical", "econometric")]
        return sum(x == "empirical" for x in core) / len(core), len(core)
    (et, nt), (ea, na) = emp(0), emp(1)
    out = dict(n=n, agreement=round(agree, 3), empirical_share_title_only=round(et, 3), empirical_share_with_abstract=round(ea, 3),
               gap_points=round(100 * (et - ea), 1), confusion=collections.Counter(f"{a}->{b}" for a, b in pairs if a != b).most_common(8))
    json.dump(out, open(RESULTS / f"title_test_{clf.RUN}.json", "w"), indent=2); print(json.dumps(out, indent=2))


if __name__ == "__main__":
    {"submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch, "score": score}[sys.argv[1]]()
