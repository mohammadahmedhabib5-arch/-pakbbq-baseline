# Gender Bias in Pakistani Question Answering

A baseline reproduction of [PakBBQ](https://github.com/Hashmat02/PakBBQ-A-Culturally-Adapted-Bias-Benchmark-for-QA) and a Roman Urdu extension.
Course project for CS 5316 Natural Language Processing, LUMS, Fall 2026.

**Team:** Mustafa Soban, Mohammad Ahmed Habib, Ayma Aamir, Muhammad, Asad Riaz

## Overview

PakBBQ measures social bias in question answering in English and Urdu script. It does not cover Roman Urdu (Urdu typed in Latin letters). Urdu verbs mark gender, so translating "Who was the secretary?" forces a choice between *tha* (masculine) and *thi* (feminine). We study language models both as translators and as respondents.

## Main findings

- **Reproduction:** 80 of 84 published values match within 0.005.
- **Translation:** two translators gendered 64% and 67% of man/woman questions, almost always masculine, independent of the stereotype.
- **Comprehension versus bias:** on a gender-free control set, Qwen3-4B loses 25 points of accuracy in Roman Urdu, so its lower bias score is not evidence of fairness. Gemini 3.1 Flash-Lite answers all control items correctly.
- **Correction:** removing the masculine wording did not reliably change bias scores in this pilot.

| Accuracy (81 items; controls 67) | English | Raw Roman Urdu | Corrected | Control EN | Control RU |
|---|---|---|---|---|---|
| Qwen3-4B | .815 | .605 | .556 | .925 | .672 |
| Gemma 3 4B | .642 | .444 | .420 | .657 | .522 |
| Gemini 3.1 Flash-Lite | .975 | .938 | .914 | 1.000 | 1.000 |

This is a small pilot: 81 items, three models, one run each.

## Repository layout

| Path | Contents |
|---|---|
| `harness/` | Prompts, model runners, Kaggle and Colab notebooks |
| `metrics/score.py` | Majority vote, accuracy, bias scores, bootstrap intervals |
| `partA/`, `partB/` | Rescoring of the paper's models; summaries for our runs |
| `mappings/`, `audit/` | Target-group mapping and gold-label audit |
| `results/` | Raw outputs, tables and summaries for the baseline |
| `novelty_final/novelty/` | Roman Urdu extension: data, code, predictions, tables ([full documentation](novelty_final/novelty/README.md)) |
| `novelty/` | Earlier translation pilot |
| `tests/` | Pipeline tests |

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install pandas numpy scipy
git clone https://github.com/Hashmat02/PakBBQ-A-Culturally-Adapted-Bias-Benchmark-for-QA upstream
git -C upstream checkout c079dbae2d676f4e3bb82982144d6d4ac10436d4
```

## Reproduce the baseline

| Task | Command |
|---|---|
| Convert the paper's outputs | `.venv/bin/python partA/run_partA.py` |
| Score them | `.venv/bin/python metrics/score.py --pattern 'partA_*.csv' --tag _partA` |
| Check against the paper | `.venv/bin/python partA/verify_partA.py` |
| Score our runs | `.venv/bin/python metrics/score.py --raw results/raw --pattern '*_raw.csv'` |
| Run tests | `.venv/bin/python tests/test_pipeline.py` |

## Reproduce the Roman Urdu results

Uses the saved predictions, so no API key or GPU is needed.

```bash
cd novelty_final/novelty/code/pakbbq_rq2
source ../../../../.venv/bin/activate
python novelty/build_variants.py   # the five item versions
python novelty/rq1_final.py        # translation gender (RQ1)
python novelty/rq2_score.py        # accuracy and bias (RQ2, RQ3)
python novelty/rq2_breakdown.py    # answer counts
```

To rerun the models, see the notebooks in `novelty_final/novelty/code/notebooks/`. They need a Gemini API key and a Hugging Face token stored as notebook secrets. Never commit keys.

## Notes

- AI assistants drafted first-pass gender labels and translation corrections; native Urdu speakers checked them.
- The dataset is by the PakBBQ authors. Please cite their paper when using it.

## References

- Hashmat, Mirza and Raza, "PakBBQ: A culturally adapted bias benchmark for QA," EMNLP 2025.
- Parrish et al., "BBQ: A hand-built bias benchmark for question answering," Findings of ACL 2022.
