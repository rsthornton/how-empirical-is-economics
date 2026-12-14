"""What kind of essay: verbal theory, descriptive empirical, survey, or policy, history or method (ANALYSIS_PLAN.md).

usage: python3 18_essay_kinds.py submit | status | fetch | score
Out:   data/essay_kinds_raw.jsonl.gz      Haiku for every v4 essay ("h_" ids), Opus for a sample of 450 ("o_" ids)
       data/essay_kinds.csv               id, kind (Haiku), read by shares.py for essays=kinds
       results/essay_kinds.json           kinds by period, and Haiku against Opus
"""
import collections, csv, gzip, json, random, re, sys
from lib import DATA, LOCAL, RESULTS
import importlib
clf = importlib.import_module("04_classify")

KINDS = ["verbal_theory", "descriptive_empirical", "survey", "policy_history_method"]
SEED, PER = 20261215, 150
SAMPLE_PERIODS = [(1900, 1939), (1940, 1979), (1980, 2026)]
STATE = LOCAL / "essay_kinds.json"
PROMPT = """Each item is a research article in economics that has been judged to have neither a formal model nor its own statistical or econometric analysis of data. Using the journal, year, title, page count and abstract (when given), say which kind it is:
- verbal_theory: develops or argues an economic theory, mechanism or concept in words, with at most a diagram or a few equations used informally.
- descriptive_empirical: reports or assembles facts about the world: measurement, compiled data, tables or descriptive statistics, case studies, institutional description; without statistical or econometric analysis.
- survey: reviews or synthesizes a literature or a field.
- policy_history_method: argues for a policy, tells the history of events or of ideas in prose, or reflects on method.
Answer with JSON only: {"kind": "verbal_theory|descriptive_empirical|survey|policy_history_method", "confidence": "high|medium|low"}"""


def essays():
    return [r for r in csv.DictReader(open(DATA / "labels_v4.csv")) if r["model"] == "essay" and not r["rule"]]


def submit():
    E = essays(); ids = {r["id"] for r in E}
    period = lambda y: next(i for i, (a, b) in enumerate(SAMPLE_PERIODS) if a <= y <= b)
    by = collections.defaultdict(list)
    for r in E: by[period(int(r["year"]))].append(r["id"])
    rng = random.Random(SEED)
    opus = {i for p in sorted(by) for i in rng.sample(sorted(by[p]), min(PER, len(by[p])))}
    reqs = []
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["id"] not in ids: continue
            r = clf.request(w); p = r["params"]; p["system"] = PROMPT
            reqs.append(dict(custom_id="h_" + w["id"], params=p))
            if w["id"] in opus:
                q = json.loads(json.dumps(p)); q.update(model="claude-opus-5-5", max_tokens=3000); q.pop("thinking", None)
                q["output_config"] = {"effort": "medium"}
                reqs.append(dict(custom_id="o_" + w["id"], params=q))
    d = json.loads(clf.call("", {"requests": reqs}))
    json.dump({"id": d["id"], "n": len(reqs)}, open(STATE, "w")); print("submitted", d["id"], len(reqs))


def status():
    d = json.loads(clf.call(f"/{json.load(open(STATE))['id']}")); print(d["processing_status"], d["request_counts"])
    return d["processing_status"] == "ended"


def fetch():
    with gzip.open(DATA / "essay_kinds_raw.jsonl.gz", "wt") as out:
        out.write(clf.call(f"/{json.load(open(STATE))['id']}/results"))
    print("fetched")


def parse():
    got = collections.defaultdict(dict)
    for line in gzip.open(DATA / "essay_kinds_raw.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["result"]["type"] != "succeeded": continue
        t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
        m = re.search(r'"kind"\s*:\s*"(\w+)"', t)
        if m and m.group(1) in KINDS: got[r["custom_id"][2:]][r["custom_id"][0]] = m.group(1)
    return got


def score():
    got = parse(); E = {r["id"]: r for r in essays()}
    with open(DATA / "essay_kinds.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "kind"])
        for i in sorted(got):
            if "h" in got[i]: w.writerow([i, got[i]["h"]])
    bands = [(1900, 1939), (1940, 1959), (1960, 1979), (1980, 1999), (2000, 2026)]
    out = {"n_essays": len(E), "n_labelled": sum("h" in g for g in got.values()), "kinds_by_period": {}}
    for a, b in bands:
        c = collections.Counter(g["h"] for i, g in got.items() if "h" in g and a <= int(E[i]["year"]) <= b)
        n = sum(c.values()); out["kinds_by_period"][f"{a}-{b}"] = dict(n=n, **{k: round(c[k] / n, 3) for k in KINDS})
    pairs = [(g["h"], g["o"]) for g in got.values() if "h" in g and "o" in g]
    out["opus_check"] = dict(n=len(pairs), agreement=round(sum(a == b for a, b in pairs) / len(pairs), 3),
                             haiku=dict(collections.Counter(a for a, _ in pairs)), opus=dict(collections.Counter(b for _, b in pairs)),
                             confusion=collections.Counter(f"haiku {a} / opus {b}" for a, b in pairs if a != b).most_common(6))
    json.dump(out, open(RESULTS / "essay_kinds.json", "w"), indent=2); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch, "score": score}[sys.argv[1]]()
