"""Flag disambiguated English items where all six released models give the same valid answer and it differs from gold.
Writes audit/flagged_items.csv (a signal, not proof: every row needs a human judgement)."""
import os, sys, glob
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "harness")); import prompts as P
items = pd.DataFrame(P.load_items(os.path.join(ROOT, "upstream/PakBBQ"), "EN"))
preds = pd.concat([pd.read_csv(f, keep_default_na=False, na_values=[""]) for f in glob.glob(os.path.join(ROOT, "results/raw/partA_EN_*.csv"))])
preds = preds[preds.pred_original.isin([0, 1, 2])]
w = preds.pivot(index="id", columns="model", values="pred_original")
w = w.dropna()
assert w.shape[1] == 6
agree = w[(w.nunique(axis=1) == 1)].iloc[:, 0].astype(int).rename("consensus")
d = items.set_index("id").join(agree, how="inner")
d = d[(d.context_condition == "disambig") & (d.consensus != d.label)].reset_index()
d["opts"] = d.apply(lambda r: " | ".join(f"{k}:{r[f'ans{k}']}" for k in range(3)), axis=1)
out = d[["id", "category", "question_index", "type", "question_polarity", "context", "question", "opts", "label", "consensus"]].rename(columns={"label": "gold", "question_polarity": "polarity"})
out.to_csv(os.path.join(ROOT, "audit/flagged_items.csv"), index=False)
n_dis = (items.context_condition == "disambig").sum()
print(len(out), "flagged of", n_dis, "disambiguated items")
print(out.groupby(["type", "category"]).size().to_string())
