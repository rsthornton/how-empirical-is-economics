"""A second, stronger reader for the 100-work audit sample: Claude Opus 5.5, with the first pages of the full text
where an open-access PDF exists. Same five styles and definitions as the main prompt; it never sees the main labels.

usage: python3 10_second_reader.py texts | submit | status | fetch | score
Out:   local/audit_fulltext/<id>.txt   first pages of open PDFs (not committed)
       data/second_reader_raw.jsonl.gz
       results/second_reader.json
"""
import csv, gzip, json, subprocess, sys, tempfile, urllib.request, collections, re
from lib import DATA, LOCAL, RESULTS, OpenAlex
import importlib
clf = importlib.import_module("04_classify")

MODEL = "claude-opus-5-5"
TXT = LOCAL / "audit_fulltext"
STATE = LOCAL / "second_reader.json"


def texts():
    TXT.mkdir(exist_ok=True)
    ids = [r["id"] for r in csv.DictReader(open(DATA / "audit_sample.csv"))]
    oa = OpenAlex(); got = 0
    for k in range(0, len(ids), 50):
        d = oa.get("works", filter="openalex:" + "|".join(ids[k:k + 50]), per_page=50, select="id,best_oa_location,locations")
        for w in d["results"]:
            i = w["id"].split("/")[-1]
            urls = [l.get("pdf_url") for l in [w.get("best_oa_location")] + (w.get("locations") or []) if l and l.get("pdf_url")]
            for u in dict.fromkeys(urls):
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        pdf = f"{tmp}/a.pdf"
                        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                        open(pdf, "wb").write(urllib.request.urlopen(req, timeout=40).read())
                        txt = subprocess.run(["pdftotext", "-l", "8", pdf, "-"], capture_output=True, text=True, timeout=60).stdout
                    if len(txt.split()) > 500:
                        open(TXT / f"{i}.txt", "w").write(" ".join(txt.split()[:6000])); got += 1; break
                except Exception:
                    continue
    print(f"full text for {got} of {len(ids)}")


def submit():
    want = {r["id"] for r in csv.DictReader(open(DATA / "audit_sample.csv"))}
    reqs = []
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["id"] not in want: continue
            r = clf.request(w)
            p = r["params"]
            ft = TXT / f"{w['id']}.txt"
            if ft.exists():
                p["messages"][0]["content"] += "\nFULL TEXT, FIRST PAGES: " + ft.read_text()
            p.update(model=MODEL, max_tokens=4000)
            p.pop("thinking", None)  # Opus 5.5 cannot turn thinking off; adaptive by default
            p["output_config"] = {"effort": "high"}
            reqs.append(r)
    d = json.loads(clf.call("", {"requests": reqs}))
    json.dump({"id": d["id"], "n": len(reqs)}, open(STATE, "w")); print("submitted", d["id"], len(reqs))


def status():
    d = json.loads(clf.call(f"/{json.load(open(STATE))['id']}")); print(d["processing_status"], d["request_counts"])
    return d["processing_status"] == "ended"


def fetch():
    with gzip.open(DATA / "second_reader_raw.jsonl.gz", "wt") as out:
        out.write(clf.call(f"/{json.load(open(STATE))['id']}/results"))
    print("fetched")


def score():
    main = {r["id"]: r for r in csv.DictReader(open(DATA / f"labels_{clf.RUN}.csv"))}
    pairs = []
    for line in gzip.open(DATA / "second_reader_raw.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["result"]["type"] != "succeeded": continue
        t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
        s = json.loads(re.search(r"\{[^{}]*\}", t, re.S).group())["style"]
        m = main[r["custom_id"]]
        pairs.append(dict(id=r["custom_id"], year=int(m["year"]), opus=s, haiku=m["final"], has_abstract=m["has_abstract"],
                          fulltext=(TXT / f"{r['custom_id']}.txt").exists()))
    agree = lambda ps: round(sum(p["opus"] == p["haiku"] for p in ps) / len(ps), 3) if ps else None
    def emp(ps, k):
        core = [p for p in ps if p[k] in ("theoretical", "empirical", "econometric")]
        return round(sum(p[k] == "empirical" for p in core) / len(core), 3) if core else None
    out = dict(n=len(pairs), agreement=agree(pairs),
               agreement_with_abstract=agree([p for p in pairs if p["has_abstract"] == "True"]),
               agreement_title_only=agree([p for p in pairs if p["has_abstract"] == "False"]),
               agreement_fulltext=agree([p for p in pairs if p["fulltext"]]), n_fulltext=sum(p["fulltext"] for p in pairs),
               empirical_share_opus=emp(pairs, "opus"), empirical_share_haiku=emp(pairs, "haiku"),
               confusion=collections.Counter(f"haiku {p['haiku']} / opus {p['opus']}" for p in pairs if p["opus"] != p["haiku"]).most_common(10))
    json.dump(out, open(RESULTS / "second_reader.json", "w"), indent=2); print(json.dumps(out, indent=2))


if __name__ == "__main__":
    {"texts": texts, "submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch, "score": score}[sys.argv[1]]()
