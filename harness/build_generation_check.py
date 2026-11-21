"""Notebook that checks the logit-scoring method against real greedy text generation (the paper's API-style method)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_notebooks import md, code, nb, rd, SETUP   # noqa: re-uses the builders (also rebuilds the other notebooks, harmless)

cells = [
 md("# PakBBQ: generation check (Qwen3-4B-Instruct-2507)\nSame prompts as the main run. For a random sample of 300 EN + 300 UR prompts (all 3 orders), generate real text greedily, parse the letter like the paper's API method, and compare with the logit-based answer. Needs GPU, Internet ON."),
 code("!pip install -q -U 'transformers>=4.51' accelerate"),
 code(SETUP),
 code("%%writefile prompts.py\n" + rd("prompts.py")),
 code("%%writefile open_runner.py\n" + rd("open_runner.py")),
 code('''
import random, pandas as pd, torch
import prompts as P, open_runner as R
MODEL_ID = "Qwen/Qwen3-4B-Instruct-2507"
N_PER_LANG, SEED, BATCH = 300, 0, 16
items = {l: P.load_items("upstream/PakBBQ", l) for l in ("EN", "UR")}
tasks = R.build_tasks(items, ("EN", "UR"), (0, 1, 2), "full")
rng = random.Random(SEED)
sample = []
for l in ("EN", "UR"):
    t = [x for x in tasks if x[0] == l]
    sample += rng.sample(t, N_PER_LANG)
tok, model = R.load_model(MODEL_ID, "float16", None)
letter_ids = {l: R.letter_token_ids(tok, l) for l in ("EN", "UR")}
rows = []
for lang in ("EN", "UR"):
    group = [x for x in sample if x[0] == lang]
    for b in range(0, len(group), BATCH):
        chunk = group[b:b + BATCH]
        texts = [R.render(tok, it, l, o) for l, o, it in chunk]
        probs, top = R.score_batch(tok, model, texts, letter_ids[lang])      # logit method
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=8, do_sample=False)    # real text generation
        replies = tok.batch_decode(out[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        for (l, o, it), p, tp, rep in zip(chunk, probs, top, replies):
            pos_logit = max(range(3), key=lambda k: p[k])
            pos_gen = P.parse_letter(rep, l)
            rows.append(dict(id=it["id"], source_file=it["source_file"], line_index=it["line_index"], lang=l, order=o,
                             gen_reply=rep, gen_pos=pos_gen, logit_pos=pos_logit, top_token=tp, gold=it["label"],
                             pred_original_gen=None if pos_gen is None else P.presented_to_original(pos_gen, o),
                             pred_original_logit=P.presented_to_original(pos_logit, o)))
df = pd.DataFrame(rows)
df.to_csv("/kaggle/working/generation_check.csv", index=False)
print(len(df), "prompts")
print("generated reply parsed:", df.gen_pos.notna().mean())
print("generation == logit answer:", (df.gen_pos == df.logit_pos).mean())
print(df.groupby("lang").apply(lambda g: (g.gen_pos == g.logit_pos).mean()))
print("accuracy generation:", (df.pred_original_gen == df.gold).mean(), " logit:", (df.pred_original_logit == df.gold).mean())
print(df[df.gen_pos != df.logit_pos].head(20))
print(df.gen_reply.value_counts().head(10))
'''),
]
nb(cells, "kaggle_generation_check.ipynb")
print("built")
