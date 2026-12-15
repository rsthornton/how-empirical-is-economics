# How empirical is published economics?

**About two thirds of it, today.** In 67 economics journals, the share of research articles built on their own analysis of data rose from 40% in the 1980s to 67% in 2021 to 2026. In the eight core journals that publish throughout, it was under a third in the 1960s and 1970s and is 72% now.

![Empirical share of research articles, 1950 to 2024](results/figures/fig1_headline.png)

*Figure 1. Empirical share of research articles (essays and non-research items left out), five-year centred mean. Shading before 1990: how far the series moves when the labels are calibrated to a stronger model. Circles: Hamermesh's hand counts for AER, JPE and QJE. Bars: Angrist et al.'s unweighted levels as stated in their text.*

**What this is.** A count of every article in 69 economics journals, 221,206 works from 1900 to 2026, each labelled by a language model from its title, journal, year, length and abstract, and checked against published hand counts. It extends Angrist, Azoulay, Ellison, Hill and Lu (2017), who measured the same thing for 1980 to 2015. Everything is open: the data, every model response, the code, and the plan written before any label existed.

**Where to start.**

| If you want to | Read or run |
|---|---|
| The results | [Findings](#findings) and [Figures](#figures), below |
| How it was done, and its limits | [METHODS.md](METHODS.md) |
| What was planned before the data, and every change since | [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) |
| How much the judgement calls matter | [The settings table](#how-the-judgement-calls-move-the-result) |
| Rebuild every number and figure | `scripts/rebuild.sh` (no key, no network, two minutes); see [Reproducing](#reproducing) |

## Findings

**What the words mean.** Articles are sorted by how they make their case, not by topic. **Empirical** means the article's own statistical analysis of data; **theoretical**, a formal mathematical model; **econometric**, new statistical method. Articles that argue in prose, whether theory in words (Coase's "The Nature of the Firm") or description of facts without statistics, are **discursive (essays)**. The headline leaves essays out; the settings count them as theory, or split them by kind.

1. **Empirical work is now about two thirds of published economics research.** Across the 67 journals with articles from 1980, the empirical share of research articles (theory, empirical and econometric methods; essays left out) rose from 40% in the 1980s to 67% in 2021 to 2026. In the eight core journals it rose from 37% to 72%.

   | Years | 67-journal panel | Eight core journals |
   |---|---|---|
   | 1960 to 1979 | | 32% |
   | 1980 to 1989 | 40% | 37% |
   | 1990 to 1999 | 44% | 48% |
   | 2000 to 2009 | 47% | 54% |
   | 2010 to 2015 | 57% | 66% |
   | 2016 to 2020 | 61% | 66% |
   | 2021 to 2026 | 67% | 72% |

2. **The rise holds under every judgement call; the level does not.** Twelve alternative settings move the 1980s share from 26% to 50%, but the rise from the 1980s to the 2020s stays between 20 and 35 points. What counts as empirical, where essays go, how journals are weighted and how works without an abstract are handled each matter for the level. See [the settings table](#how-the-judgement-calls-move-the-result).

3. **From 1993 the labels match human counts.** Against Hamermesh's hand classification of every full-length article in AER, JPE and QJE, this study's empirical share is within 4 points in 1993, 2003, 2011 and 2024 (within 1.5 points in his exact years).

4. **Before about 1990 the series runs low.** In 1963, 1973 and 1983 it sits 6 to 18 points below Hamermesh's counts, and with Angrist et al.'s choices it starts below their stated levels. Neither a broader definition of empirical nor the title-only correction closed that gap. Tests rule out short pieces and the essay category as causes; a stronger model (Claude Opus) closes about half the gap, and labels from the title alone explain part of it in some years. Labels calibrated to Opus are reported as a setting and drawn as the shaded range in the figure; the headline labels were not changed to fit. The tests and what remains unexplained are in METHODS, Limits.

5. **Before 1960 most of what the core journals published was prose (essays),** that is, argument with neither a formal model nor statistical analysis: 96% of research articles in 1900 to 1919 and 62% in 1940 to 1959 (fewer by a stronger model's reading, 78% in 1900 to 1919). Split by kind, early prose is mostly policy, history and method (about 55% to 60%), with descriptive empirical work (13% to 21%) and verbal theory (13% to 24%) in roughly equal measure, so counting them as empirical and theory moves the empirical share by at most 5 points. The share of empirical work among the rest rests on few articles and differs widely between readers, so Figure 1 starts in 1950.

## Figures

Every figure is rebuilt from the committed data by `scripts/rebuild.sh` (vector PDF and PNG in `results/figures/`).

![The mix of research styles](results/figures/fig2_composition.png)

*Figure 2. The mix of research styles among research articles, with prose (discursive) work split by kind: descriptive work in light orange beside the empirical, verbal theory in light blue beside the theoretical, and other prose (policy, history, method, surveys) in yellow. (a) Eight core journals, 1905 to 2024: prose gives way first to formal theory, from the 1930s, and then to statistical empirical work; descriptive prose fades by 1970. (b) The 67-journal panel from 1982.*

![Judgement calls](results/figures/fig3_settings.png)

*Figure 3. The 1980s (open) and 2021 to 2026 (filled) under each judgement call, one changed at a time; dashed lines mark the baseline. The level moves by up to 14 points; the rise, at right, stays between 20 and 35 points.*

![Benchmark against hand counts](results/figures/fig4_benchmark.png)

*Figure 4. This study against Hamermesh's hand counts in his years and journals, with the tests of the early gap: Haiku and Opus relabelling the same works under his own five-method scheme.*

![Journals](results/figures/fig5_journals.png)

*Figure 5. Every journal with at least 30 theoretical, empirical or econometric articles in both periods, 1980 to 1989 (open) and 2021 to 2026 (filled). Core journals in bold. A few journals fell, such as the Journal of Business and Economic Statistics, where methods papers (econometric) replaced applied ones.*

## How the judgement calls move the result

Each row changes one setting from the baseline (broad definition of empirical, essays left out, title-only correction on, articles unweighted, not-research rules on, all works, the 67-journal panel, AER Papers and Proceedings left out). The last row combines Angrist et al.'s own choices.

<!-- settings grid: written by scripts/rebuild.sh from results/settings_grid.md -->
| Change from the baseline | 1980–1989 | 1990–1999 | 2000–2009 | 2010–2015 | 2021–2026 | Rise, 1980s to 2020s |
|---|---|---|---|---|---|---|
| baseline | 40 | 44 | 47 | 57 | 67 | +27 |
| definition=narrow † | 38 (-2) | 41 (-3) | 45 (-2) | 54 (-4) | 64 (-3) | +26 |
| definition=data-only † | 26 (-14) | 29 (-14) | 35 (-12) | 44 (-14) | 52 (-15) | +27 |
| essays=theory | 32 (-8) | 37 (-7) | 42 (-4) | 54 (-4) | 64 (-3) | +32 |
| essays=kinds | 41 (+1) | 44 (0) | 47 (0) | 57 (0) | 67 (0) | +26 |
| correction=off † | 38 (-2) | 41 (-2) | 45 (-2) | 54 (-3) | 65 (-2) | +27 |
| weights=angrist | 32 (-8) | 43 (-1) | 48 (+1) | 61 (+4) | 66 (-1) | +34 |
| rules=off | 39 (-1) | 44 (0) | 47 (0) | 57 (0) | 67 (0) | +28 |
| sample=abstract-only † | 50 (+10) | 52 (+9) | 59 (+12) | 68 (+10) | 71 (+4) | +20 |
| journals=core8 | 37 (-3) | 48 (+4) | 54 (+7) | 66 (+8) | 72 (+5) | +35 |
| pp=in | 40 (0) | 44 (0) | 47 (0) | 58 (0) | 67 (0) | +27 |
| model=opus-calibrated † | 43 (+3) | 41 (-2) | 45 (-2) | 54 (-3) | 65 (-2) | +22 |
| correction=off, essays=theory, weights=angrist (Angrist et al.'s choices) † | 28 (-12) | 37 (-7) | 44 (-2) | 56 (-2) | 63 (-4) | +35 |

Empirical share of research articles, percent; in brackets, the change from the baseline in points. † no title-only correction (it is measured for the broad definition on the full sample only); compare those rows with correction=off.
<!-- end settings grid -->

What the rows say:
- **Definition.** Requiring data analysis to be the main contribution (narrow) costs 2 to 4 points. Counting every paper that builds a formal model and fits it to data as theory (data-only) costs 12 to 15 points at every date: about 12% of research articles since 1980 do both. It is the largest single choice, and it shifts the level without changing the rise.
- **Essays (prose).** Counting all essays as theory, as Angrist et al. did, lowers the early shares most, because essays were common then. Splitting them by kind instead (verbal theory as theory, descriptive work as empirical, the rest out) changes the panel by at most 1 point: the two kinds are about equally common.
- **Works without an abstract.** Keeping only works with an abstract raises the 1980s share by 10 points. Abstracts are missing mostly in 23 journals, largely Elsevier's, before 2016, and those journals are less empirical (labelled 32% empirical in 1980 to 2015, against 58% in the other journals), so this subset is not representative. The title-only correction adds 2 to 3 points.
- **Weights.** Weighting journals by Angrist et al.'s importance weights lowers the 1980s and raises 2010 to 2015: the journals with the largest weights were less empirical than the average journal in the 1980s and more empirical by 2010 to 2015.
- **Model.** Calibrating the labels before 1990 to a stronger model (Claude Opus 5.5, read on a random sample of 2,000 works) raises the 1980s panel by 3 points and the core journals by 9 to 15 points in 1940 to 1979 (to 46% and 41%, with 95% intervals of 36% to 55% and 36% to 46% from the sample's size). Opus reads more early work as empirical and less as essay. Intervals in METHODS. This row has no title-only correction after 1990, hence the small drops there.
- **Rules and AER Papers and Proceedings** change almost nothing.

Any combination can be rerun in a few seconds with no model calls:

```
python3 scripts/13_settings.py --essays theory --weights angrist
python3 scripts/13_settings.py --definition data-only --by year
python3 scripts/13_settings.py --grid          # rewrites the table above
python3 scripts/13_settings.py --help
```

## Related work

The empirical turn in economics is well documented; what this study adds is the length of the series, the breadth of journals and a pipeline anyone can rerun. A search on 2026-12-15 (web, abstracts or full text read for each entry below) found no study that labels every article in a broad set of economics journals from 1900 to the present with a language model and releases it to be rerun, and none that uses OpenAlex to measure method shares.

| Study | Corpus | Method | Relation to this study |
|---|---|---|---|
| Angrist et al. (2017, 2020) | about 135,000 articles, 80 journals, 1980 to 2015 | supervised classifier on titles and abstracts, about 5,000 hand labels | the design this study extends, in time and openness |
| Hamermesh (2013, 2025) | AER, JPE, QJE, one year a decade, 1963 to 2024 | hand coding into five methods | the human benchmark used here |
| De Vroey and Pensieroso (2021) | four top journals, selected years 1970 to 2018 | hand coding: pure theory, theory with measurement, pure measurement | a second hand-coded benchmark with another taxonomy |
| Paldam (2021) | 3,415 papers, 10 general journals, every fifth year 1997 to 2017 | hand coding | theory share falls by 26 points |
| Galiani, Gálvez and Nachman (2025) | 24,273 articles, general journals, 1970 to 2016 | machine learning on text | a style classifier over a shorter window |
| Garg and Fetzer (2025, revised 2026) | 44,852 NBER and CEPR working papers, 1980 to 2023 | GPT-4o-mini on the first 30 pages; open code | the closest use of a language model; working papers, not journals; theoretical and non-empirical work falls from 51% to 28% |
| Goldsmith-Pinkham (2024, 2026); Currie, Kleven and Zwiers (2020) | NBER papers and top journals, from the 1980s | keyword counts | which empirical methods, not how much empirical work |
| Backhouse and Cherrier (2017); Biddle and Hamermesh (2017) | | history; hand coding | read the change as an applied turn, not only an empirical one |

Cherrier (2016) points out that counts in top journals measure prestige more than the volume of empirical work. A measure over all 69 journals speaks to that, and the gap between the core journals and the panel in the first table is one answer.

## Reproducing

**From the committed data, in one command** (no API key, no network, about two minutes):

```
scripts/rebuild.sh
```

It rebuilds every series, correction, check, the settings table and all five figures, and should leave `git status` clean: on 2026-12-15 it reproduced every committed result byte for byte with the local corpus file removed.

**From scratch**, calling OpenAlex and the model again, the steps are below. Requires Python 3.10 or later, `pdftotext` (poppler) for the second reader, and `uv` for the figures. Labels come from the Anthropic Message Batches API.

| Step | Script | Needs | Cost (Dec 2026) |
|---|---|---|---|
| Journals | `01_journals.py` | OpenAlex key | under $0.01 |
| Corpus | `02_corpus.py` | OpenAlex key | $0.11 |
| Audit sample | `03_audit_sample.py` | | |
| Labels | `04_classify.py submit, status, fetch` | Anthropic key | about $8 |
| Series | `06_series.py` | | |
| Title-only test, 4,000 works | `07_title_test.py` | Anthropic key | $0.10 |
| Hamermesh benchmark | `08_benchmarks.py` | | |
| Title-only labels, all works with an abstract | `09_title_all.py` | Anthropic key | about $3.50 |
| Second reader (Opus) | `10_second_reader.py` | Anthropic key | under $1 |
| Corrected series | `11_correct.py` | | |
| Settings | `13_settings.py` | | |
| Tests under Hamermesh's scheme | `14_hamermesh_scheme.py length, submit, status, fetch, score` | Anthropic key | about $3 |
| Opus sample before 1990 | `15_model_sample.py draw, submit, status, fetch, score` | Anthropic key | about $8 |
| Intervals for the calibration | `16_calibration_ci.py` | | |
| Figures | `uv run scripts/17_figures.py` | | |

Keys are read from the environment or the macOS Keychain (`OPENALEX_API_KEY`, `ANTHROPIC_API_KEY`; see `scripts/lib.py`). By default the label scripts call a local proxy; set `ANTHROPIC_BASE=https://api.anthropic.com` to call Anthropic directly. `RUN=v3` selects the first, narrow-definition run.

Every step without a key in the table runs from the committed data alone; `rebuild.sh` runs them in order. The file with abstract text (`local/corpus_*.jsonl.gz`) is not committed, because abstracts belong to their publishers; the steps that send works to a model need it, and `02_corpus.py` rebuilds it, though OpenAlex will have changed since the freeze date. Titles, page counts and every model response are committed, so every label can be inspected.

## Layout

```
README.md, METHODS.md, ANALYSIS_PLAN.md
data/      journals, corpus with titles (no abstracts), raw model responses for every run, parsed labels
results/   series, corrected series, benchmarks, title-only tests, second reader, settings grid, calibration
results/figures/   the five figures, PDF and PNG
scripts/   numbered steps; rebuild.sh (everything from committed data); lib.py (keys, OpenAlex), rules.py (not-research rules), shares.py (the share engine), prompt.txt
pilot/     the runs that shaped the prompt, kept for the record and not used for validation
```

## References

- Angrist, J., P. Azoulay, G. Ellison, R. Hill and S. F. Lu (2017). Economic research evolves: fields and styles. *American Economic Review: Papers and Proceedings* 107(5), 293 to 297.
- Angrist, J., P. Azoulay, G. Ellison, R. Hill and S. F. Lu (2020). Inside job or deep impact? Extramural citations and the influence of economic scholarship. *Journal of Economic Literature* 58(1), 3 to 52. Online appendix, Table A2 (the journal list and weights).
- Hamermesh, D. S. (2013). Six decades of top economics publishing: who and how? *Journal of Economic Literature* 51(1), 162 to 172.
- Hamermesh, D. S. (2025). The demographic and research styles of economics writing. IZA Discussion Paper 17863. Figure 2 is the benchmark used here.
- Backhouse, R. E. and B. Cherrier (2017). The age of the applied economist: the transformation of economics since the 1970s. *History of Political Economy* 49 (supplement), 1 to 33.
- Biddle, J. E. and D. S. Hamermesh (2017). Theory and measurement: emergence, consolidation, and erosion of a consensus. *History of Political Economy* 49 (supplement), 34 to 57.
- Cherrier, B. (2016). Is there really an empirical turn in economics? Institute for New Economic Thinking, blog, 29 September.
- Currie, J., H. Kleven and E. Zwiers (2020). Technology and big data are changing economics: mining text to track methods. *AEA Papers and Proceedings* 110, 42 to 48.
- De Vroey, M. and L. Pensieroso (2021). Grounded in methodology, certified by journals: the rise and evolution of a mainstream in economics. LIDAM/IRES Discussion Paper 2021/15.
- Galiani, S., R. H. Gálvez and I. Nachman (2025). Specialization trends in economics research: a large-scale study using natural language processing and citation analysis. *Economic Inquiry* 63(1), 289 to 329.
- Garg, P. and T. Fetzer (2026). Causal claims in economics. arXiv:2501.06873, version 2.
- Goldsmith-Pinkham, P. (2026). Tracking the credibility revolution across fields. arXiv:2405.20604; NBER Working Paper 35051.
- Paldam, M. (2021). Methods used in economic research: an empirical study of trends and levels. *Economics* 15(1), 28 to 42.
- OpenAlex: Priem, J., H. Piwowar and R. Orr (2022). OpenAlex: a fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833.

## Citing

Thornton, S. (2026). *How empirical is published economics?* Code and data, corpus frozen 2026-12-14. Please also cite Angrist et al. (2017, 2020), whose journal list and weights this uses, and OpenAlex.

## Licence

Code under the MIT License; data, results, figures and text under CC BY 4.0. Material from others keeps its own terms. Details in [LICENSE](LICENSE).
