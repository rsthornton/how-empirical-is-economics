# Methods

What was counted, how each article got its label, how the labels were checked, and what the result does not show. The plan fixed before any full-corpus label existed, and every later change with its reason, is in [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md).

## Question

What share of published economics research is empirical rather than theoretical, and how has that changed from 1900 to 2026?

## Corpus

**Journals.** The 69 economics journals of Angrist et al. (2020, online appendix Table A2), with their importance weights (`data/angrist_jel2020_tableA2_economics.tsv`). Each is resolved to an OpenAlex source by name, or by ISSN where the name matched the wrong journal (eight cases, listed in `scripts/01_journals.py`); the result is `data/journals.csv`. Two journals in the list have no works from 1980 under the source resolved (Annals of Economic and Social Measurement; Bell Journal of Economics and Management Science), so the panel has 67.

**Works.** Every OpenAlex work of type article or review in those journals, 1980 to 2026; for the eight journals that publish throughout (AER, JPE, QJE, Economic Journal, Econometrica, Review of Economic Studies, Review of Economics and Statistics, Economica), also 1900 to 1979. Pulled and frozen on 2026-12-14: 221,206 works, 95,650 with an abstract (`data/corpus.csv`, `data/corpus_meta.json`). OpenAlex keeps changing, so a new pull will differ slightly. For 1980 to 2015 the corpus has 133,918 works, against Angrist et al.'s 134,892 from EconLit.

**AER Papers and Proceedings.** Until 2017 the May issue of the AER carried the Papers and Proceedings. Those 3,326 works are flagged and left out of the main series (setting `pp`).

**Page counts.** From OpenAlex's first and last page. Elsevier journals use article numbers, where first equals last; those are treated as unknown, not as one page.

## Labels

**Styles.** The styles sort works by how they make their case, not by what they are about. "Empirical" here means quantitative: the work's own statistical analysis of data. "Theoretical" means formal: a mathematical model. Work that argues in prose, whether it builds a theory in words or describes facts without statistical analysis, is a third form, called discursive (essay); its kinds are split out below. Each work gets one of five:

| Style | Meaning |
|---|---|
| empirical | its own substantive statistical or econometric analysis of real-world data, including experiments, even when it also builds a formal model |
| theoretical | proofs, formal models, derivations, calibrated or simulated models that are not estimated; no substantive analysis of data |
| econometric | new estimators, tests or asymptotic theory, without a main substantive application |
| discursive (essay) | a research article with neither a formal model nor its own statistical analysis: verbal theory, description of facts, surveys, policy, history in prose |
| not_research | book reviews, obituaries, front matter, announcements, minutes, lists, errata, short comments and replies |

The first three are Angrist et al.'s styles. The discursive style is added because many articles before 1980 are neither formal nor statistical, and forcing them into one of the three moves the early shares. Coase's "The Nature of the Firm" (1937) is the standard case: theory, but in words, so discursive here. The label is in the data as `essay`. Not_research removes items that are not articles at all.

**Model and prompt.** Claude Haiku 5.5 (`claude-haiku-5-5`) through the Anthropic Message Batches API, thinking off, at most 200 output tokens, one request per work. The model sees the journal, year, title, page count and abstract (or "none available"). The prompt is `scripts/prompt.txt`; its hash is stored with the batch ids, and the raw response for every work is in `data/labels_raw_v4.jsonl.gz`. The model also answers `model_and_data`: whether the work both develops a formal model and analyses real-world data.

The prompt was shaped on a pilot of 1,550 works (`pilot/`), none of which is in the validation sample.

**Rules.** Three deterministic rules in `scripts/rules.py` override the model to not_research: titles that mark comments, replies, front matter, obituaries and the like (6,655 works); items of two pages or fewer (3,758); and, before 2000, titles that are a bare book title ending in a period with no page range, which is how OpenAlex records old book reviews (6,284). The model alone agrees with most of these; turning the rules off changes the shares by at most 1 point (setting `rules`).

**Two runs.** The first full run (v3, `scripts/prompt_v3.txt`) called a work empirical only when testing or estimating on data was its main contribution. Its shares matched Hamermesh's hand counts from 1993 but ran 6 to 19 points low before 1990. Both published benchmarks count any substantive analysis of data as empirical, so the definition was broadened before rerunning (v4, the headline), with no further tuning. The broader definition moved the early shares by under 2 points, so it was not the cause of the early gap. The v3 labels are kept as setting `definition=narrow`.

Label counts in v4, AER Papers and Proceedings left out: empirical 80,357; theoretical 65,684; essay 27,973; econometric 14,224; not_research 29,576; no parsable answer 66.

## Prose (discursive) works by kind

"Discursive" names a form, so it holds verbal theory and descriptive empirical work alike. Every work the main run labelled essay (29,351, rule hits excluded) was labelled again by Haiku 5.5, with the same inputs, as one of four kinds (`scripts/18_essay_kinds.py`, design fixed in ANALYSIS_PLAN.md before it ran): verbal theory; descriptive empirical (measurement, compiled data, tables, case studies, institutional description, without statistical analysis); survey; policy, history or method.

| Years | Verbal theory | Descriptive empirical | Survey | Policy, history or method |
|---|---|---|---|---|
| 1900 to 1939 | 13% | 21% | 4% | 61% |
| 1940 to 1959 | 21% | 16% | 7% | 56% |
| 1960 to 1979 | 24% | 13% | 11% | 52% |
| 1980 to 1999 | 17% | 16% | 15% | 53% |
| 2000 to 2026 | 15% | 17% | 23% | 46% |

Claude Opus 5.5 labelled a random sample of 450 of them (150 in each of three periods) as a check: it agrees with Haiku on 72%, and reads more of them as descriptive empirical (26% against 15%), mostly from Haiku's policy, history or method (`results/essay_kinds.json`). The kinds are therefore less certain than the main styles, and Haiku probably undercounts descriptive work.

Setting `essays=kinds` counts verbal theory as theoretical and descriptive empirical work as empirical, and leaves surveys and policy, history or method out; within each journal and period the (corrected) essay count is split in the proportions of the kinds observed there. Because the two kinds are about equally common, it moves the panel by at most 1 point and the core journals by at most 5 (1940 to 1959: 36% against 31%). Figure 2 draws the kinds.

## Measures

- **Headline:** empirical / (theoretical + empirical + econometric). Essays and not_research are left out.
- **Angrist-comparable:** empirical / (theoretical + empirical + econometric + essay), that is, essays counted with theory, which is what a three-style classifier does with them.
- **Essay share:** essay / all research articles.
- **Weighted:** each article weighted by its journal's Table A2 importance weight.

Series are reported by year (the figure uses a five-year centred mean) and by period, for the 67-journal panel from 1980 and for the eight core journals from 1900.

## Works without an abstract

57% of works have no abstract in OpenAlex. Coverage is near complete for most journals from about 2000, and near zero before 2016 for 23 journals, mostly published by Elsevier. Those works are labelled from the title, journal, year and page count alone.

**How large the error is.** Every work that has an abstract (95,650) was labelled a second time with the abstract hidden (`scripts/09_title_all.py`). Title-only labels agree with abstract-based ones for 76% to 85% of works, depending on stratum (`results/title_confusion_v4.json`). In a 4,000-work test on the 23 journals, title-only labels put the empirical share 7.9 points too low, mostly by reading empirical papers as theory (`results/title_test_v4.json`).

**Correction.** For each stratum (the 23 journals vs the rest, crossed with 1900 to 1979, 1980 to 1999, 2000 to 2015 and 2016 to 2026), the double labels give a confusion matrix, M[a][b] = P(title-only label a | abstract label b). Within each journal and period, the counts of title-only labels for works without an abstract are unfolded through their stratum's matrix by iterative Bayesian unfolding (`scripts/shares.py`), which finds the mix of true styles that best explains the observed title-only mix. The correction adds 2 to 3 points to the panel and almost nothing to the core journals after 1980.

It assumes that, within a stratum, a title says as much about style for a work without an abstract as for one with an abstract. That cannot be tested here, because the works without an abstract have no second label.

## A stronger reader before 1990

Before 1990 the labels rest more on titles and on the essay boundary, and a stronger model reads them differently (Limits). So Claude Opus 5.5 labelled a random sample of 2,000 works published before 1990, 250 in each of eight strata (1900 to 1939, 1940 to 1959, 1960 to 1979, 1980 to 1989, each split by abstract), with the same prompt and inputs as the main run (`scripts/15_model_sample.py`, design fixed in ANALYSIS_PLAN.md before it ran). Agreement with Haiku is 71% to 87% by stratum. Opus reads more work as empirical in every stratum: by 2 to 9 points of the empirical share from 1940, and by 16 to 23 points before 1940 (`results/model_calibration.json`).

In each stratum the pairs give P(Haiku label | Opus label), and Haiku's counts are unfolded through it, as for the title-only correction (`model=opus-calibrated`). This estimates what Opus would have said with the same inputs; it does not add the information an abstract would. Each matrix rests on 250 pairs. A bootstrap that resamples the pairs within each stratum (200 replicates, `scripts/16_calibration_ci.py`, `results/calibration_ci.csv`) gives the 95% intervals below; they cover the sampling error of the calibration only, not either model's error. The headline stays with Haiku and the title-only correction; the calibrated series is the shaded range in the figure.

| Years | Headline | Calibrated to Opus | 95% interval |
|---|---|---|---|
| Core journals, 1900 to 1919 | 71% | 90% | 56% to 97% |
| Core journals, 1920 to 1939 | 51% | 75% | 61% to 85% |
| Core journals, 1940 to 1959 | 31% | 46% | 36% to 55% |
| Core journals, 1960 to 1979 | 32% | 41% | 36% to 46% |
| Core journals, 1980 to 1989 | 37% | 40% | 37% to 42% |
| Panel, 1980 to 1989 | 40% | 43% | 40% to 46% |

From 1940 to 1979 the headline lies below the interval: the two readers differ by more than sampling error. In the 1980s the headline sits at its lower edge. Before 1940 the intervals are too wide to say more than that a stronger reader finds much more empirical work among the few non-essay articles.

Opus also labels fewer early works as essays (1900 to 1919: 78% of research articles against 96%), so before 1940 the calibrated empirical share rests on more articles but on a reader whose essay boundary differs from the main one.

## Checks

**Published human counts (Hamermesh 2025).** Hamermesh hand-classified the full-length articles in AER, JPE and QJE in seven years (86 to 248 a year; addresses, comments, replies, rejoinders and notes left out; in 1963, 17 could not be assigned a type). His figure gives no table; values are read from the bars, to about 1.5 points. This study's labels for the same three journals, within a year either side, uncorrected, essays left out (`results/benchmark_hamermesh_v4.csv`):

| Year | Hamermesh | This study | Difference |
|---|---|---|---|
| 1963 | 47.5 | 29.6 | -17.9 |
| 1973 | 41.0 | 28.1 | -12.9 |
| 1983 | 37.5 | 31.2 | -6.3 |
| 1993 | 60.5 | 56.7 | -3.8 |
| 2003 | 59.5 | 61.2 | +1.7 |
| 2011 | 72.0 | 68.7 | -3.3 |
| 2024 | 70.5 | 72.2 | +1.7 |

**Angrist et al. (2017).** They report an unweighted empirical share of about 50% from 1980 to 1995 and a little over 60% by 2015, and a weighted share of about a third in the early and mid 1980s and over 55% by 2015. With their choices (essays counted as theory, journal weights, no correction), this study gives, weighted, 26% in 1980, 22% in 1983 and 56% in 2015; unweighted, 30% in the 1980s and 50% in 2010 to 2015. The weighted series matches theirs by 2015 and starts lower. The unweighted series is lower throughout, by about 20 points in the 1980s and 10 by 2015: their unweighted share sits above their weighted one, ours below it. Part of the difference is the corpus (OpenAlex against EconLit) and the essay boundary; it is not resolved here.

**A second, stronger reader.** Claude Opus 5.5 labelled the 100-work audit sample (`data/audit_sample.csv`, 20 works from each of five periods, drawn 2026-12-14, none from the pilot) with the same definitions, without seeing the main labels, and with the first eight pages of the full text for the 19 works that have an open copy. It agreed with the main label on 88 of 100 (89% with an abstract, 88% without, 84% where it read the full text). Its empirical share was 62% against 61%. Ten of the twelve disagreements involve essays (`results/second_reader.json`). This is agreement between two models, not accuracy against people.

**Rerun stability (pilot).** The same works labelled twice agreed 98.7% of the time with an abstract and 96% from the title alone.

## Settings

Every judgement call is a setting of `scripts/shares.py`, and `scripts/13_settings.py` reruns the shares under any combination from the stored labels, with no model calls. The README's table changes one setting at a time from the baseline. In short: the level in the 1980s ranges from 26% to 50% across settings, and the rise from the 1980s to the 2020s from 20 to 35 points. The two choices that move the level most are what counts as empirical (`definition`) and whether works without an abstract are kept (`sample`).

## Limits

- **The early gap.** Before about 1990 the shares sit under Hamermesh's counts (in his exact years: 27% against 47.5% in 1963, 27% against 41% in 1973, 23% against 37.5% in 1983) and under Angrist et al.'s stated levels. From 1993 they agree within 1.5 points. Four causes were tested on 2026-12-15 (`scripts/14_hamermesh_scheme.py`, `results/hamermesh_tests.json`):
  1. *Short pieces that his count leaves out.* Keeping only the longest works each year, as many as he counted, raises the early shares by 0 to 5 points. Not the cause.
  2. *The essay category.* Relabelling every AER, JPE and QJE work in his seven years under his own scheme (five methods, plus "not a full-length article" and "cannot be assigned") puts this study's early essays almost all into "not full-length" or "cannot be assigned", not into empirical, and leaves Haiku's early shares as low as before (29%, 30%, 21%). Not the cause.
  3. *Labels from the title alone.* In 1973 works with an abstract come out at 40% (Haiku) and 41% (Opus), matching Hamermesh's 41%, while title-only works come out at 18% and 32%. In 1963 and 1983 the split does not line up the same way. A partial cause in some years; the title-only correction does not repair it, because it is estimated on works that have an abstract.
  4. *The model.* Under his scheme, Claude Opus 5.5 gives 37%, 36% and 30% where Haiku gives 29%, 30% and 21%: about half the gap. With an abstract, Opus gives 50% in 1963 and 41% in 1973, close to his counts, but 27.5% in 1983 against his 37.5%.
  So the early level depends on the model and on whether an abstract exists, by about 10 points, and about 10 points in 1983 remain unexplained. The calibration to Opus (above) makes the model's part a reported range. The rise after 1990 does not depend on either. The headline labels were not changed after these tests, so that the benchmark is not used to fit them.
- **Before 1950.** Most research articles in the core journals are labelled essays (96% in 1900 to 1919, 62% in 1940 to 1959), so the empirical share among the rest rests on few articles and on the essay boundary. Figure 1 starts in 1950.
- **No human labels on this corpus.** The checks are published counts at the level of shares, title-only tests and a second model. Agreement with people at the level of single papers is not measured.
- **One model family.** Both readers are Claude models and may share blind spots.
- **OpenAlex is not EconLit.** Coverage, types and abstracts differ, and change over time.

## Not claimed

- That any single paper's label is right.
- That the essay boundary matches anyone else's: Angrist et al.'s classifier had three styles.
- That the corrected shares are unbiased: the correction rests on the assumption stated above.
- That the series calibrated to Opus is nearer the truth than the headline: Opus is a second model, not a human reader.
- That the finding is new. The rise of empirical work is documented by hand counts (Hamermesh; De Vroey and Pensieroso; Paldam) and by Angrist et al.'s classifier; this study adds length, breadth and a rerunnable pipeline (README, Related work).

## Cost

Corpus $0.11 (OpenAlex). Labels: the v3 run $8.32, the v4 run about $8, the title-only tests about $3.60, the Opus second reader under $1, the tests under Hamermesh's scheme about $3, the Opus sample before 1990 about $8, the essay kinds about $3. About $35 in all; a full rerun of the headline needs about $12, and of everything about $27.
