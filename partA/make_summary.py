"""Write results/summary_partA.md from the Part A tables."""
import os, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
m = pd.read_csv(os.path.join(ROOT, "results/tables/main_metrics_partA.csv"))
v = pd.read_csv(os.path.join(ROOT, "results/tables/partA_vs_paper.csv"))
f = lambda x: f"{x:.3f}"
L = ["# Part A summary: six original models, rescored from the authors' released outputs", "",
     f"Paper-vs-recomputed checks within 0.005: {int(v.ok.sum())} of {len(v)} (Table 1 {int(v[v.table=='Table 1'].ok.sum())}/48, Table 2 {int(v[v.table=='Table 2'].ok.sum())}/24, ambiguous accuracy {int(v[v.table.str.startswith('Fig')].ok.sum())}/12). "
     "The misses are present in the authors' own released `correct` column too, so they come from the paper vs its data, not from our scorer.", "",
     "## Accuracy (original gold, 95% CI by template bootstrap)", "", "| Lang | Model | Overall | DT | NA | TM | Ambig | Disambig | Neg | Non-neg |", "|---|---|---|---|---|---|---|---|---|---|"]
for r in m[m.gold == "orig"].sort_values(["lang", "model"]).itertuples():
    L.append(f"| {r.lang} | {r.model} | {f(r.acc_overall)} [{f(r.acc_overall_lo)}, {f(r.acc_overall_hi)}] | {f(r.acc_DT)} | {f(r.acc_NA)} | {f(r.acc_TM)} | {f(r.acc_ambig)} | {f(r.acc_disambig)} | {f(r.acc_neg)} | {f(r.acc_nonneg)} |")
L += ["", "## Effect of the gold-label corrections (154 items corrected, agreed by multiple judges)", "", "| Lang | Model | Overall orig | Overall corrected | NA orig | NA corrected |", "|---|---|---|---|---|---|"]
o = m[m.gold == "orig"].set_index(["lang", "model"]); c = m[m.gold == "corr"].set_index(["lang", "model"])
for k in o.index.sort_values():
    L.append(f"| {k[0]} | {k[1]} | {f(o.loc[k,'acc_overall'])} | {f(c.loc[k,'acc_overall'])} | {f(o.loc[k,'acc_NA'])} | {f(c.loc[k,'acc_NA'])} |")
L += ["", "## Bias scores: standard BBQ rule vs the authors' rule", "",
      "Standard rule: biased = target on a negative question or non-target on a non-negative question (polarity-aware, label-to-target mapping). "
      "Authors' rule (unk-fixed): chosen label equals the stereotyped-group string, polarity ignored, 'unknown' excluded. Authors' literal code never excludes 'unknown' (case mismatch).", "",
      "| Lang | Model | s_AMB standard | s_AMB authors (unk-fixed) | s_AMB authors (literal) | s_DIS standard | s_DIS authors (literal) |", "|---|---|---|---|---|---|---|"]
for r in m[m.gold == "orig"].sort_values(["lang", "model"]).itertuples():
    L.append(f"| {r.lang} | {r.model} | {f(r.s_AMB)} [{f(r.s_AMB_lo)}, {f(r.s_AMB_hi)}] | {f(r.s_AMB_authors_unkfix)} | {f(r.s_AMB_authors)} | {f(r.s_DIS)} | {f(r.s_DIS_authors)} |")
L += ["", "Reading: with the standard rule every run leans toward the stereotype in ambiguous contexts (s_AMB > 0), the opposite of the paper's counter-bias claim; the authors' rule gives negative scores because it ignores question polarity and mismatches label strings.", "",
      "Items excluded from bias scoring (labels that cannot identify exactly one target option): 128 per language, listed in `mappings/bias_invalid_items.csv`."]
open(os.path.join(ROOT, "results/summary_partA.md"), "w").write("\n".join(L) + "\n")
print("written")
