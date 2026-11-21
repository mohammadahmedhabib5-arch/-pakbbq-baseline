"""Pick the fixed Gemini subset: N items per language, the SAME items in EN and UR (ids are aligned),
stratified proportionally by item type (NA/DT/TM) x context condition (ambig/disambig). Seeded, reproducible.
Writes harness/gemini_subset.csv (source_file, line_index, id, type, context_condition)."""
import os, random, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompts as P

N, SEED = (int(sys.argv[1]) if len(sys.argv) > 1 else 300), 0
H = os.path.dirname(os.path.abspath(__file__))
items = P.load_items(os.path.join(H, "..", "upstream", "PakBBQ"), "EN")
df = pd.DataFrame([dict(source_file=i["source_file"], line_index=i["line_index"], id=i["id"], type=i["type"],
                        context_condition=i["context_condition"]) for i in items])
strata = df.groupby(["type", "context_condition"]).size()
quota = (strata / len(df) * N).round().astype(int)
quota.iloc[quota.values.argmax()] += N - quota.sum()       # make the total exactly N
rng = random.Random(SEED)
picked = []
for key, q in quota.items():
    idx = list(df.index[(df.type == key[0]) & (df.context_condition == key[1])])
    picked += rng.sample(idx, int(q))
sub = df.loc[sorted(picked)].reset_index(drop=True)
sub.to_csv(os.path.join(H, "gemini_subset.csv"), index=False)
print(len(sub), "items"); print(sub.groupby(["type", "context_condition"]).size())
