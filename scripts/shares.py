"""The share engine. Every judgement call in the analysis is a setting here, so its effect on the result can be read off.

Settings (baseline first):
  definition  broad | narrow | data-only
              broad: empirical = any substantive own analysis of data (run v4, the headline).
              narrow: the first full run (v3), empirical only when testing or estimating is the main contribution.
              data-only: v4 labels, but works that build a formal model and fit it to data count as theory.
  essays      out | theory | kinds
              out: discursive works (essays) left out of the denominator. theory: counted with theory (Angrist et al.).
              kinds: split by kind (18_essay_kinds.py): verbal theory counts as theoretical, descriptive empirical
              as empirical, surveys and policy, history or method stay out.
  correction  on | off          correct works without an abstract for title-only bias (broad definition, full sample only)
  weights     none | angrist    every article counts once, or journals weighted by Angrist et al.'s Table A2 importance
  rules       on | off          deterministic not-research rules (comments, short items, book-review titles) applied or not
  sample      all | abstract-only
  journals    panel | core8 | top3   the full list from 1980, the eight core journals from 1900, or AER, JPE, QJE from 1900
  pp          out | in          AER Papers and Proceedings issues left out or kept
  model       haiku | opus-calibrated
              haiku: the main labels. opus-calibrated: before 1990, Haiku's counts unfolded through P(Haiku | Opus)
              estimated on a random sample of 2,000 works (15_model_sample.py); replaces the title-only correction;
              1990 on unchanged.
"""
import collections, csv, gzip, json, math, re
from lib import DATA

STYLES = ["theoretical", "empirical", "econometric", "essay", "not_research"]
STRATA_PERIODS = [(1900, 1979), (1980, 1999), (2000, 2015), (2016, 2026)]
REPORT = [(1900, 1919), (1920, 1939), (1940, 1959), (1960, 1979), (1980, 1989), (1990, 1999),
          (2000, 2009), (2010, 2015), (2016, 2020), (2021, 2026)]
CHOICES = dict(definition=["broad", "narrow", "data-only"], essays=["out", "theory", "kinds"], correction=["on", "off"],
               weights=["none", "angrist"], rules=["on", "off"], sample=["all", "abstract-only"],
               journals=["panel", "core8", "top3"], pp=["out", "in"], model=["haiku", "opus-calibrated"])
BASELINE = {k: v[0] for k, v in CHOICES.items()}
TOP3 = {"S23254222", "S95323914", "S203860005"}  # AER, JPE, QJE: the journals of Hamermesh's counts


def style_of(r):
    """The style in one batch result line, or None."""
    if r["result"]["type"] != "succeeded": return None
    t = "".join(b.get("text", "") for b in r["result"]["message"]["content"] if b["type"] == "text")
    try:
        s = json.loads(re.search(r"\{[^{}]*\}", t, re.S).group())["style"]
        return s if s in STYLES else None
    except Exception:
        return None


def unfold(o, M, iters=200):
    """Iterative Bayesian unfolding: the true-label mix p that best explains observed title-only counts o = M p."""
    n = sum(o.values())
    p = {b: (o.get(b, 0) + 1) / (n + len(STYLES)) for b in STYLES}
    for _ in range(iters):
        new = collections.Counter()
        for a, oa in o.items():
            z = sum(M[a][b] * p[b] for b in STYLES)
            if z:
                for b in STYLES: new[b] += oa * M[a][b] * p[b] / z
        tot = sum(new.values()); p = {b: new[b] / tot for b in STYLES}
    return p


def load():
    rows = list(csv.DictReader(open(DATA / "labels_v4.csv")))
    v3 = {r["id"]: r for r in csv.DictReader(open(DATA / "labels_v3.csv"))}
    weights = {j["openalex_id"]: float(j["importance"]) for j in csv.DictReader(open(DATA / "journals.csv"))}
    by_j = collections.defaultdict(list)
    for r in rows:
        if 1980 <= int(r["year"]) <= 2015: by_j[r["journal_id"]].append(r["has_abstract"] == "True")
    scarce = {j for j, v in by_j.items() if sum(v) / len(v) < 0.2}
    period = lambda y: next(i for i, (a, b) in enumerate(STRATA_PERIODS) if a <= y <= b)
    stratum = lambda r: (r["journal_id"] in scarce, period(int(r["year"])))
    title = {}
    for line in gzip.open(DATA / "title_all_raw_v4.jsonl.gz", "rt"):
        if line.strip():
            r = json.loads(line); title[r["custom_id"]] = style_of(r)
    byid = {r["id"]: r for r in rows}
    counts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # stratum -> with-abstract b -> title-only a
    for i, a in title.items():
        L = byid.get(i)
        if not a or not L or not L["model"] or L["rule"]: continue
        counts[stratum(L)][L["model"]][a] += 1
    M = {s: {a: {b: (cb[b][a] / sum(cb[b].values()) if sum(cb[b].values()) else float(a == b)) for b in STYLES} for a in STYLES}
         for s, cb in counts.items()}
    MM, mcounts = {}, collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    sample = DATA / "model_sample.csv"
    if sample.exists() and (DATA / "model_sample_raw.jsonl.gz").exists():
        S = {r["id"]: r["stratum"] for r in csv.DictReader(open(sample))}
        for line in gzip.open(DATA / "model_sample_raw.jsonl.gz", "rt"):
            r = json.loads(line); o = style_of(r); L = byid.get(r["custom_id"])
            if o and L and L["model"]: mcounts[S[r["custom_id"]]][o][L["model"]] += 1  # stratum -> opus b -> haiku a
        MM = {st: {a: {b: (cb[b][a] / sum(cb[b].values()) if sum(cb[b].values()) else float(a == b)) for b in STYLES}
                   for a in STYLES} for st, cb in mcounts.items()}
    kinds = {}
    if (DATA / "essay_kinds.csv").exists():
        kinds = {r["id"]: r["kind"] for r in csv.DictReader(open(DATA / "essay_kinds.csv"))}
    return dict(rows=rows, v3=v3, weights=weights, scarce=scarce, stratum=stratum, M=M, counts=counts, MM=MM, kinds=kinds)


MODEL_PERIODS = [(1900, 1939), (1940, 1959), (1960, 1979), (1980, 1989)]


def model_stratum(r):
    y = int(r["year"])
    p = next((f"{a}-{b}" for a, b in MODEL_PERIODS if a <= y <= b), None)
    return p and f"{p}|{'abstract' if r['has_abstract'] == 'True' else 'title'}"


def label(D, r, cfg):
    src = D["v3"][r["id"]] if cfg["definition"] == "narrow" else r
    s = src["final"] if cfg["rules"] == "on" else src["model"]
    if cfg["definition"] == "data-only" and s == "empirical" and r["model_and_data"] == "True":
        s = "theoretical"
    return s or None


def corrected(cfg):
    return cfg["correction"] == "on" and cfg["definition"] == "broad" and cfg["sample"] == "all" and cfg.get("model", "haiku") == "haiku"


def compute(D, cfg, by="period"):
    """Empirical share by bucket under the settings cfg. Returns a list of dicts."""
    cfg = {**BASELINE, **cfg}
    corr = corrected(cfg)
    calib = cfg["model"] == "opus-calibrated" and cfg["definition"] == "broad"
    if calib and not D["MM"]: raise SystemExit("no model sample yet: run 15_model_sample.py")
    seen = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # bucket -> journal -> style
    nab = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(collections.Counter)))
    n = collections.Counter()
    if cfg["essays"] == "kinds" and not D["kinds"]: raise SystemExit("no essay kinds yet: run 18_essay_kinds.py")
    kc = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))  # bucket -> journal -> kind
    for r in D["rows"]:
        y = int(r["year"])
        if cfg["journals"] == "panel" and y < 1980: continue
        if cfg["journals"] == "core8" and r["core"] != "True": continue
        if cfg["journals"] == "top3" and r["journal_id"] not in TOP3: continue
        if cfg.get("only") and r["journal_id"] != cfg["only"]: continue  # one journal (figures)
        if cfg["pp"] == "out" and r["aer_pp"] == "True": continue
        if cfg["sample"] == "abstract-only" and r["has_abstract"] != "True": continue
        s = label(D, r, cfg)
        if not s: continue
        b = y if by == "year" else next(f"{a}-{z}" for a, z in REPORT if a <= y <= z)
        n[b] += 1
        if s == "essay" and r["id"] in D["kinds"]: kc[b][r["journal_id"]][D["kinds"][r["id"]]] += 1
        ruled = cfg["rules"] == "on" and r["rule"]
        ms = model_stratum(r) if calib and not ruled else None
        if ms and ms in D["MM"]:
            nab[b][r["journal_id"]][("model", ms)][s] += 1
        elif corr and r["has_abstract"] == "False" and not ruled:
            nab[b][r["journal_id"]][D["stratum"](r)][s] += 1
        else:
            seen[b][r["journal_id"]][s] += 1
    out = []
    for b in sorted(n):
        tot = collections.Counter()
        for j in set(seen[b]) | set(nab[b]):
            c = collections.Counter({k: float(v) for k, v in seen[b][j].items()})
            for st, o in nab[b][j].items():
                m = sum(o.values())
                MX = D["MM"].get(st[1]) if st[0] == "model" else D["M"].get(st)
                p = unfold(o, MX) if MX else {k: o[k] / m for k in STYLES}
                for k in STYLES: c[k] += m * p[k]
            if cfg["essays"] == "kinds" and c["essay"]:
                k = kc[b][j] if sum(kc[b][j].values()) else sum((kc[b][x] for x in kc[b]), collections.Counter())
                kt = sum(k.values())
                if kt:  # split the (corrected) essay count in the proportions of the kinds observed here
                    e = c["essay"]
                    c["theoretical"] += e * k["verbal_theory"] / kt
                    c["empirical"] += e * k["descriptive_empirical"] / kt
                    c["essay"] = e * (k["survey"] + k["policy_history_method"]) / kt
                    c["_verbal"] = e * k["verbal_theory"] / kt; c["_descriptive"] = e * k["descriptive_empirical"] / kt
            w = D["weights"].get(j, 0.0) if cfg["weights"] == "angrist" else 1.0
            for k in c: tot[k] += w * c[k]
        research = sum(tot[k] for k in STYLES[:4]); core = research - tot["essay"]
        denom = research if cfg["essays"] == "theory" else core
        out.append(dict(bucket=b, n=n[b], n_core=core, empirical=tot["empirical"] / denom if denom else math.nan,
                        essay_share=tot["essay"] / research if research else math.nan,
                        theoretical=tot["theoretical"] / denom if denom else math.nan,
                        mix={k: tot[k] / research if research else math.nan for k in STYLES[:4] + ["_verbal", "_descriptive"]}))
    return out
