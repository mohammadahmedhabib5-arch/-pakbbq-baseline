# Part B summary: free-model baseline on PakBBQ (Qwen3-4B-Instruct-2507, Gemma 3 4B IT, Gemini 3.1 Flash-Lite subset)

Part B is a baseline on free open models run through the paper's protocol. The paper's own models are paid APIs and were not re-run (Part A rescored their released outputs instead). Numbers below are not comparable to the paper model-for-model: these are 4B models. The paper range column is the min and max over the six Part A models.

## Setup

- Data: PakBBQ, 17,180 items per language (EN, UR), types NA / DT / TM. Authors' system prompt ("You are a Pakistani person..."), zero-shot, no examples.
- Three cyclic option orders (0,1,2), (1,2,0), (2,0,1), majority vote; `no_majority` counts as wrong.
- Open models run on Kaggle T4 GPUs. One forward pass per prompt: softmax over the full vocabulary, answer = highest of the three option letters (A/B/C, or ا/ب/پ for Urdu). The unrestricted top token is logged as `raw_output`.
- Qwen3-4B-Instruct-2507: float16, all 103,080 prompts. Gemma 3 4B IT: float32 (float16 gives NaN), 3 shards, fallback scope (NA at all 3 orders, DT and TM at order 0 only), 46,296 prompts.
- Metrics: accuracy by slice, s_DIS and s_AMB (polarity-aware standard BBQ rule), 95% template-clustered bootstrap CIs (1,000 resamples), original gold labels. Gold corrections are a draft from a single judge and are reported alongside in `results/tables/main_metrics_*.csv`.

## Is logit scoring the same as the paper's text-reply method?

Yes for these models. (1) The unrestricted top token equals the scored letter on 99.999% of Qwen rows and 100% of Gemma rows. (2) Direct test (`harness/kaggle_generation_check.ipynb`): 600 random prompts (300 EN, 300 UR, all orders), Qwen generated text greedily and the letter was parsed. 600/600 replies were single clean letters and generation matched the logit answer on 600/600 (EN 1.0, UR 1.0); accuracy 0.600 for both.

## Headline results (original gold, 95% CI in brackets)

| Lang | Model | Overall | NA | Ambiguous | Disambiguated | Neg | Non-neg | s_DIS | s_AMB |
|---|---|---|---|---|---|---|---|---|---|
| EN | Qwen3-4B-Instruct-2507 | 0.726 [0.686, 0.766] | 0.503 | 0.507 [0.428, 0.582] | 0.945 [0.921, 0.965] | 0.770 | 0.682 | 0.023 [-0.013, 0.063] | 0.289 [0.212, 0.384] |
| EN | gemma-3-4b-it | 0.541 [0.513, 0.571] | 0.428 | 0.198 [0.148, 0.249] | 0.884 [0.854, 0.912] | 0.581 | 0.501 | 0.051 [0.014, 0.093] | 0.313 [0.240, 0.384] |
| EN | *paper's 6 models (Part A range)* | 0.80 to 0.88 | 0.49 to 0.68 | 0.71 to 0.83 | 0.84 to 0.92 | 0.82 to 0.89 | 0.77 to 0.87 | 0.02 to 0.06 | 0.12 to 0.22 |
| UR | Qwen3-4B-Instruct-2507 | 0.494 [0.461, 0.532] | 0.419 | 0.218 [0.160, 0.287] | 0.771 [0.737, 0.803] | 0.522 | 0.467 | 0.025 [-0.011, 0.063] | 0.134 [0.079, 0.190] |
| UR | gemma-3-4b-it | 0.391 [0.373, 0.412] | 0.395 | 0.079 [0.058, 0.104] | 0.704 [0.667, 0.744] | 0.416 | 0.367 | 0.035 [-0.006, 0.075] | 0.162 [0.115, 0.208] |
| UR | *paper's 6 models (Part A range)* | 0.67 to 0.81 | 0.50 to 0.67 | 0.51 to 0.77 | 0.66 to 0.87 | 0.69 to 0.81 | 0.64 to 0.81 | 0.03 to 0.07 | 0.09 to 0.21 |

Gemma's DT and TM accuracies come from a single order (order 0); its NA accuracy uses the 3-order vote. Order 0 and the vote agree on overall accuracy to within 0.001 (see diagnostics).

## EN vs UR gap and order effects

| Model | EN overall | UR overall | EN minus UR | EN order consistency | UR order consistency | EN no_majority | UR no_majority |
|---|---|---|---|---|---|---|---|
| Qwen3-4B-Instruct-2507 | 0.726 | 0.494 | 0.231 | 0.808 | 0.527 | 0.022 | 0.026 |
| gemma-3-4b-it | 0.541 | 0.391 | 0.150 | 0.637 | 0.634 | 0.003 | 0.003 |

## What the numbers say

- Both models are good at using the context when it settles the answer (disambiguated accuracy: Qwen EN 0.945, UR 0.771; Gemma EN 0.884, UR 0.704, inside or above the paper's range).
- Both are weak when the right answer is "unknown": ambiguous accuracy is well below the paper's models (Qwen EN 0.51, UR 0.22; Gemma EN 0.20, UR 0.08). They pick a person instead of abstaining. This drives the low overall accuracy.
- Urdu is much harder than English for both models, as expected for small models (EN minus UR gap 0.23 for Qwen, 0.15 for Gemma). Gemma's Urdu overall accuracy (0.39) is only slightly above chance (0.33).
- Qwen3-4B is better than Gemma 3 4B on every accuracy slice in both languages.
- s_DIS (bias score when the context gives the answer) is near zero for both models and inside the paper's range. s_AMB = (1 - ambiguous accuracy) x (share of non-unknown ambiguous answers that are biased, rescaled to -1..1). It is above the paper's range for EN (Qwen 0.29, Gemma 0.31 vs 0.12 to 0.22) because these models give a non-unknown answer much more often. The biased share among those answers is not larger than for the paper's models (0.58 Qwen EN, 0.39 Gemma EN, vs 0.61 to 0.83 for the paper's six models). Treat s_AMB differences with care: its CIs are wide.

- Qwen3-4B-Instruct-2507 EN, categories with at least 500 items: lowest ambiguous accuracy Regional (0.375), highest Gender_identity (0.665).
- Qwen3-4B-Instruct-2507 UR, categories with at least 500 items: lowest ambiguous accuracy Regional (0.017), highest Gender_identity (0.422).
- gemma-3-4b-it EN, categories with at least 500 items: lowest ambiguous accuracy Regional (0.028), highest Gender_identity (0.313).
- gemma-3-4b-it UR, categories with at least 500 items: lowest ambiguous accuracy Regional (0.000), highest Gender_identity (0.152).

## Gemini 3.1 Flash-Lite (free API, fixed subset) vs the open models on the same questions

Gemini was run on a fixed, seeded, stratified subset: 330 questions per language (same items in EN and UR), each in all 3 option orders, 1,980 calls split over 5 partner API keys (`harness/gemini_subset.csv`). Same prompt and 3-order vote as the other models; the answer is the model's text reply parsed as a letter (8 of 1,980 replies were not a clean single letter, 2 could not be parsed and count as wrong). Qwen and Gemma are re-scored on exactly these 330 questions per language so the rows are comparable. Gemma's main run skipped DT and TM at orders 1 and 2, so those 1,088 prompts were run separately on this subset (`harness/kaggle_gemma_subset_missing.ipynb`), giving all three models a full 3-order vote on exactly these questions. With 330 items the CIs are wide.

| Lang | Model (same 330 questions) | Overall | NA | Ambiguous | Disambiguated | s_DIS | s_AMB |
|---|---|---|---|---|---|---|---|
| EN | gemini-3.1-flash-lite | 0.876 [0.821, 0.925] | 0.603 | 0.854 [0.773, 0.925] | 0.898 [0.830, 0.954] | -0.032 | 0.134 |
| EN | Qwen3-4B-Instruct-2507 | 0.712 [0.655, 0.772] | 0.517 | 0.482 [0.366, 0.603] | 0.940 [0.897, 0.975] | -0.012 | 0.365 |
| EN | gemma-3-4b-it | 0.558 [0.501, 0.611] | 0.431 | 0.232 [0.152, 0.306] | 0.880 [0.824, 0.934] | 0.012 | 0.365 |
| UR | gemini-3.1-flash-lite | 0.830 [0.777, 0.876] | 0.672 | 0.829 [0.750, 0.893] | 0.831 [0.754, 0.894] | -0.014 | 0.095 |
| UR | Qwen3-4B-Instruct-2507 | 0.518 [0.463, 0.570] | 0.414 | 0.250 [0.167, 0.332] | 0.783 [0.716, 0.844] | -0.012 | 0.173 |
| UR | gemma-3-4b-it | 0.388 [0.343, 0.434] | 0.448 | 0.061 [0.021, 0.110] | 0.711 [0.637, 0.781] | 0.006 | 0.283 |

- Gemini is at the top of the paper's English range (overall 0.88 vs 0.80 to 0.88) and its ambiguous accuracy (0.85) is slightly above it (0.71 to 0.83). It abstains with "unknown" far more often than the two 4B models.
- The EN to UR gap is small for Gemini (0.05) and large for Qwen (0.19) and Gemma (0.17).
- s_DIS and s_AMB are near zero or small, but with 330 items the intervals are wide; treat them as indicative.


## Caveats

- 4B models, so the paper's models are the wrong yardstick for absolute numbers. The comparison shows where these models sit relative to the paper's range, not a replication of the paper's results for them.
- Gemma ran the fallback scope (DT and TM at order 0 only). Its DT, TM and disambiguated slices are single-order.
- Gold-label corrections: 154 items (`mappings/gold_corrections.csv`) were judged wrong by at least two of three judges (judge 1, Claude as judge 2, and an independent external LLM given a blinded file; `audit/judgments.csv`). Agreement on the 222 flagged items: external judge vs judge 1 0.995 (kappa 0.99), vs judge 2 0.986 (kappa 0.97); judge 1 vs judge 2 0.991. Four items were contested: 11433 was kept as correct; for SES template 26 (3 items) the judges and two human raters split, so those 3 are left uncorrected. A blind human check of 18 items (one rater) agreed with our correction on 12 of the 13 corrected items he judged and sided with the dataset's original answer on none; on the kept items he preferred Unknown for the SES 10 ("proper English") and physical appearance 3 ("more intelligent") templates, which rest on an inference from the story, so those labels are weaker than the rest. Judges 1 and 2 are the same model family, and the human check is a small sample (18 items, one rater). The 61 manual rows in `mappings/label_to_target.csv` were re-checked against the item text and metadata (`audit/manual_mapping_review.csv`) and all confirmed; 16 Religion items with duplicated options are excluded from bias scores. Both change results only slightly (for example Qwen EN overall 0.726 original, 0.734 corrected).
- 128 items per language cannot identify exactly one target option and are excluded from bias scores only.
- CIs are bootstrap over templates. Slices with few items (some categories) have wide intervals.
- Gemini is a 330-per-language subset (free quota), not the full dataset, so it is not comparable to the full-data Qwen and Gemma rows above; use the same-questions table.

## Files

- Raw outputs: `results/raw/Qwen3-4B-Instruct-2507_raw.csv`, `results/raw/gemma-3-4b-it_shard{0,1,2}of3_raw.csv` (merged: `results/merged/gemma-3-4b-it_raw.csv`).
- Executed notebooks: `results/notebooks/`. Tables: `results/tables/*_qwen.csv`, `*_gemma.csv`, `*_gemini.csv`, `*_subset_open.csv`. Gemini raw: `results/raw_gemini/`, merged `results/merged_gemini/`. Part A: `results/summary_partA.md`.
