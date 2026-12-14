"""Make the human audit sheet: the 100 sampled works, with no model label on it.

Out: local/audit_sheet.csv (has abstract text, so it stays local). Fill the column `human_style` with one of
theoretical, empirical, econometric, essay, not_research, reading the full text where the link opens it.
Save the filled sheet as data/audit_labels.csv with only the columns id and human_style.
"""
import csv, gzip, json
from lib import DATA, LOCAL


def main():
    want = {r["id"]: r for r in csv.DictReader(open(DATA / "audit_sample.csv"))}
    raw = sorted(LOCAL.glob("corpus_*.jsonl.gz"))[-1]
    rows = []
    with gzip.open(raw, "rt") as f:
        for line in f:
            w = json.loads(line)
            if w["id"] in want:
                rows.append(dict(id=w["id"], year=w["year"], journal=w["journal"], title=w["title"], pages=w["pages"] or "",
                                 link=f"https://doi.org/{w['doi']}" if w["doi"] else f"https://openalex.org/{w['id']}",
                                 abstract=w["abstract"], human_style="", note=""))
    rows.sort(key=lambda r: (r["year"], r["id"]))
    with open(LOCAL / "audit_sheet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "rows ->", LOCAL / "audit_sheet.csv")


if __name__ == "__main__":
    main()
