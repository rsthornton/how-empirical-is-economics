"""A stronger reader on a random sample before 1990, to calibrate the main labels (ANALYSIS_PLAN.md, 2026-12-15).

usage: python3 15_model_sample.py draw | submit | status | fetch | score
Out:   data/model_sample.csv                 the sample (id, stratum)
       data/model_sample_raw.jsonl.gz        Opus responses
       results/model_calibration.json        agreement and empirical shares by stratum
"""
import collections, csv, gzip, json, random, re, sys
from lib import DATA, LOCAL, RESULTS
import importlib
clf = importlib.import_module("04_classify")

SEED, PER = 20261215, 250
MODEL = "claude-opus-5-5"
STATE = LOCAL / "model_sample.json"
PERIODS = [(1900, 1939), (1940, 1959), (1960, 1979), (1980, 1989)]


def stratum(r):
    y = int(r["year"])
    p = next(f"{a}-{b}" for a, b in PERIODS if a <= y <= b)
    return f"{p}|{'abstract' if r['has_abstract'] == 'True' else 'title'}"


def in_scope(r):
    y = int(r["year"])
    return y < 1990 and r["aer_pp"] == "False" and not r["rule"] and r["model"] and (y >= 1980 or r["core"] == "True")


def draw():
    rows = [r for r in csv.DictReader(open(DATA / "labels_v4.csv")) if in_scope(r)]
    by = collections.defaultdict(list)
    for r in rows: by[stratum(r)].append(r["id"])
    rng = random.Random(SEED); out = []
    for s in sorted(by):
        ids = sorted(by[s]); pick = rng.sample(ids, min(PER, len(ids)))
        out += [dict(id=i, stratum=s, stratum_size=len(ids)) for i in pick]
        print(s, len(ids), "->", len(pick))
    with open(DATA / "model_sample.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)


def submit():
    want = {r["id"] for r in csv.DictReader(open(DATA / "model_sample.csv"))}
    reqs = []
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["id"] in want:
                r = clf.request(w); p = r["params"]
                p.update(model=MODEL, max_tokens=4000); p.pop("thinking", None)
                p["output_config"] = {"effort": "medium"}
                reqs.append(r)
    d = json.loads(clf.call("", {"requests": reqs}))
    json.dump({"id": d["id"], "n": len(reqs)}, open(STATE, "w")); print("submitted", d["id"], len(reqs))


def status():
    d = json.loads(clf.call(f"/{json.load(open(STATE))['id']}")); print(d["processing_status"], d["request_counts"])
    return d["processing_status"] == "ended"


def fetch():
    with gzip.open(DATA / "model_sample_raw.jsonl.gz", "wt") as out:
        out.write(clf.call(f"/{json.load(open(STATE))['id']}/results"))
    print("fetched")


def score():
    from shares import style_of
    L = {r["id"]: r for r in csv.DictReader(open(DATA / "labels_v4.csv"))}
    S = {r["id"]: r["stratum"] for r in csv.DictReader(open(DATA / "model_sample.csv"))}
    pairs = collections.defaultdict(list)
    for line in gzip.open(DATA / "model_sample_raw.jsonl.gz", "rt"):
        r = json.loads(line); o = style_of(r)
        if o: pairs[S[r["custom_id"]]].append((L[r["custom_id"]]["model"], o))
    def emp(xs):
        c = collections.Counter(xs); d = c["theoretical"] + c["empirical"] + c["econometric"]
        return round(c["empirical"] / d, 3) if d else None
    out = {s: dict(n=len(p), agreement=round(sum(a == b for a, b in p) / len(p), 3),
                   empirical_haiku=emp(a for a, _ in p), empirical_opus=emp(b for _, b in p),
                   confusion=collections.Counter(f"haiku {a} / opus {b}" for a, b in p if a != b).most_common(5))
           for s, p in sorted(pairs.items())}
    json.dump(out, open(RESULTS / "model_calibration.json", "w"), indent=2)
    for s, o in out.items(): print(s, {k: v for k, v in o.items() if k != "confusion"})


if __name__ == "__main__":
    {"draw": draw, "submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch, "score": score}[sys.argv[1]]()
