"""Resolve the economics journal list (Angrist et al. 2020, JEL online appendix, Table A2) to OpenAlex sources.

In:  data/angrist_jel2020_tableA2_economics.tsv  (name, first year indexed, importance weight)
Out: data/journals.csv
"""
import csv
from lib import DATA, OpenAlex

# Name search picks the wrong source for these; resolve by ISSN instead (checked by hand, 2026-12-14).
ISSN = {
    "JOURNAL OF INTERNATIONAL ECONOMICS": "0022-1996",
    "JOURNAL OF LAW & ECONOMICS": "0022-2186",
    "INTERNATIONAL ECONOMIC REVIEW": "0020-6598",
    "JOURNAL OF INDUSTRIAL ECONOMICS": "0022-1821",
    "ECONOMIC THEORY": "0938-2259",
    "EXPERIMENTAL ECONOMICS": "1386-4157",
    "OXFORD ECONOMIC PAPERS-NEW SERIES": "0030-7653",
    "CARNEGIE-ROCHESTER CONFERENCE SERIES ON PUBLIC POLICY": "0167-2231",
}
# The eight journals that publish throughout 1900-1979: the long-run series uses only these.
CORE = {"AMERICAN ECONOMIC REVIEW", "JOURNAL OF POLITICAL ECONOMY", "QUARTERLY JOURNAL OF ECONOMICS", "ECONOMIC JOURNAL",
        "ECONOMETRICA", "REVIEW OF ECONOMIC STUDIES", "REVIEW OF ECONOMICS AND STATISTICS", "ECONOMICA"}


def main():
    oa = OpenAlex()
    rows = []
    for line in open(DATA / "angrist_jel2020_tableA2_economics.tsv"):
        name, first, weight = [x.strip().replace("\x0c", "") for x in line.rstrip("\n").split("\t")]
        if name in ISSN:
            cands = oa.get("sources", filter=f"issn:{ISSN[name]}", select="id,display_name,issn_l,works_count")["results"]
            method = "issn"
        else:
            cands = oa.get("sources", search=name.title(), select="id,display_name,issn_l,works_count,type", per_page=5)["results"]
            cands = sorted((c for c in cands if c.get("type") == "journal"), key=lambda c: -c["works_count"])
            method = "name search"
        c = cands[0] if cands else None
        rows.append(dict(name=name, first_year=first, importance=weight, core=name in CORE,
                         openalex_id=c["id"].split("/")[-1] if c else "", openalex_name=c["display_name"] if c else "",
                         issn_l=(c or {}).get("issn_l") or "", match=method if c else "none"))
        print(f"{name[:45]:45} -> {rows[-1]['openalex_name']} ({rows[-1]['match']})")
    with open(DATA / "journals.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} journals, {sum(1 for r in rows if r['openalex_id'])} matched; OpenAlex cost ${oa.cost:.4f}")


if __name__ == "__main__":
    main()
