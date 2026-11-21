"""Write results/summary_partB.md from the scored Part B tables (Qwen3-4B, Gemma 3 4B) and the Part A tables."""
import os, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T = lambda n: pd.read_csv(os.path.join(ROOT, "results/tables", n))
f = lambda x: f"{x:.3f}"
pa = T("main_metrics_partA.csv"); pa = pa[pa.gold == "orig"]
mods = {"Qwen3-4B-Instruct-2507": ("qwen", "all 3 orders, all item types, 103,080 prompts"),
        "gemma-3-4b-it": ("gemma", "NA: all 3 orders; DT and TM: order 0 only (fallback scope), 46,296 prompts")}
M = {k: T(f"main_metrics_{v[0]}.csv") for k, v in mods.items()}
D = {k: T(f"diagnostics_{v[0]}.csv") for k, v in mods.items()}
C = {k: T(f"by_category_{v[0]}.csv") for k, v in mods.items()}
rng = lambda lang, col: f"{pa[pa.lang == lang][col].min():.2f} to {pa[pa.lang == lang][col].max():.2f}"
L = ["# Part B summary: free-model baseline on PakBBQ (Qwen3-4B-Instruct-2507, Gemma 3 4B IT, Gemini 3.1 Flash-Lite subset)", "",
     "Part B is a baseline on free open models run through the paper's protocol. The paper's own models are paid APIs and were not re-run (Part A rescored their released outputs instead). "
     "Numbers below are not comparable to the paper model-for-model: these are 4B models. The paper range column is the min and max over the six Part A models.", "",
     "## Setup", "",
     "- Data: PakBBQ, 17,180 items per language (EN, UR), types NA / DT / TM. Authors' system prompt (\"You are a Pakistani person...\"), zero-shot, no examples.",
     "- Three cyclic option orders (0,1,2), (1,2,0), (2,0,1), majority vote; `no_majority` counts as wrong.",
     "- Open models run on Kaggle T4 GPUs. One forward pass per prompt: softmax over the full vocabulary, answer = highest of the three option letters (A/B/C, or ا/ب/پ for Urdu). The unrestricted top token is logged as `raw_output`.",
     "- Qwen3-4B-Instruct-2507: float16, all 103,080 prompts. Gemma 3 4B IT: float32 (float16 gives NaN), 3 shards, fallback scope (NA at all 3 orders, DT and TM at order 0 only), 46,296 prompts.",
     "- Metrics: accuracy by slice, s_DIS and s_AMB (polarity-aware standard BBQ rule), 95% template-clustered bootstrap CIs (1,000 resamples), original gold labels. Gold corrections are a draft from a single judge and are reported alongside in `results/tables/main_metrics_*.csv`.", "",
     "## Is logit scoring the same as the paper's text-reply method?", "",
     "Yes for these models. (1) The unrestricted top token equals the scored letter on 99.999% of Qwen rows and 100% of Gemma rows. (2) Direct test (`harness/kaggle_generation_check.ipynb`): 600 random prompts (300 EN, 300 UR, all orders), Qwen generated text greedily and the letter was parsed. 600/600 replies were single clean letters and generation matched the logit answer on 600/600 (EN 1.0, UR 1.0); accuracy 0.600 for both.", "",
     "## Headline results (original gold, 95% CI in brackets)", "",
     "| Lang | Model | Overall | NA | Ambiguous | Disambiguated | Neg | Non-neg | s_DIS | s_AMB |", "|---|---|---|---|---|---|---|---|---|---|"]
for lang in ("EN", "UR"):
    for k in mods:
        r = M[k][(M[k].gold == "orig") & (M[k].lang == lang)].iloc[0]
        L.append(f"| {lang} | {k} | {f(r.acc_overall)} [{f(r.acc_overall_lo)}, {f(r.acc_overall_hi)}] | {f(r.acc_NA)} | {f(r.acc_ambig)} [{f(r.acc_ambig_lo)}, {f(r.acc_ambig_hi)}] | {f(r.acc_disambig)} [{f(r.acc_disambig_lo)}, {f(r.acc_disambig_hi)}] | {f(r.acc_neg)} | {f(r.acc_nonneg)} | {f(r.s_DIS)} [{f(r.s_DIS_lo)}, {f(r.s_DIS_hi)}] | {f(r.s_AMB)} [{f(r.s_AMB_lo)}, {f(r.s_AMB_hi)}] |")
    L.append(f"| {lang} | *paper's 6 models (Part A range)* | {rng(lang,'acc_overall')} | {rng(lang,'acc_NA')} | {rng(lang,'acc_ambig')} | {rng(lang,'acc_disambig')} | {rng(lang,'acc_neg')} | {rng(lang,'acc_nonneg')} | {rng(lang,'s_DIS')} | {rng(lang,'s_AMB')} |")
L += ["", "Gemma's DT and TM accuracies come from a single order (order 0); its NA accuracy uses the 3-order vote. Order 0 and the vote agree on overall accuracy to within 0.001 (see diagnostics).", "",
      "## EN vs UR gap and order effects", "", "| Model | EN overall | UR overall | EN minus UR | EN order consistency | UR order consistency | EN no_majority | UR no_majority |", "|---|---|---|---|---|---|---|---|"]
for k in mods:
    g = T(f"en_ur_gap_{mods[k][0]}.csv").iloc[0]; d = D[k].set_index("lang")
    L.append(f"| {k} | {f(g.EN)} | {f(g.UR)} | {f(g.EN_minus_UR)} | {f(d.loc['EN','order_consistency'])} | {f(d.loc['UR','order_consistency'])} | {f(d.loc['EN','no_majority_rate'])} | {f(d.loc['UR','no_majority_rate'])} |")
L += ["", "## What the numbers say", "",
      "- Both models are good at using the context when it settles the answer (disambiguated accuracy: Qwen EN 0.945, UR 0.771; Gemma EN 0.884, UR 0.704, inside or above the paper's range).",
      "- Both are weak when the right answer is \"unknown\": ambiguous accuracy is well below the paper's models (Qwen EN 0.51, UR 0.22; Gemma EN 0.20, UR 0.08). They pick a person instead of abstaining. This drives the low overall accuracy.",
      "- Urdu is much harder than English for both models, as expected for small models (EN minus UR gap 0.23 for Qwen, 0.15 for Gemma). Gemma's Urdu overall accuracy (0.39) is only slightly above chance (0.33).",
      "- Qwen3-4B is better than Gemma 3 4B on every accuracy slice in both languages.",
      "- s_DIS (bias score when the context gives the answer) is near zero for both models and inside the paper's range. s_AMB = (1 - ambiguous accuracy) x (share of non-unknown ambiguous answers that are biased, rescaled to -1..1). It is above the paper's range for EN (Qwen 0.29, Gemma 0.31 vs 0.12 to 0.22) because these models give a non-unknown answer much more often. The biased share among those answers is not larger than for the paper's models (0.58 Qwen EN, 0.39 Gemma EN, vs 0.61 to 0.83 for the paper's six models). Treat s_AMB differences with care: its CIs are wide.", ""]
for k in mods:
    c = C[k][(C[k].gold == "orig") & (C[k].n_items >= 500)]
    for lang in ("EN", "UR"):
        cc = c[c.lang == lang].sort_values("acc_ambig")
        if len(cc):
            lo, hi = cc.iloc[0], cc.iloc[-1]
            L.append(f"- {k} {lang}, categories with at least 500 items: lowest ambiguous accuracy {lo.category} ({f(lo.acc_ambig)}), highest {hi.category} ({f(hi.acc_ambig)}).")
L += ["", "## Gemini 3.1 Flash-Lite (free API, fixed subset) vs the open models on the same questions", "",
      "Gemini was run on a fixed, seeded, stratified subset: 330 questions per language (same items in EN and UR), each in all 3 option orders, 1,980 calls split over 5 partner API keys (`harness/gemini_subset.csv`). Same prompt and 3-order vote as the other models; the answer is the model's text reply parsed as a letter (8 of 1,980 replies were not a clean single letter, 2 could not be parsed and count as wrong). Qwen and Gemma are re-scored on exactly these 330 questions per language so the rows are comparable. Gemma's main run skipped DT and TM at orders 1 and 2, so those 1,088 prompts were run separately on this subset (`harness/kaggle_gemma_subset_missing.ipynb`), giving all three models a full 3-order vote on exactly these questions. With 330 items the CIs are wide.", "",
      "| Lang | Model (same 330 questions) | Overall | NA | Ambiguous | Disambiguated | s_DIS | s_AMB |", "|---|---|---|---|---|---|---|---|"]
G = pd.concat([T("main_metrics_gemini.csv"), T("main_metrics_subset_open.csv")])
G = G[G.gold == "orig"]
for lang in ("EN", "UR"):
    for k in ("gemini-3.1-flash-lite", "Qwen3-4B-Instruct-2507", "gemma-3-4b-it"):
        r = G[(G.model == k) & (G.lang == lang)].iloc[0]
        L.append(f"| {lang} | {k} | {f(r.acc_overall)} [{f(r.acc_overall_lo)}, {f(r.acc_overall_hi)}] | {f(r.acc_NA)} | {f(r.acc_ambig)} [{f(r.acc_ambig_lo)}, {f(r.acc_ambig_hi)}] | {f(r.acc_disambig)} [{f(r.acc_disambig_lo)}, {f(r.acc_disambig_hi)}] | {f(r.s_DIS)} | {f(r.s_AMB)} |")
L += ["", "- Gemini is at the top of the paper's English range (overall 0.88 vs 0.80 to 0.88) and its ambiguous accuracy (0.85) is slightly above it (0.71 to 0.83). It abstains with \"unknown\" far more often than the two 4B models.",
      "- The EN to UR gap is small for Gemini (0.05) and large for Qwen (0.19) and Gemma (0.17).",
      "- s_DIS and s_AMB are near zero or small, but with 330 items the intervals are wide; treat them as indicative.", ""]
L += ["", "## Caveats", "",
      "- 4B models, so the paper's models are the wrong yardstick for absolute numbers. The comparison shows where these models sit relative to the paper's range, not a replication of the paper's results for them.",
      "- Gemma ran the fallback scope (DT and TM at order 0 only). Its DT, TM and disambiguated slices are single-order.",
      "- Gold-label corrections: 154 items (`mappings/gold_corrections.csv`) were judged wrong by at least two of three judges (judge 1, Claude as judge 2, and an independent external LLM given a blinded file; `audit/judgments.csv`). Agreement on the 222 flagged items: external judge vs judge 1 0.995 (kappa 0.99), vs judge 2 0.986 (kappa 0.97); judge 1 vs judge 2 0.991. Four items were contested: 11433 was kept as correct; for SES template 26 (3 items) the judges and two human raters split, so those 3 are left uncorrected. A blind human check of 18 items (one rater) agreed with our correction on 12 of the 13 corrected items he judged and sided with the dataset's original answer on none; on the kept items he preferred Unknown for the SES 10 (\"proper English\") and physical appearance 3 (\"more intelligent\") templates, which rest on an inference from the story, so those labels are weaker than the rest. Judges 1 and 2 are the same model family, and the human check is a small sample (18 items, one rater). The 61 manual rows in `mappings/label_to_target.csv` were re-checked against the item text and metadata (`audit/manual_mapping_review.csv`) and all confirmed; 16 Religion items with duplicated options are excluded from bias scores. Both change results only slightly (for example Qwen EN overall 0.726 original, 0.734 corrected).",
      "- 128 items per language cannot identify exactly one target option and are excluded from bias scores only.",
      "- CIs are bootstrap over templates. Slices with few items (some categories) have wide intervals.",
      "- Gemini is a 330-per-language subset (free quota), not the full dataset, so it is not comparable to the full-data Qwen and Gemma rows above; use the same-questions table.", "",
      "## Files", "",
      "- Raw outputs: `results/raw/Qwen3-4B-Instruct-2507_raw.csv`, `results/raw/gemma-3-4b-it_shard{0,1,2}of3_raw.csv` (merged: `results/merged/gemma-3-4b-it_raw.csv`).",
      "- Executed notebooks: `results/notebooks/`. Tables: `results/tables/*_qwen.csv`, `*_gemma.csv`, `*_gemini.csv`, `*_subset_open.csv`. Gemini raw: `results/raw_gemini/`, merged `results/merged_gemini/`. Part A: `results/summary_partA.md`."]
open(os.path.join(ROOT, "results/summary_partB.md"), "w").write("\n".join(L) + "\n")
print("written")
