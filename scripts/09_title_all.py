"""Title-only labels for every work that has an abstract, to measure and correct title-only bias by stratum.

usage: python3 09_title_all.py submit | status | fetch
Out:   data/title_all_raw_v4.jsonl.gz
"""
import gzip, json, sys
from lib import DATA, LOCAL
import importlib
clf = importlib.import_module("04_classify")
STATE = LOCAL / f"title_all_{clf.RUN}.json"


def submit():
    reqs = []
    with gzip.open(sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1], "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["abstract"]:
                reqs.append(clf.request(dict(w, abstract="")))
    ids = json.load(open(STATE)) if STATE.exists() else []  # resume: chunks already submitted are skipped
    for k in range(len(ids) * clf.CHUNK, len(reqs), clf.CHUNK):
        d = json.loads(clf.call("", {"requests": reqs[k:k + clf.CHUNK]}))
        ids.append(d["id"]); json.dump(ids, open(STATE, "w")); print("submitted", d["id"], flush=True)


def status():
    done = True
    for b in json.load(open(STATE)):
        d = json.loads(clf.call(f"/{b}")); done &= d["processing_status"] == "ended"
    print("ended" if done else "running"); return done


def fetch():
    with gzip.open(DATA / f"title_all_raw_{clf.RUN}.jsonl.gz", "wt") as out:
        for b in json.load(open(STATE)):
            out.write(clf.call(f"/{b}/results") + "\n")
    print("fetched")


if __name__ == "__main__":
    {"submit": submit, "status": lambda: sys.exit(0 if status() else 1), "fetch": fetch}[sys.argv[1]]()
