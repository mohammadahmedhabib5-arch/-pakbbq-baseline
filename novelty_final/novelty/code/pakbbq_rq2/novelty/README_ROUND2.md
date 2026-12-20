# Round 2: what changed and how to run it

## Inputs now final
- `data/check_corrections.csv`: native-speaker sign-off (Ayma). "Minimal edits" rule: only gender cues and real errors fixed;
  everyday words kept as in the raw translation. Relative to the provisional run, only 3 questions changed
  (4949, 5009: "(irrational)" removed; 7220: "(self-starter hone)" removed).
- `translations_round2.csv`: control set in Roman Urdu (67 items), fixed: Gemini rendered "the person" as "aadmi" (man)
  in 51 items and made both people feminine in 8295; all became "shakhs". Then reviewed by a teammate (14 further edits,
  `data/check_control_reviewed.csv`). The unedited Gemini output is kept as `translations_round2_unedited.csv`.

## Code changes
- `build_variants.py`: also writes `control_en` (English control, needed as the comprehension reference for each model).
- `rq2_score.py`: vectorised bootstrap (full 1,000-resample run takes under a minute); paired differences now use only the
  items both variants share (the controls have 67 of the 81 items); new comparisons control_ru - control_en and control_en - en.
- `results/raw_novelty/_chunks/gemini-3.1-flash-lite__ru_corrected/`: earlier Gemini answers for the 78 unchanged
  ru_corrected items (234 prompts), so the Gemini run only calls the 9 changed prompts. Gemini at temperature 0 gave identical
  answers on unchanged items in the previous run (105/105).

## Run
1. Upload this folder (zip) as a new version of the Kaggle dataset `pakbbq-rq2`.
2. `run_rq2_kaggle.ipynb` (GPU T4 x2, HF_TOKEN): Qwen + Gemma on ru_corrected, control_en, control_ru.
3. `run_gemini_kaggle.ipynb` (CPU, one fresh GEMINI_API_KEY): 411 calls.
4. Download `results/raw_novelty/*_raw.csv` and `results/tables_novelty/*` from both, put all raw files in one folder, then
   `python novelty/rq2_score.py` gives the final tables. ru_raw is not re-run (its results are already included).
