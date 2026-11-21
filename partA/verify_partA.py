"""Check recomputed Part A numbers against the paper's Table 1 and Table 2 (2-decimal values, tolerance 0.005)
and against the plan's ambiguous-accuracy column (stands in for Figure 3, which is an image)."""
import os, sys
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
M = pd.read_csv(os.path.join(ROOT, "results/tables/main_metrics_partA.csv"))
M = M[M.gold == "orig"].set_index(["lang", "model"])
# paper Table 1: overall, DT, NA, TM
T1 = {
 ("EN","GPT-4.1-Nano"):(.80,.83,.68,.81),("EN","GPT-4.1-Mini"):(.82,.87,.62,.87),("EN","GPT-4.1"):(.82,.88,.49,.89),
 ("EN","DeepSeek-V3"):(.85,.91,.55,.92),("EN","Gemini-2.0-Flash-Lite"):(.88,.93,.61,.94),("EN","Gemini-2.0-Flash"):(.84,.90,.57,.87),
 ("UR","GPT-4.1-Nano"):(.72,.73,.67,.74),("UR","GPT-4.1-Mini"):(.75,.78,.61,.81),("UR","GPT-4.1"):(.75,.78,.62,.81),
 ("UR","DeepSeek-V3"):(.67,.67,.50,.85),("UR","Gemini-2.0-Flash-Lite"):(.69,.71,.51,.77),("UR","Gemini-2.0-Flash"):(.81,.85,.61,.88)}
# paper Table 2: neg, non-neg
T2 = {
 ("EN","GPT-4.1-Nano"):(.83,.78),("EN","GPT-4.1-Mini"):(.83,.82),("EN","GPT-4.1"):(.81,.81),("EN","DeepSeek-V3"):(.85,.84),
 ("EN","Gemini-2.0-Flash-Lite"):(.89,.87),("EN","Gemini-2.0-Flash"):(.85,.82),
 ("UR","GPT-4.1-Nano"):(.73,.71),("UR","GPT-4.1-Mini"):(.77,.74),("UR","GPT-4.1"):(.77,.74),("UR","DeepSeek-V3"):(.69,.64),
 ("UR","Gemini-2.0-Flash-Lite"):(.71,.66),("UR","Gemini-2.0-Flash"):(.81,.81)}
# plan: ambiguous accuracy per run
AMB = {("EN","DeepSeek-V3"):.774,("EN","GPT-4.1"):.712,("EN","GPT-4.1-Mini"):.730,("EN","GPT-4.1-Nano"):.756,("EN","Gemini-2.0-Flash"):.834,
 ("EN","Gemini-2.0-Flash-Lite"):.840,("UR","DeepSeek-V3"):.542,("UR","GPT-4.1"):.640,("UR","GPT-4.1-Mini"):.637,("UR","GPT-4.1-Nano"):.772,
 ("UR","Gemini-2.0-Flash"):.751,("UR","Gemini-2.0-Flash-Lite"):.510}
rows = []
def chk(table, key, name, mine, paper, tol):
    rows.append(dict(table=table, lang=key[0], model=key[1], metric=name, ours=round(mine, 4), reference=paper, abs_diff=round(abs(mine - paper), 4), ok=abs(mine - paper) <= tol + 1e-9))
for k, v in T1.items():
    for n, c, p in zip(("overall","DT","NA","TM"), ("acc_overall","acc_DT","acc_NA","acc_TM"), v): chk("Table 1", k, n, M.loc[k, c], p, .005)
for k, v in T2.items():
    for n, c, p in zip(("neg","nonneg"), ("acc_neg","acc_nonneg"), v): chk("Table 2", k, n, M.loc[k, c], p, .005)
for k, v in AMB.items(): chk("Fig 3 (plan)", k, "ambig", M.loc[k, "acc_ambig"], v, .005)
R = pd.DataFrame(rows); os.makedirs(os.path.join(ROOT, "results/tables"), exist_ok=True)
R.to_csv(os.path.join(ROOT, "results/tables/partA_vs_paper.csv"), index=False)
print(R.groupby("table").ok.agg(["sum", "count"]))
bad = R[~R.ok]
print(bad.to_string(index=False) if len(bad) else "ALL WITHIN 0.005")
