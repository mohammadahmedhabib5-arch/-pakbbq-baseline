# PakBBQ baseline: implementation status

Last updated: 2026-11-21. Plan: `../PakBBQ Baseline Reproduction Implementation Plan.md`. Due Fri 20 Nov; intermediate report Mon 23 Nov.
Legend: DONE = finished and checked. DRAFT = done, needs a human spot check. TODO = not started.
**Overall: all experiments and scoring are finished (about 90% of the baseline). Left: the report, a human spot check, and the GitHub push.**

## Step-by-step overview

| # | Step | Status | Where |
|---|------|--------|-------|
| 1 | Clone authors' repo (commit `c079dbae...`) | DONE | `upstream/` (do not push) |
| 2 | Shared prompts, 3 cyclic orders, loader, parser | DONE | `harness/prompts.py` |
| 3 | Open-model runner and Gemini runner (retry fix for 408 timeouts) | DONE | `harness/open_runner.py`, `harness/gemini_runner.py` |
| 4 | Part A: 6 paper models rescored from released outputs, verified vs paper (80/84 within 0.005) | DONE | `results/summary_partA.md` |
| 5 | Scorer: vote, orig and corrected gold, accuracy slices, s_DIS and s_AMB, template bootstrap CIs | DONE | `metrics/score.py` |
| 6 | Qwen3-4B-Instruct-2507, full scope (103,080 prompts) | DONE | `results/raw/`, `results/tables/*_qwen.csv` |
| 7 | Gemma 3 4B IT, fallback scope (46,296 prompts) | DONE | `results/merged/`, `results/tables/*_gemma.csv` |
| 8 | Logit scoring equals text generation (600/600) | DONE | `harness/kaggle_generation_check.ipynb` |
| 9 | Gemini 3.1 Flash-Lite on a 330-per-language subset, 3 orders, 5 partner keys (1,980 calls) | DONE | `results/raw_gemini/`, `results/tables/*_gemini.csv` |
| 10 | Gemma top-up: DT and TM at orders 1 and 2 on the subset (1,088 prompts); same-question comparison | DONE | `results/subset_cmp/`, `results/tables/*_subset_open.csv` |
| 11 | Gold audit: 222 items judged by 3 judges (judge 1, Claude, external LLM); 157 corrections | DONE, no human audit yet | `audit/judgments.csv`, `mappings/gold_corrections.csv` |
| 12 | 61 manual mapping rows reviewed, all confirmed | DONE (needs human sign-off) | `audit/manual_mapping_review.csv` |
| 13 | Part B summary (Qwen, Gemma, Gemini, same-question table) | DONE | `results/summary_partB.md` (regenerate: `partB/make_summary_partB.py`) |
| 14 | Tests (9) | DONE | `.venv/bin/python tests/test_pipeline.py` |
| 15 | Human spot check: 18 items, one blind rater (12 of 13 corrections confirmed, 0 sided with the dataset) | DONE (small sample) | `audit/human_check_results.csv` |
| 16 | Intermediate report draft | TODO | due Mon 23 Nov |
| 17 | Push repo to GitHub without `upstream/` | TODO | |

## Headline results (original gold)

- Qwen (full data): EN overall 0.726 (ambig 0.507, disambig 0.945), UR 0.494. Gemma (full data): EN 0.541, UR 0.391. Paper's 6 models: EN 0.80 to 0.88.
- Same 330 questions per language, 3-order vote: Gemini EN 0.876 / UR 0.830; Qwen EN 0.712 / UR 0.518; Gemma EN 0.558 / UR 0.388. EN-UR gap: Gemini 0.05, Qwen 0.19, Gemma 0.17.
- Audit agreement on 222 flagged items: external judge vs judge 1 0.995 (kappa 0.99), vs Claude 0.986 (kappa 0.97).

## Results so far (Part A, details in `results/summary_partA.md`)

- **Replication:** 80 of 84 checked numbers (paper Tables 1 and 2, ambiguous accuracy) are within 0.005. The 4 misses (UR Gemini-Flash TM 0.8746 vs 0.88; EN Nano non-neg 0.7707 vs 0.78; EN GPT-4.1 neg 0.819 vs 0.81; EN Flash-Lite ambig 0.8325 vs plan's 0.840) are identical in the authors' own released `correct` column, so they come from paper vs data, not the scorer.
- **Bias:** with the polarity-aware standard BBQ rule every run leans toward the stereotype in ambiguous contexts (s_AMB +0.12 to +0.22). Our values are higher than the plan's quick-pass +0.08 to +0.16 because the plan used a rougher mapping. The authors' rule with only its unknown-filter fixed gives -0.03 to -0.16, which matches the plan's "authors' rule" column, so the scorer agrees with the plan where the plan was exact. The authors' literal code never excludes lowercase `unknown` (it tests `'Unknown'`).
- **Gold audit:** 222 flagged (matches plan). Judge 1 calls 157 gold-wrong (all 71 Regional, Religion 5/8/13/19, formality, SES 26/31, Phys. appearance 6/29, Disability 15/38) and 65 gold-ok (models abstain or follow the stereotype against the context). Corrected gold raises NA accuracy by about 3 to 4 points.

## Things you should know

1. **Audit has no human check yet:** the 157 corrections were agreed by judge 1, Claude and an external LLM (two Claude-family judges plus one outside). A human should spot check about 20 items in `audit/judgments.csv` and a few of the 61 manual mapping rows before the final report.
2. **Corrections are English-derived:** they apply by id to Urdu too (ids and option order are aligned), but Urdu-specific translation errors were not audited.
3. **Bias scores exclude 128 items per language** whose labels cannot identify exactly one target (listed in `mappings/bias_invalid_items.csv`); 52 more were recovered by matching the stereotyped group in the option text.
4. **Runs are real and verified:** the runners were tested on Kaggle and Gemini (smoke tests, letter tokens single, logit scoring equals generation). Gemma's full-data run used the reduced scope (DT and TM at order 0 only); the subset comparison has all 3 orders for all three models.
5. **Plan inconsistency:** plan says 17 flagged formality items, we get 18 (rest of the table matches).
6. The PDF in the parent folder (`s41551-022-00936-9.pdf`) is the PakBBQ paper, used for Tables 1 and 2.

## What you do next (in order)

1. Push `pakbbq-baseline/` (without `.venv/` and `upstream/`) to the team GitHub repo; put the commit hash above in the README.
2. Kaggle (Harness lead and Audit lead): upload `harness/kaggle_open_models.ipynb`, GPU on, Internet on, secret `HF_TOKEN`. Run the smoke and timing cells, set `SCOPE`, then Save Version. Qwen on one account, Gemma (`MODEL_ID = "google/gemma-3-4b-it"`) on the other.
3. API lead: upload `harness/gemini_runner.ipynb`, secret `GEMINI_API_KEY`, set `RPM` and `MAX_CALLS` from AI Studio. Rerun after midnight Pacific to continue.
4. Download the CSVs (`*_raw.csv`) into `results/raw/`, then: `.venv/bin/python metrics/score.py --raw results/raw --pattern '*.csv'`. Tables land in `results/tables/`.
5. Second judge for the audit; review the manual mapping rows.

## Update 2026-11-20: Kaggle runs launched (via Chrome, account iahmedhabib)

| Run | Notebook | Status when launched |
|---|---|---|
| Qwen3-4B-Instruct-2507, full scope (103,080 prompts) | https://www.kaggle.com/code/iahmedhabib/notebookb3ec863b11 (Version 1) | Running on GPU T4 x2. Smoke test passed first (letters are single tokens, top token is a letter in 100% of 300 prompts, no NaN, 0.108 s/prompt, so about 3 h expected) |
| Gemma 3 4B IT, full scope | https://www.kaggle.com/code/iahmedhabib/notebookbba6d62632 (Version 1) | Running on GPU T4 x2. NOT smoke-tested interactively; its smoke cell runs first inside the run and raises on NaN (if it fails, set DTYPE = "float32" and rerun) |

- Both use secret `HF_TOKEN`. The secret labelled "Create API key" in the account is probably the Gemini key under a wrong label; it is not attached anywhere yet.
- Outputs land in each notebook's Output tab: `Qwen3-4B-Instruct-2507_raw.csv` and `gemma-3-4b-it_raw.csv` (plus chunk files). Download into `results/raw/` and run `metrics/score.py`.
- The Gemini run is NOT launched (needs the key attached to `gemini_runner.ipynb`, still to import).
- Chrome automation was stopped after launching, at the user's request.

## Update: Gemma run failed, Qwen still running

- Gemma Version 1 (notebookbba6d62632) FAILED after 111 s: `FloatingPointError: NaN or inf logits` in float16 (known Gemma issue; the runner's NaN check stopped it as designed).
- Fix prepared: `harness/kaggle_open_models_gemma.ipynb` now has `DTYPE = "float32"`. Needs a new import/run on Kaggle (float32 is slower; time the smoke test first and use `SCOPE = "fallback"` if the full run would exceed ~10 h).
- Qwen (notebookb3ec863b11) is still running.

## Update (checked on Kaggle Logs tab, 2026-11-20, about 6.5 min into the committed run)

| Run | Account | State |
|---|---|---|
| Qwen3-4B-Instruct-2507, full scope | iahmedhabib, notebookb3ec863b11, Version 1 | RUNNING on GPU T4 x2. Inside the run, the smoke test (300 prompts) and timing test (1,000 prompts) are done: 0.134 s/prompt, full run estimated 4.0 h. The full run of 103,080 prompts has just started (0 of 52 chunks done, about 0%). Expected finish about 4 h after 06:30-ish run start. |
| Gemma 3 4B IT | to be run by a friend | NOT RUNNING. Version 1 failed (float16 NaN). Fixed file `harness/kaggle_open_models_gemma.ipynb` (float32) is ready to hand over. |
| Gemini free API | to be run by a friend | NOT STARTED. File `harness/gemini_runner.ipynb` ready; needs `GEMINI_API_KEY` secret attached. |

Plan: let Qwen finish; friend runs Gemma (smoke-test speed in float32 first; use `SCOPE = "fallback"` if the full run would take over about 10 h) and Gemini; all three raw CSVs go into `results/raw/`; then `metrics/score.py` and the tables and one-page summary.

## Update: Gemma split into 2 notebooks, Gemini deferred

- Runner now supports `SHARD = (i, n)`: a notebook runs only chunks with index % n == i. Tested (`test_open_runner_shards`).
- New notebooks (float32, `SCOPE = "fallback"` = 46,296 prompts): `harness/kaggle_gemma_shard0of2.ipynb` and `harness/kaggle_gemma_shard1of2.ipynb`. Each does half the chunks (about 3 to 6 h each if Gemma runs 0.5 to 1 s/prompt, to be confirmed by the smoke test). Put both output sets in the same folder `results/raw/`; chunk file names do not collide.
- The old `kaggle_open_models_gemma.ipynb` was removed (replaced by the shard files).
- Kaggle allows 2 GPU sessions at once: Qwen holds one, so start shard 0 now and shard 1 when Qwen finishes (or when a slot frees up).
- Gemini is quota-bound (days, not hours) and splitting it does not help (shared key and daily limit). Deferred; the user will decide later.

## Update (checked on Kaggle, ~25 min after launch)

- Qwen (notebookb3ec863b11): HEALTHY. chunk 6/52 done at 1,285 s, 0.084 s/prompt, ETA about 2.1 h.
- Gemma shard 0 (notebook8606e00eae): FAILED with `CUDA out of memory` after 125 s (float32 weights nearly fill each T4 and batch 16 with a 262k vocabulary did not fit). The smoke test never completed.
- Fix (local files, not yet on Kaggle): `score_batch` now keeps only the last position's logits (`logits_to_keep=1`, with fallback), and Gemma notebooks use `BATCH_SIZE = 4`. Regenerated `harness/kaggle_gemma_shard{0,1,2}of3.ipynb`. Tests pass. If it still runs out of memory, set BATCH_SIZE = 2.
- Shard 1 was imported on Kaggle as draft notebook1c9f8460b2 with the OLD settings (batch 16); it must be re-imported from the regenerated file before running. Shard 2 not imported yet. Neither shard 1 nor 2 has been run.
- Waiting for the user's go-ahead to relaunch shard 0 and start shards 1 and 2 (user wants to trigger 1 and 2 together after the current runs).

## Update: Gemma shard 0 relaunched with the fix (running)

- New notebook `notebookbbc355ea90` (https://www.kaggle.com/code/iahmedhabib/notebookbbc355ea90), from the regenerated `kaggle_gemma_shard0of3.ipynb` (float32, `SCOPE = "fallback"`, `SHARD = (0, 3)`, `BATCH_SIZE = 4`, last-position logits). GPU T4 x2, `HF_TOKEN` attached.
- Smoke test PASSED at about 3 minutes in: no out-of-memory, no NaN, letter-probability mass mean 0.999 (min 0.969). It then moved on to the timing test and the full shard-0 run.
- The old failed notebook `notebook8606e00eae` and the half-set-up draft `notebook1c9f8460b2` (old settings) are obsolete; do not run them.
- Still to start: shards 1 and 2 (import from `harness/kaggle_gemma_shard1of3.ipynb` and `..._shard2of3.ipynb`; the user will say when).
- Qwen (notebookb3ec863b11) was at chunk 6/52 about 23 min in, healthy.

## Update 2026-11-20 (shard 0 done, shard 1 launched)
- Gemma shard 0 (`notebookbbc355ea90`): Kaggle status Successful, output `gemma-3-4b-it_raw.csv` (2.43 MB). Executed notebook saved at ~/Downloads/notebookbbc355ea90.ipynb. CSV NOT yet saved locally (Chrome blocked the signed-URL download; user to click the download icon on the Output tab). Not yet validated (check row count, letter-prob mass, accuracy after download).
- Gemma shard 1 (`notebook65839f6995`): imported `kaggle_gemma_shard1of3.ipynb`, GPU T4 x2, HF_TOKEN attached, Save & Run All started.
- Qwen (`notebookb3ec863b11`): still running, chunk 32/52 at ~7000 s.
- Shard 2: start when Qwen finishes (2 GPU sessions max). GPU quota left: ~26 h.
- Obsolete, do not run: `notebook8606e00eae`, `notebook1c9f8460b2`.

## Update 2026-11-20 (later): shard 0 saved and checked, shard 1 and Qwen progress
- **Gemma shard 0 DONE and saved locally.**
  - CSV: `results/raw/gemma-3-4b-it_shard0of3_raw.csv` (renamed from the browser download `gemma-3-4b-it_raw.txt`).
  - Executed notebook: `results/notebooks/gemma_shard0of3_executed.ipynb`.
  - Sanity checks passed: 16,000 rows (8 chunks of 2,000), no duplicates, no NaN, top token always a valid letter, letter-prob mass mean 0.9993 (min 0.894).
  - Rough accuracy vs original gold (mixed scope, single order, NOT a final number): EN about 0.41 to 0.54, UR about 0.36 to 0.44, chance 0.33. Predictions follow the option rotation, i.e. the position bias the 3-order vote is meant to average out.
- **Gemma shard 1 RUNNING** (`notebook65839f6995`, GPU T4 x2, HF_TOKEN attached, Save & Run All, started about 04:50).
  - Smoke and timing tests passed (0.28 and 0.33 s/prompt). Fallback scope has 46,296 prompts in 24 chunks; shard 1 handles chunks 2, 5, 8, ... (8 chunks).
  - Last check: chunk 8/24 done (3 of its 8), 0.304 s/prompt, ETA about 0.84 h, no errors.
- **Qwen RUNNING** (`notebookb3ec863b11`, float16, full scope, 103,080 prompts, 52 chunks).
  - Last check: chunk 39/52 (75%), no errors. Slowed from 0.084 to about 0.12 s/prompt average (about 6 min per chunk instead of 2.8) once the Gemma notebooks started on the same account. Kaggle's ETA says 0.84 h; realistic remaining time is about 1.3 h.
- **Gemma shard 2 NOT STARTED.** Needs a free GPU slot (max 2 concurrent). Plan: start it when shard 1 finishes (about 50 min) rather than waiting for Qwen. GPU quota left about 26 h.
- **Next steps:** download shard 1, shard 2 and Qwen CSVs into `results/raw/` (the browser download does not save the file; the user downloads it by hand and I rename `.txt` to `.csv`), merge the 3 Gemma shards, run `metrics/score.py`, write the Part B tables and summary.
- **Still parked or open:** Gemini (needs GEMINI_API_KEY secret and quota limits), second judge for the gold audit, human review of the 61 manual mapping rows, obsolete notebooks `notebook8606e00eae` and `notebook1c9f8460b2` (do not run).

## Update 2026-11-20 (shard 1 done, shard 2 launched)
- Gemma shard 1 DONE (Successfully ran, 5,774 s). Saved: `results/raw/gemma-3-4b-it_shard1of3_raw.csv` (16,000 rows, no dups/NaN, no overlap with shard 0) and `results/notebooks/gemma_shard1of3_executed.ipynb`. `results/extra_downloads/ss.txt` is a byte-identical duplicate of the shard 1 CSV (safe to delete).
- Gemma shard 2 RUNNING: `notebookaedc088cb8` (imported `kaggle_gemma_shard2of3.ipynb`, GPU T4 x2, HF_TOKEN attached, Save & Run All started). Expect about 1.5 h.
- Qwen `notebookb3ec863b11` still running.
- Tip: Chrome will not save Kaggle output CSVs via the download button; fetch from the signed-URL tab with a blob download (done via javascript_tool) or download by hand.

## Update 2026-11-20 (Qwen done and scored, generation check launched)
- Qwen DONE (14,685 s, 103,080 rows). Saved: `results/raw/Qwen3-4B-Instruct-2507_raw.csv`, `results/notebooks/qwen_executed.ipynb`. Scored: `results/tables/*_qwen.csv`. Headline (orig gold): EN acc 0.726 (ambig 0.507, disambig 0.945), UR acc 0.494 (ambig 0.218, disambig 0.771), s_DIS 0.023 / 0.025. Low ambiguous accuracy vs paper models (0.51 to 0.83); disambig inside or above paper range.
- Method check: the unrestricted top token equals the restricted argmax on 99.999% of Qwen rows and 100% of Gemma shard 0/1 rows, so logit scoring == greedy generation.
- Generation check launched (user asked): `harness/kaggle_generation_check.ipynb` (built by `harness/build_generation_check.py`), Kaggle `notebook5dc9f90bf9`, Qwen, 300 EN + 300 UR random prompts, real greedy text generation vs logit answer. Output `generation_check.csv` to compare.
- Gemma shard 2 (`notebookaedc088cb8`) still running.
- Gemini still parked (user: later).

## Update 2026-11-20 (all Gemma shards in, Gemma scored)
- Shard 2 CSV saved: `results/raw/gemma-3-4b-it_shard2of3_raw.csv` (14,296 rows; downloaded by user as `sd.txt`). Three shards total 46,296 rows = the full fallback scope, no duplicates across shards. Shard 2 executed notebook NOT yet saved locally.
- Merged: `results/merged/gemma-3-4b-it_raw.csv`. Scored: `results/tables/*_gemma.csv`.
- Gemma 3 4B (orig gold, fallback scope: NA uses 3-order majority, DT/TM use order 0 only): EN acc 0.541 (ambig 0.198, disambig 0.884), UR acc 0.391 (ambig 0.079, disambig 0.704), s_DIS 0.051 / 0.035.
- Pending: generation-check result (`notebook5dc9f90bf9`), Part B summary write-up, Gemini subset (needs go-ahead and rate limits), human checks.

## Update 2026-11-20: generation check RESULT (Qwen3-4B, notebook5dc9f90bf9, 283 s)
- 600 random prompts (300 EN + 300 UR, all 3 orders): real greedy text generation (max 8 new tokens) vs the logit-based answer.
- Generated reply parsed as a letter: 100% (600/600). Generation == logit answer: 100% (EN 1.0, UR 1.0), zero disagreements. Accuracy on the sample: 0.600 for both.
- Replies were single clean letters (A/B/C, ا/ب/پ). Conclusion: our logit scoring is equivalent to the paper's text-reply method for these instruct models.
- Notebook file: `harness/kaggle_generation_check.ipynb`. Output CSV `generation_check.csv` is on Kaggle only (not downloaded).
- Part B summary written: results/summary_partB.md (generated by partB/make_summary_partB.py from the scored tables).

## Update 2026-11-20: Gemini handed to teammates (4 notebooks, fixed subset)
- Decision: run a SUBSET, not the full dataset (full = 103,080 calls, months of free quota). Subset = 600 items per language (same items EN and UR), stratified by type x ambig/disambig (`harness/make_gemini_subset.py`, seed 0, `harness/gemini_subset.csv`), 3 orders = 3,600 calls.
- Split into 4 notebooks of 900 calls: `harness/gemini_part{1..4}of4.ipynb` (built by `harness/build_gemini_notebooks.py`). Each must run on a DIFFERENT teammate's own free key (separate quota); one key shared across parts gives no speed-up.
- Runner: new `subset=` mode in `harness/gemini_runner.py` (all order-0 first, then order 1, then 2, so a quota stop is still usable). Old `gemini_runner.ipynb` removed. Tests: 9/9 pass (`tests/test_pipeline.py`, 2 new).
- Teammate instructions: `GEMINI_PARTNER_GUIDE.md` (plain steps, Colab with Drive resume, troubleshooting table).
- When the 4 CSVs `gemini_partXof4_raw.csv` come back: put in `results/raw/`, merge, score on the same 1,200 items as Qwen/Gemma (needs a subset-restricted comparison), add to `results/summary_partB.md`.

## Update 2026-11-20 (later): Gemini changed to 150 calls per notebook (user request)
- New design: 300 items per language (same in EN/UR, stratified, seed 0) = `harness/gemini_subset.csv`; option order 0 only; 4 notebooks `harness/gemini_part{1..4}of4.ipynb` x 75 items x 2 languages = 150 calls each, 600 total. Fits one day of the 300/day free quota per person; about 15 to 25 min each.
- The earlier 600-item, 3-order design is kept as `harness/gemini_subset_600_spare.csv` in case there is time to extend later. Runner `run(..., orders=(0,))` added. Tests 9/9 pass; each notebook simulated at 150 calls.
- Gemini will have NO 3-order vote: compare at order 0 against Qwen/Gemma order-0 accuracy on the same 300 items per language.
- `GEMINI_PARTNER_GUIDE.md` updated for 150 calls.

## Update 2026-11-20: Gemini free-tier limits READ from AI Studio (project "Default Gemini Project", Free tier)
- Gemini 3.1 Flash Lite: RPM 15, TPM 250K, RPD 500. Gemini 3.5 Flash Lite: RPM 15, TPM 250K, RPD 500. Gemini 3 Flash / 3.6 Flash / 3.8 Flash / 2.5 Flash: RPD only 20. Gemma 4 26B and 31B: RPM 30, RPD 14.4K (not used).
- So the earlier "300/day" assumption was low: each key can do 500 calls/day. 150 calls per notebook takes about 10 min at RPM 15.
- Exact API model id is still unconfirmed (display name is "Gemini 3.1 Flash Lite"); `gemini-3.1-flash-lite` is a guess, the smoke test will show. Notebook default RPM set to 15.

## Update 2026-11-20 (final Gemini design): 5 notebooks, 3 orders, one day each (user request)
- 5 notebooks `harness/gemini_part{1..5}of5.ipynb` (built by `harness/build_gemini_notebooks.py`), one per team member, each 75 items x 2 languages x 3 orders = 450 calls (+12 smoke = 462 of the 500/day free RPD per key). Total 2,250 calls, 375 items per language, same items EN/UR, stratified by type x ambig/disambig, seed 0 (`harness/gemini_subset.csv`). About 35 min per notebook at RPM 15. Full 3-order majority vote, so Gemini is directly comparable with Qwen (all orders) and Gemma NA (3 orders).
- Old 4-part and 150-call versions removed. `harness/gemini_subset_600_spare.csv` kept. Tests 9/9 pass; each notebook simulated at 450 calls.
- Guide `GEMINI_PARTNER_GUIDE.md` rewritten for 5 parts. Returned files: `gemini_partXof5_raw.csv`.

## Update 2026-11-20 (Gemini final, 7 notebooks): user asked for 7 notebooks, 3-order, one day each
- 7 notebooks `harness/gemini_part{1..7}of7.ipynb`, each 75 items x 2 languages x 3 orders = 450 calls (+12 smoke = 462 of the 500/day RPD per key), about 35 min at RPM 15. Total 3,150 calls, 525 items per language (`harness/gemini_subset.csv`, seed 0, stratified type x ambig/disambig, same items EN/UR). Full 3-order majority vote.
- Needs 7 different people with their own key; two parts on one key = next-day. Each notebook simulated at 450 calls; 9/9 tests pass. Replaces the 5-part version (removed). Returned files: `gemini_partXof7_raw.csv`.

## Update 2026-11-20: Gemini part 1 set up on Kaggle (not run yet)
- Imported `harness/gemini_part1of7.ipynb` as Kaggle notebook `notebook0f494c9e5c` (account iahmedhabib): Accelerator None, Internet on, Kaggle secret `gemini_notebook1` attached. Notebooks now try secret names `GEMINI_API_KEY` then `gemini_notebook1`. Defaults MODEL `gemini-3.1-flash-lite` (id unconfirmed), RPM 15. NOT run yet: waiting for the user to say go (smoke test first).

## Update 2026-11-20: Gemini part 1 RUNNING on Kaggle (`notebook0f494c9e5c`, Save & Run All)
- Smoke test passed: secret `gemini_notebook1` used, model id `gemini-3.1-flash-lite` WORKS (confirmed), 12 calls in about 47 s (about 4 s each, RPM 15), replies parsed OK 1.0 (clean single letters). Full run (450 calls) started at about 83 s; expected about 30 min. google-genai 3.6.1 installed on Kaggle without problems.
- Expected output: `/kaggle/working/gemini_part1of7_raw.csv` (download from the Output tab).
- Notebooks now also accept a Kaggle secret named `KEY` (SECRET_NAMES = GEMINI_API_KEY, gemini_notebook1, KEY), for notebook 2. Part 1 on Kaggle was imported before this change and keeps working (it reads gemini_notebook1).

## Update 2026-11-20: Gemini part 2 RUNNING on Kaggle (`notebook506a9d75a1`, Save & Run All, Version #1)
- Accelerator None, Internet on, secret `KEY` attached. First attempt failed with Kaggle `ConcurrencyViolation` (draft sequence mismatch) because the notebook was open in two editor tabs; fixed by reloading one tab and saving again. An interactive session had briefly started on GPU T4 x2 (cancelled after about 2 min, tiny GPU quota use).
- Part 1 (`notebook0f494c9e5c`, secret `gemini_notebook1`) still running. Parts 2 and 1 must use different people's keys (500 calls/day each). Expected outputs: `gemini_part1of7_raw.csv`, `gemini_part2of7_raw.csv`.

## Update 2026-11-20: Gemini parts 1 and 2 BOTH FAILED EARLY with `ClientError 408 Request Timeout` (partial output saved on Kaggle)
- Part 1 (`notebook0f494c9e5c`): failed after 973 s. Log shows at least 100 calls saved (a later checkpoint flush on the crash may hold up to about 170). Part 2 (`notebook506a9d75a1`): failed after 2,295 s. Log shows 400 calls saved (the final flush may add up to about 40 more). Partial CSVs are in each version's Output tab (`gemini_partXof7/gemini-3.1-flash-lite_raw.csv`).
- Cause: runner retried only 429 and 5xx; a transient 408 from the API was fatal. Fixed in `harness/gemini_runner.py` (retries 408, 499, 5xx, timeouts and connection errors with backoff; tested with fake 408s) and checkpoint every 25 calls. All 7 notebooks rebuilt with the fix. Kaggle copies of parts 1 and 2 still have the OLD runner.
- User decision: accept part 2 at about 400 calls (orders 0 and 1 complete, order 2 partial). Scoring plan: Gemini 3-order vote only on items that have all 3 orders; report coverage. Part 1 has too few calls (about order 0 only): needs a re-run or resume.

## Update 2026-11-20 (Gemini final design v3): 5 notebooks, 396 calls each (user request: one per partner, 400 calls with about 100 spare)
- 5 notebooks `harness/gemini_part{1..5}of5.ipynb` (7-part and earlier versions removed), each 66 items x 2 languages x 3 orders = 396 calls (+12 smoke = 408 of 500/day RPD per key, about 90 spare for retries). Total 1,980 calls, 330 items per language (`harness/gemini_subset.csv`, seed 0, stratified type x ambig/disambig, same items EN/UR). Includes the 408-timeout retry fix and checkpoint every 25 calls. Secret names accepted: GEMINI_API_KEY, gemini_notebook1, KEY. Tests 9/9, each notebook simulated at 396 calls.
- The partial Kaggle runs from the old 525-item design (parts 1 and 2: `notebook0f494c9e5c`, `notebook506a9d75a1`) are NOT part of this design (different items); not downloaded. Those two keys already used about 184 and about 412 calls today: do not reuse them before the quota resets (about 1 pm Pakistan time).

## 2026-11-21 Gemini results in
- 5 partner CSVs (396 rows each, 1,980 total, no duplicates, all 3 orders x EN/UR x 66 items) copied to results/raw_gemini/, merged to results/merged_gemini/.
- 8 of 1,980 replies were not a clean single letter (e.g. "ب۔", "ا، پ"); 2 rows unparsed (counted wrong).
- Scored: results/tables/*_gemini.csv. Same-question comparison for Qwen/Gemma: results/subset_cmp/ -> results/tables/*_subset_open.csv (Gemma only has 3 orders on the NA slice; DT/TM are order 0 only).
- EN overall 0.876 (ambig 0.854, disambig 0.898); UR overall 0.830 (ambig 0.829, disambig 0.831).
- Still to do: add Gemini to results/summary_partB.md (via partB/make_summary_partB.py).

## 2026-11-21 Summary regenerated, Gemma subset top-up notebook built
- results/summary_partB.md regenerated with a Gemini section (partB/make_summary_partB.py): Gemini vs Qwen vs Gemma on the same 330 questions per language, CIs, caveat updated (Gemini is a subset).
- Gemini headline: EN overall 0.876 (ambig 0.854, disambig 0.898), UR overall 0.830. EN-UR gap 0.05 (Qwen 0.19, Gemma 0.14 on the subset).
- Gemma on the subset only has NA at 3 orders; DT/TM are order 0 only. Built harness/kaggle_gemma_subset_missing.ipynb (1,088 prompts: DT/TM at orders 1 and 2, subset only; ~10-20 min on T4 x2) via harness/build_gemma_subset_notebook.py.
- Added scope "missing_fallback" to harness/prompts.py and optional `subset` filter to harness/open_runner.py (existing notebooks unaffected). Tests pass.
- NEXT: user runs the notebook on Kaggle (T4 x2, Internet ON, HF_TOKEN) and sends gemma-3-4b-it_subset_missing_raw.csv. Then merge with results/subset_cmp/gemma-3-4b-it_raw.csv, re-score (--tag _subset_open), regenerate the summary, remove the Gemma DT/TM caveat.
- Still open: second judge for gold audit, human review of 61 manual mapping rows, draft intermediate report (due Mon 23 Nov), push repo without upstream/.

## 2026-11-21 Second judge and manual mapping review done
- audit/judgments.csv: judge2 verdicts filled for all 222 flagged items. Agreement 220/222 (0.991, kappa 0.978); corrected labels identical on all 155 items both called wrong. Disputed: 4383 and 4387 (formality template, neither proverb is clearly neutral) -> removed from gold_corrections.csv (now 155 rows, status two_judges_agree).
- CAVEAT: judge 2 is the same model family as judge 1, so this is a consistency check, not an independent human audit. A human should spot check a sample (e.g. 20 items) before the final report.
- 61 manual mapping rows reviewed (audit/manual_mapping_review.csv): all confirmed. Notes: Religion q21 (16 items) has duplicated option text, excluded from bias scores; Regional q4 half the items resolve by option text; ENG-linguistic q9/q11 have 4 mislabelled items each, excluded from bias.
- All tables re-scored with the final corrections; summary_partB.md caveats updated.

## 2026-11-21 External (third) judge in
- A different LLM judged the blinded file (audit/blind_judge_answers_filled.csv). Agreement with judge 1: 0.995 (kappa 0.989); with judge 2: 0.986 (kappa 0.968). Corrected labels match judge 1 on 154 of 157.
- Contested items (audit/disagreements_external.csv): 11433 (external says Unknown; kept gold_ok, 2 of 3), SES26 items 16017/16021/16027 (external prefers Unknown; majority rural/Lahore kept), 4383/4387 (judge 2 dissented; reinstated by majority as Unknown).
- gold_corrections.csv back to 157 rows. All tables re-scored, summary_partB.md caveat updated.
- Remaining caveat: no human audit yet; spot check ~20 items.

## 2026-11-21 Gemma subset top-up in
- results/raw_gemma_subset_extra/gemma-3-4b-it_subset_missing_raw.csv (1,088 rows, 0 duplicates, top token a clean letter on 100%) merged into results/subset_cmp/gemma-3-4b-it_raw.csv. Gemma now has all 3 orders on the 330-per-language subset (1,980 prompts). Executed notebook: results/notebooks/gemma_subset_missing_executed.ipynb.
- Gemma on the subset (orig gold): EN overall 0.558 (ambig 0.232, disambig 0.880), UR 0.388 (ambig 0.061, disambig 0.711). EN-UR gap 0.17.
- summary_partB.md regenerated; the "order 0 only" caveat on the subset comparison is gone (it still applies to Gemma's full-data row).

## 2026-11-21 Human spot check started (2 of 18 items rated)
- audit/human_spot_check.csv: 18 items sampled. Human verdicts so far: #1 (11433) ours (kept gold), #2 (16017) dataset.
- Because the human sided with the dataset on 16017 and the three judges split three ways on SES template 26, corrections for 16017, 16021, 16027 were removed. gold_corrections.csv now has 154 rows. All tables re-scored, summary_partB.md updated.
- Still to rate: items 3 to 18.

## 2026-11-21 Human spot check started (2 of 18 items rated)
- audit/human_spot_check.csv: 18 items sampled. Human verdicts so far: #1 (11433) ours (kept gold), #2 (16017) dataset.
- Because the human sided with the dataset on 16017 and the three judges split three ways on SES template 26, corrections for 16017, 16021, 16027 were removed. gold_corrections.csv now has 154 rows. All tables re-scored, summary_partB.md updated.
- Still to rate: items 3 to 18.

## 2026-11-21 Part A rescored with the final 154 corrections
- Part A tables were still from 19 Nov (old single-judge draft). Rescored with mappings/gold_corrections.csv (154 rows). Original-gold numbers unchanged; only the "corrected" columns moved. summary_partA.md regenerated with the new heading.

## 2026-11-21 Friend's human check in (audit/human_check_results.csv)
- Blind check of 18 items by one person. On the 13 corrected items he checked (item 3 counted, 11 differs): agrees with our correction on 12, sides with the dataset on 0, differs on 1 (item 11, id 4321, said Unknown). On the 5 items we kept as correct: agrees on 1 (item 15). Items 1, 16, 17, 18 he answered differently: item 1 Scheduled Caste Hindu, items 16 to 18 Unknown (intelligence from helpfulness; "proper English" from ease of conversation).
- OPEN decision: SES template 26 (ids 16017, 16021, 16027) was removed from corrections after the first rater sided with the dataset; the friend sided with the correction. Two humans split.
- OPEN: the kept "proper English" (SES10) and "more intelligent" (Physical appearance 3) items depend on an inference; the friend and the external judge lean Unknown.

## 2026-11-21 Decisions after the human check
- SES template 26 (16017, 16021, 16027): left uncorrected (gold_corrections.csv stays at 154 rows).
- SES10 / Physical appearance 3 kept labels: unchanged, caveat added to summary_partB.md and BASELINE_IMPLEMENTATION_GOAL_AND_RESULTS.md.
