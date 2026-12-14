# Pilot, 2026-12-13 to 14

The runs that shaped the prompt. Not used for validation: the audit sample excludes every work here.
Abstract text is removed; `has_abstract` says whether the model saw one.

- `labels_title.tsv`, `labels_abstract.tsv`: 150 works, three styles, title only vs title and abstract (Haiku subagents).
- `v2_*.tsv`: 400 works, four styles (essay added).
- `adj.json`, `adj*_opus.tsv`: 71 hard cases judged blind by Opus, with first pages of full text where open.
- `batch_papers.json`, `batch_results_v2.jsonl`, `batch_results_v3b.jsonl`: 1,000 works through the batch API, four styles then five (the prompt in `scripts/prompt.txt`).
