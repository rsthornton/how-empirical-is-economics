"""Download the corpus from OpenAlex and freeze it.

Panel: every journal in data/journals.csv for 1980-2026; the eight core journals also for 1900-1979.
Kept: OpenAlex types article and review (and conference-paper for Carnegie-Rochester, which OpenAlex files that way).

Out: local/corpus_<date>.jsonl.gz  full records with abstract text (not committed: abstracts are publishers' text)
     data/corpus.csv               one row per work with title, no abstract text (committed; OpenAlex metadata is CC0)
     data/corpus_meta.json         date pulled, counts, cost
"""
import csv, datetime, gzip, json
from lib import DATA, LOCAL, OpenAlex, abstract_text, page_count

FIELDS = "id,doi,title,publication_year,publication_date,type,biblio,abstract_inverted_index,cited_by_count,counts_by_year,language"
PP_SOURCE = "S23254222"  # AER: until 2017 the May issue is Papers & Proceedings


def main():
    LOCAL.mkdir(exist_ok=True)
    today = datetime.date.today().isoformat()
    oa = OpenAlex()
    journals = list(csv.DictReader(open(DATA / "journals.csv")))
    raw_path = LOCAL / f"corpus_{today}.jsonl.gz"
    seen, rows = set(), []
    with gzip.open(raw_path, "wt") as raw:
        for j in journals:
            sid = j["openalex_id"]
            years = "1900-2026" if j["core"] == "True" else "1980-2026"
            types = "article|review|conference-paper" if j["name"].startswith("CARNEGIE") else "article|review"
            cursor, n = "*", 0
            while cursor:
                d = oa.get("works", filter=f"primary_location.source.id:{sid},publication_year:{years},type:{types}",
                           per_page=200, cursor=cursor, select=FIELDS)
                for w in d["results"]:
                    wid = w["id"].split("/")[-1]
                    if wid in seen:
                        continue
                    seen.add(wid); n += 1
                    ab = abstract_text(w.get("abstract_inverted_index"))
                    b = w.get("biblio") or {}
                    rec = dict(id=wid, doi=(w.get("doi") or "").replace("https://doi.org/", ""), title=w.get("title") or "",
                               year=w["publication_year"], date=w.get("publication_date"), type=w["type"].split("/")[-1],
                               journal=j["openalex_name"], journal_id=sid, core=j["core"] == "True",
                               volume=b.get("volume"), issue=b.get("issue"), pages=page_count(b),
                               abstract=ab if len(ab.split()) >= 40 else "", abstract_words=len(ab.split()),
                               cited_by=w.get("cited_by_count", 0), counts_by_year=w.get("counts_by_year") or [],
                               language=w.get("language"))
                    rec["aer_pp"] = sid == PP_SOURCE and rec["year"] <= 2017 and str(b.get("issue")) == "2"
                    raw.write(json.dumps(rec) + "\n")
                    rows.append({k: rec[k] for k in ("id", "doi", "title", "year", "type", "journal_id", "core", "volume", "issue",
                                                     "pages", "abstract_words", "cited_by", "language", "aer_pp")}
                                | {"has_abstract": bool(rec["abstract"])})
                cursor = d["meta"].get("next_cursor") if d["results"] else None
            print(f"{j['openalex_name'][:50]:50} {years} {n:6}  (cost so far ${oa.cost:.3f})", flush=True)
    with open(DATA / "corpus.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    meta = dict(pulled=today, works=len(rows), with_abstract=sum(r["has_abstract"] for r in rows),
                openalex_calls=oa.calls, openalex_cost_usd=round(oa.cost, 4), raw_file=raw_path.name)
    json.dump(meta, open(DATA / "corpus_meta.json", "w"), indent=2)
    print(meta)


if __name__ == "__main__":
    main()
