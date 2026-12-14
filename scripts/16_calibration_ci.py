"""Sampling error of the Opus-calibrated shares: a bootstrap over the 2,000-work Opus sample.

Each replicate resamples the 250 pairs in every stratum with replacement, rebuilds P(Haiku | Opus) and recomputes the
calibrated shares. The interval is the 2.5th to 97.5th percentile of 200 replicates. It covers the sampling error of
the calibration only, not the error of either model.

usage: python3 16_calibration_ci.py
Out:   results/calibration_ci.csv
"""
import collections, csv, gzip, json, random
from lib import DATA, RESULTS
from shares import STYLES, compute, load, style_of

B, SEED = 200, 20261215


def matrices(pairs):
    MM = {}
    for st, ps in pairs.items():
        cb = collections.defaultdict(collections.Counter)
        for haiku, opus in ps: cb[opus][haiku] += 1
        MM[st] = {a: {b: (cb[b][a] / sum(cb[b].values()) if sum(cb[b].values()) else float(a == b)) for b in STYLES}
                  for a in STYLES}
    return MM


def main():
    D = load()
    L = {r["id"]: r for r in D["rows"]}
    S = {r["id"]: r["stratum"] for r in csv.DictReader(open(DATA / "model_sample.csv"))}
    pairs = collections.defaultdict(list)
    for line in gzip.open(DATA / "model_sample_raw.jsonl.gz", "rt"):
        r = json.loads(line); o = style_of(r); h = L[r["custom_id"]]["model"]
        if o and h: pairs[S[r["custom_id"]]].append((h, o))
    series = [("panel", "1980-1989"), ("core8", "1900-1919"), ("core8", "1920-1939"), ("core8", "1940-1959"),
              ("core8", "1960-1979"), ("core8", "1980-1989")]
    def run(MM):
        out = {}
        for j in ("panel", "core8"):
            for r in compute(dict(D, MM=MM), dict(journals=j, model="opus-calibrated")):
                out[(j, r["bucket"])] = r["empirical"]
        return out
    point = run(matrices(pairs))
    rng = random.Random(SEED); reps = collections.defaultdict(list)
    for k in range(B):
        res = run(matrices({st: [rng.choice(ps) for _ in ps] for st, ps in pairs.items()}))
        for key in series: reps[key].append(res[key])
        if k % 25 == 0: print("replicate", k, flush=True)
    rows = []
    for key in series:
        v = sorted(reps[key])
        rows.append(dict(series=key[0], bucket=key[1], calibrated=round(point[key], 4),
                         low=round(v[int(0.025 * B)], 4), high=round(v[int(0.975 * B) - 1], 4), replicates=B))
        print(rows[-1])
    with open(RESULTS / "calibration_ci.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
