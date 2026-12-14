"""Draw the human-audit sample before any full-corpus labels exist, so the method cannot be tuned to it.

100 works: 20 from each period, at random (fixed seed), from works never used in the pilot that shaped the prompt.
Rule hits stay in: the audit also checks the rules.

Out: data/audit_sample.csv (ids, drawn date, seed)
"""
import csv, datetime, json, random
from lib import DATA, ROOT

SEED = 20261214
PERIODS = [(1900, 1979), (1980, 1994), (1995, 2009), (2010, 2015), (2016, 2026)]


def main():
    pilot = set(json.load(open(ROOT / "pilot" / "batch_papers.json")))
    for f in ("adj.json",):
        pilot |= set(json.load(open(ROOT / "pilot" / f)))
    rows = [r for r in csv.DictReader(open(DATA / "corpus.csv")) if r["id"] not in pilot]
    rng = random.Random(SEED)
    out = []
    for a, b in PERIODS:
        pool = [r for r in rows if a <= int(r["year"]) <= b and (a >= 1980 or r["core"] == "True")]
        for r in rng.sample(pool, 20):
            out.append(dict(id=r["id"], doi=r["doi"], year=r["year"], period=f"{a}-{b}"))
    with open(DATA / "audit_sample.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    json.dump(dict(drawn=datetime.date.today().isoformat(), seed=SEED, n=len(out), excluded_pilot=len(pilot)),
              open(DATA / "audit_sample_meta.json", "w"), indent=2)
    print(len(out), "drawn")


if __name__ == "__main__":
    main()
