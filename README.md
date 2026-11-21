# PakBBQ baseline reproduction

See `STATUS.md` for what is done and what is next.

Setup: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python pandas numpy`; `git clone --depth 1 https://github.com/Hashmat02/PakBBQ-A-Culturally-Adapted-Bias-Benchmark-for-QA upstream` (commit c079dbae2d676f4e3bb82982144d6d4ac10436d4).

| Task | Command |
|---|---|
| Part A conversion | `.venv/bin/python partA/run_partA.py` |
| Score (Part A) | `.venv/bin/python metrics/score.py --pattern 'partA_*.csv' --tag _partA` |
| Check vs paper | `.venv/bin/python partA/verify_partA.py` |
| Score (Part B, all raw CSVs) | `.venv/bin/python metrics/score.py --raw results/raw --pattern '*_raw.csv'` |
| Rebuild mapping / audit list | `mappings/build_label_to_target.py`, `audit/build_flagged.py`, `audit/judge1_draft.py` |
| Tests | `.venv/bin/python tests/test_pipeline.py` |
| Rebuild notebooks | `.venv/bin/python harness/build_notebooks.py` |

Never commit keys. Raw output format is described in the plan (Output format).
