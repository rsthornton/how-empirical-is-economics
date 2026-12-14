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
- 2026-12-15, validation. The one-person hand audit of 100 works is dropped (Shingai: a hand audit cuts against the point of an automated, rerunnable measure). In its place, all fixed before their results were seen:
  1. Published human labels as the benchmark: Hamermesh (2025, IZA DP 17863, Figure 2), every full-length article in AER, JPE and QJE in 1963, 1973, 1983, 1993, 2003, 2011 and 2024, hand-classified into five methods. The figure gives no table; values are read from the bars, about ±1.5 points. Compared with this study's labels for the same three journals within a year either side.
  2. Title-only test: 4,000 works from 2016 on, with abstracts, from the 23 journals that lack abstracts before 2016, labelled again with the abstract hidden (`scripts/07_title_test.py`).
  3. A stronger model (Claude Opus) as an independent second reader of the 100-work audit sample, with full text where it is open.
  What is lost: no human label on works drawn from this corpus. What is claimed changes accordingly: agreement with published human classifications at the level of shares, not accuracy per paper.
- 2026-12-15, definition of empirical, decided before rerunning. The first full run (prompt `scripts/prompt_v3.txt`, labels `data/labels_raw_v3.jsonl.gz`) called a work empirical only when testing or estimating on data was its main contribution. Against Hamermesh's hand counts for AER, JPE and QJE it agreed within about 5 points from 1993 and fell 6 to 19 points short before 1990, where works that build a model and fit it to data are common; Angrist et al.'s unweighted series shows the same shortfall. Both benchmarks count any substantive own analysis of data as empirical. The headline now uses that definition (`scripts/prompt.txt`, run v4), applied to the whole corpus once, with no further tuning. Each work also gets `model_and_data`, so the narrow series (empirical, not model and data) can be rebuilt from the same run. The v3 labels stay in the repo as a second series.
- 2026-12-15, works without an abstract. The title-only test found that, for the 23 journals that lack abstracts before 2016, titles alone give an empirical share 7.7 points below the abstract-based one (84% agreement, 3,998 works, prompt v3). It is rerun with the v4 prompt, and its confusion table is used to correct the shares of works without an abstract in those journals; corrected and uncorrected series are both reported.
- 2026-12-15, after the v4 run. The broader definition moved the AER, JPE and QJE shares before 1990 by under 2 points (1963: 29.6% with essays left out, against Hamermesh's 47.5%; 1983: 31.2% against 37.5%), so the definition was not the cause of the early gap; from 1993 the v4 labels are within about 4 points of Hamermesh. The early gap is reported as a limit, not tuned further. Likely sources, none tested on human labels here: comments and notes that Hamermesh's full-length count leaves out; works labelled from the title alone; and where the essay boundary falls in early decades.
- 2026-12-15, the title-only correction, decided before its results. Every work that has an abstract (95,650) is labelled again with the abstract hidden (v4 prompt). The confusion between the two labels, measured by stratum (journals that lack abstracts before 2016 vs the rest, crossed with four periods: before 1980, 1980 to 1999, 2000 to 2015, 2016 on), corrects the shares of the works without an abstract in the same stratum. This replaces the 23-journal correction above; the 4,000-work test stays as a check.
- 2026-12-15, tests of the early gap, run after the results were seen and reported as tests, not used to change the labels: matching his article counts by length; relabelling his journals and years under his own scheme with Haiku 5.5 (all years) and Opus 5.5 (1963, 1973, 1983); splitting by abstract. Results in METHODS, Limits. A journal set `top3` (AER, JPE, QJE) was added to the share engine for these checks.
- 2026-12-15, model calibration before 1990, fixed before it is run. Claude Opus 5.5 labels a random sample of 2,000 works published before 1990 (in scope: the panel's 1980s and the core journals before 1980; AER Papers and Proceedings and rule hits excluded), 250 in each of eight strata: 1900 to 1939, 1940 to 1959, 1960 to 1979, 1980 to 1989, each split by whether the work has an abstract. Same prompt and inputs as the main run, effort medium, seed 20261215 (`scripts/15_model_sample.py`). In each stratum the pairs give P(Haiku label | Opus label); Haiku's counts before 1990 are unfolded through it, as for the title-only correction, to estimate what Opus would have said with the same inputs. This is a setting, `model=opus-calibrated`; it replaces the title-only correction (both cannot be chained, as that correction is estimated on Haiku), and leaves 1990 on unchanged. The headline stays Haiku with the title-only correction; the calibrated series is reported beside it and drawn as a band before 1990. The 1983 gap that Opus did not close in the Hamermesh test stays listed as unexplained whatever this shows.
- 2026-12-15, essays by kind, fixed before it is run. "Essay" names a form (neither a formal model nor the work's own statistical analysis of data), so it holds verbal theory and descriptive empirical work alike, which a reader can take for a flaw in the taxonomy. Every work labelled essay in run v4 (27,973) is labelled again by Haiku 5.5, with the same inputs, into one of four kinds: verbal theory; descriptive empirical (measurement, compiled data, tables, case studies, institutional description, without statistical analysis); survey; policy, history or method (`scripts/18_essay_kinds.py`). Claude Opus 5.5 labels a random sample of 450 of them (150 before 1940, 150 in 1940 to 1979, 150 from 1980; seed 20261215) as a check; agreement is reported, not used to correct. New value of the setting `essays`: `kinds`, where verbal theory counts as theoretical, descriptive empirical as empirical, and surveys and policy, history or method stay out. Within each journal and period the (corrected) essay count is split in the proportions of the kinds observed there. The headline stays `essays=out`. The docs call the category "discursive (essay)" and say that "empirical" means quantitative and "theoretical" means formal.
