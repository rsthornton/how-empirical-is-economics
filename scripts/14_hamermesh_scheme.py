"""Tests of the gap with Hamermesh's counts before 1990, in his own journals and years.

1. length   (no model calls) keep only the longest works each year, as many as Hamermesh counted, and the
            title-only correction for these three journals.
2. scheme   relabel every AER, JPE and QJE work of his seven years under his own scheme: five methods, plus
            "not a full-length article" and "cannot be assigned". Haiku 5.5 for all seven years, Opus 5.5 for
            1963, 1973 and 1983. Same inputs as the main run (title, journal, year, pages, abstract).

usage: python3 14_hamermesh_scheme.py length | submit | status | fetch | score
Out:   results/hamermesh_tests.json, data/hamermesh_scheme_raw.jsonl.gz
"""
import collections, csv, gzip, json, re, sys
from lib import DATA, LOCAL, RESULTS
import importlib
clf = importlib.import_module("04_classify")
from shares import TOP3, compute, load

YEARS = [1963, 1973, 1983, 1993, 2003, 2011, 2024]
HAM = {1963: 47.5, 1973: 41.0, 1983: 37.5, 1993: 60.5, 2003: 59.5, 2011: 72.0, 2024: 70.5}
HAM_N = {1963: 86, 1973: 119, 1983: 125, 1993: 136, 2003: 135, 2011: 147, 2024: 248}  # his Table 1, N articles
OPUS_YEARS = {1963, 1973, 1983}
STATE = LOCAL / "hamermesh_scheme.json"
OUT = RESULTS / "hamermesh_tests.json"
PROMPT = """You classify articles from the American Economic Review, the Journal of Political Economy and the Quarterly Journal of Economics by research method, following Hamermesh (2025). Using the journal, year, title, page count and abstract (when given), assign exactly one type:
1: pure theory or econometric theory.
2: theory with simulations, including calibration in macroeconomics.
3: empirical with borrowed (off-the-shelf) data.
4: empirical with data created by the authors, from their own surveys, archives or internet sites.
5: experiment, laboratory or field.
X: not a full-length article: presidential or Nobel address, comment, reply, rejoinder, note, book review, front matter, obituary, report or announcement.
U: a full-length article to which none of the five types can be assigned.
Answer with JSON only: {"type": "1|2|3|4|5|X|U"}"""


def works():
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["journal_id"] in TOP3 and w["year"] in YEARS and not w.get("aer_pp"):
                yield w


def years():
    """Year of each work in the test, from the committed corpus (score needs no abstracts)."""
    return {r["id"]: int(r["year"]) for r in csv.DictReader(open(DATA / "corpus.csv"))
            if r["journal_id"] in TOP3 and int(r["year"]) in YEARS and r["aer_pp"] == "False"}


def length():
    labels = {r["id"]: r for r in csv.DictReader(open(DATA / "labels_v4.csv"))}
    pages = {r["id"]: int(r["pages"]) if r["pages"] else 0 for r in csv.DictReader(open(DATA / "corpus.csv"))}
    out = {}
    for y in YEARS:
        rs = [r for r in labels.values() if r["journal_id"] in TOP3 and int(r["year"]) == y and r["aer_pp"] == "False"
              and r["final"] not in ("", "not_research")]
        def emp(sub):
            c = collections.Counter(r["final"] for r in sub); d = c["theoretical"] + c["empirical"] + c["econometric"]
            return round(100 * c["empirical"] / d, 1) if d else None
        longest = sorted(rs, key=lambda r: -pages[r["id"]])[:HAM_N[y]]
        out[y] = dict(hamermesh=HAM[y], hamermesh_n=HAM_N[y], ours_n=len(rs), ours=emp(rs),
                      ours_longest_n=emp(longest), ours_8_pages_plus=emp([r for r in rs if pages[r["id"]] >= 8]),
                      share_without_abstract=round(sum(r["has_abstract"] == "False" for r in rs) / len(rs), 2))
    D = load()
    for essays in ("out",):
        for corr in ("off", "on"):
            res = {r["bucket"]: r for r in compute(D, dict(journals="top3", correction=corr, essays=essays), "year")}
            for y in YEARS: out[y][f"ours_correction_{corr}"] = round(100 * res[y]["empirical"], 1)
    res = json.load(open(OUT)) if OUT.exists() else {}
    res["length_and_correction"] = out
    json.dump(res, open(OUT, "w"), indent=2)
    for y, o in out.items(): print(y, o)


def submit():
    reqs = []
    for w in works():
        r = clf.request(w); p = r["params"]; p["system"] = PROMPT
        reqs.append(dict(custom_id="h_" + w["id"], params=p))
        if w["year"] in OPUS_YEARS:
            q = json.loads(json.dumps(p)); q.update(model="claude-opus-5-5", max_tokens=3000); q.pop("thinking", None)
            q["output_config"] = {"effort": "low"}
            reqs.append(dict(custom_id="o_" + w["id"], params=q))
    d = json.loads(clf.call("", {"requests": reqs}))
    json.dump({"id": d["id"], "n": len(reqs)}, open(STATE, "w")); print("submitted", d["id"], len(reqs))


def status():
    d = json.loads(clf.call(f"/{json.load(open(STATE))['id']}")); print(d["processing_status"], d["request_counts"])
    return d["processing_status"] == "ended"


def fetch():
    with gzip.open(DATA / "hamermesh_scheme_raw.jsonl.gz", "wt") as out:
        out.write(clf.call(f"/{json.load(open(STATE))['id']}/results"))
    print("fetched")


def score():
    year = years()
    labels = {r["id"]: r for r in csv.DictReader(open(DATA / "labels_v4.csv"))}
    got = collections.defaultdict(dict)
    for line in gzip.open(DATA / "hamermesh_scheme_raw.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["result"]["type"] != "succeeded": continue
        t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
        m = re.search(r'"type"\s*:\s*"([12345XU])"', t)
        if m: got[r["custom_id"][2:]][r["custom_id"][0]] = m.group(1)
    out = {}
    for y in YEARS:
        row = dict(hamermesh=HAM[y], hamermesh_n=HAM_N[y])
        for k, name in (("h", "haiku"), ("o", "opus")):
            ts = [g[k] for i, g in got.items() if year[i] == y and k in g]
            if not ts: continue
            c = collections.Counter(ts); n5 = sum(c[x] for x in "12345")
            row[f"{name}_empirical"] = round(100 * sum(c[x] for x in "345") / n5, 1) if n5 else None
            row[f"{name}_full_length_n"] = n5; row[f"{name}_unassigned"] = c["U"]; row[f"{name}_not_full_length"] = c["X"]
        # what our essays became under his scheme
        ess = collections.Counter(got[i].get("h") for i in got if year[i] == y and labels[i]["final"] == "essay")
        row["our_essays_under_his_scheme_haiku"] = dict(ess)
        out[y] = row
    res = json.load(open(OUT)) if OUT.exists() else {}
    res["his_scheme"] = out
    json.dump(res, open(OUT, "w"), indent=2)
    for y, o in out.items(): print(y, o)


if __name__ == "__main__":
    {"length": length, "submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch, "score": score}[sys.argv[1]]()
