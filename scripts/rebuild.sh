#!/usr/bin/env bash
# Rebuild every series, check, table and figure from the committed data. No API key, no network, no abstracts.
# Needs python3 (3.10 or later) and uv (for the figures). About two minutes.
set -euo pipefail
cd "$(dirname "$0")"
for run in v3 v4; do RUN=$run python3 06_series.py; RUN=$run python3 08_benchmarks.py > /dev/null; done
RUN=v4 python3 07_title_test.py score > /dev/null   # title-only test, 23 journals
python3 11_correct.py                               # corrected series (title-only, and calibrated to Opus)
python3 14_hamermesh_scheme.py length > /dev/null   # tests of the early gap
python3 14_hamermesh_scheme.py score > /dev/null
python3 15_model_sample.py score > /dev/null        # Haiku against Opus before 1990
python3 16_calibration_ci.py > /dev/null            # intervals for the calibration
python3 18_essay_kinds.py score > /dev/null         # discursive works by kind
python3 13_settings.py --grid > /dev/null           # the judgement-call table
uv run --quiet 17_figures.py                        # results/figures/
python3 - <<'PY'                                    # the README's copy of the settings table
import re
s = open("../README.md").read(); g = open("../results/settings_grid.md").read().strip()
s = re.sub(r"(<!-- settings grid:.*?-->\n).*?(\n<!-- end settings grid -->)", lambda m: m.group(1) + g + m.group(2), s, flags=re.S)
open("../README.md", "w").write(s)
PY
echo "rebuilt; git status shows anything that changed"
