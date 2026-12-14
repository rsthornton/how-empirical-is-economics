# Analysis plan

Written 2026-12-14, before any full-corpus label exists. Changes after this date are listed at the end with their reason.

## Question
What share of published research in economics is empirical rather than theoretical, and how has it changed from 1900 to 2026?

## Corpus
- Panel: the 69 economics journals of Angrist et al. (2020), JEL online appendix, Table A2, resolved to OpenAlex (`data/journals.csv`), 1980 to 2026.
- Long run: the eight journals that publish throughout (AER, JPE, QJE, EJ, Econometrica, REStud, REStat, Economica), 1900 to 2026.
- OpenAlex types article and review, frozen on the date in `data/corpus_meta.json`.
- AER Papers & Proceedings (the May issue to 2017) is flagged and left out of the main series; reported as a check.

## Labels
Five styles from title, journal, year, page count and abstract where OpenAlex has one: theoretical, empirical, econometric, essay, not_research. Prompt in `scripts/prompt.txt`; model and prompt hash recorded with every raw response. Rules in `scripts/rules.py` override the model to not_research.

## Series
1. Headline: empirical share of research articles, essays left out: empirical / (theoretical + empirical + econometric), by year, unweighted.
2. Angrist-comparable: empirical / (all research articles), essays counted with theory.
3. Essay share of research articles, by year.
4. Weighted: each journal weighted by its importance weight from Table A2 (Angrist's citation-based weight), for comparison with their weighted series. Article-level citation weighting is reported only as a check: OpenAlex gives yearly citation counts only from 2012.
5. Long-run series over the eight core journals, 1900 to 2026, reported separately from the panel.
6. Each series also by journal, so no single journal drives a trend unseen.

## Missing abstracts
Every work is marked by whether it had an abstract. Each series is reported three ways: all works; works with an abstract only; works without one. Low-confidence labels on works without an abstract are a reported group, not hidden.

## Validation
- Human audit: 100 works drawn on 2026-12-14 (`data/audit_sample.csv`, seed in `scripts/03_audit_sample.py`), 20 per period, none from the pilot that shaped the prompt. Labelled by a person who has not seen the model's labels. Reported: agreement, the confusion table, and agreement by period and by abstract.
- Correction: shares corrected for misclassification estimated on the audit (prediction-powered inference); corrected and raw shares both reported, with confidence intervals.
- Benchmark: the 1980 to 2015 series against Angrist et al.'s published figures. A difference in level is reported, not tuned away.

## Not claimed
- That a label is right for any single paper.
- That the essay boundary matches Angrist's: their classifier had three styles.
- That OpenAlex's coverage equals EconLit's.

## Changes after 2026-12-14
None yet.
