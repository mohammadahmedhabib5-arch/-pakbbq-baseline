"""Generate the two Kaggle/Colab notebooks with prompts.py and the runner inlined (%%writefile cells),
so each notebook is a single self-contained upload."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
def rd(f): return open(os.path.join(H, f), encoding="utf-8").read()
def md(t): return {"cell_type": "markdown", "metadata": {}, "source": t.strip("\n").splitlines(True)}
def code(t): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t.strip("\n").splitlines(True)}
def nb(cells, name):
    d = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    json.dump(d, open(os.path.join(H, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

SETUP = '''
import subprocess, os
if not os.path.exists("upstream"):
    subprocess.run("git clone --depth 1 https://github.com/Hashmat02/PakBBQ-A-Culturally-Adapted-Bias-Benchmark-for-QA upstream", shell=True, check=True)
print(subprocess.run("git -C upstream rev-parse HEAD", shell=True, capture_output=True, text=True).stdout)  # expect c079dbae2d676f4e3bb82982144d6d4ac10436d4
'''

open_cells = [
 md("# PakBBQ baseline: open models (Qwen3-4B-Instruct-2507, Gemma 3 4B IT)\nSettings: accelerator GPU (P100 or T4 x2), Internet ON, secret `HF_TOKEN` attached (needed for Gemma; accept the licence on Hugging Face first).\nRun the cells top to bottom: smoke test, timing test, then the full run via *Save Version → Save & Run All*. Finished chunks are skipped on restart."),
 code("!pip install -q -U 'transformers>=4.51' accelerate"),
 code(SETUP),
 code("%%writefile prompts.py\n" + rd("prompts.py")),
 code("%%writefile open_runner.py\n" + rd("open_runner.py")),
 code('''
# ---- parameters (the only cell to edit) ----
MODEL_ID   = "Qwen/Qwen3-4B-Instruct-2507"      # or "google/gemma-3-4b-it"
LANGS      = ("EN", "UR")
ORDERS     = (0, 1, 2)
SCOPE      = "full"                              # "full" or "fallback" (order 0 for all + all orders for NA)
CHUNK_SIZE = 2000
SHARD      = (0, 1)                              # (i, n): this notebook runs chunks with index % n == i. Use (0,3), (1,3), (2,3) in three notebooks
BATCH_SIZE = 16                                  # raise until GPU memory is nearly full
DTYPE      = "float16"                           # Gemma: if NaN error, set "float32"
DATA_ROOT  = "upstream/PakBBQ"
OUT_DIR    = "/kaggle/working/out"
TAG        = MODEL_ID.split("/")[-1]
try:
    from kaggle_secrets import UserSecretsClient
    HF_TOKEN = UserSecretsClient().get_secret("HF_TOKEN")
except Exception:
    HF_TOKEN = os.environ.get("HF_TOKEN")        # Colab: userdata / env
'''),
 md("## 1. Smoke test: 50 items per (language, order) group, all 3 orders, both languages\nCheck in the output: letter tokens are single tokens (no WARNING), no NaN, `raw_output` usually equals the predicted letter."),
 code('''
import open_runner as R, pandas as pd, importlib
R.run(MODEL_ID, DATA_ROOT, "/kaggle/working/smoke", LANGS, ORDERS, SCOPE, chunk_size=10**6, batch_size=BATCH_SIZE,
      per_group=50, dtype=DTYPE, hf_token=HF_TOKEN, model_tag=TAG + "_smoke")
s = pd.read_csv("/kaggle/working/smoke/" + TAG + "_smoke_chunk0000.csv")
s["top_is_letter"] = s.raw_output.str.strip().isin(["A","B","C","ا","ب","پ"])
print(s.groupby(["lang","order"]).top_is_letter.mean())
print(s[["lang","order","p_A","p_B","p_C","raw_output","pred_presented","pred_original","gold"]].head(12))
print("letter-prob mass:", (s.p_A+s.p_B+s.p_C).describe())
'''),
 md("## 2. Timing test: 500 prompts per language, order 0\nFull-run estimate = seconds per prompt × 103,080. If under 10 h: SCOPE = \"full\", else \"fallback\" (46,296 prompts)."),
 code('''
import time, shutil
shutil.rmtree("/kaggle/working/timing", ignore_errors=True)
t = time.time()
R.run(MODEL_ID, DATA_ROOT, "/kaggle/working/timing", LANGS, (0,), "full", chunk_size=10**6, batch_size=BATCH_SIZE,
      per_group=500, dtype=DTYPE, hf_token=HF_TOKEN, model_tag=TAG + "_timing")
spp = (time.time() - t) / 1000
print(f"~{spp:.3f} s/prompt (includes model load) -> full run ~ {spp*103080/3600:.1f} h, fallback ~ {spp*46296/3600:.1f} h")
'''),
 md("## 3. Full run (use Save Version → Save & Run All so it continues with the browser closed)"),
 code('''
R.run(MODEL_ID, DATA_ROOT, OUT_DIR, LANGS, ORDERS, SCOPE, chunk_size=CHUNK_SIZE, batch_size=BATCH_SIZE,
      dtype=DTYPE, hf_token=HF_TOKEN, model_tag=TAG, shard=SHARD)
df = R.merge_chunks(OUT_DIR, TAG, f"/kaggle/working/{TAG}_raw.csv")
print(df.groupby(["lang","order"]).size())
'''),
]
nb(open_cells, "kaggle_open_models.ipynb")
def variant(name, model, dtype, scope, shard):
    import copy
    cells = copy.deepcopy(open_cells)
    for c in cells:
        t = "".join(c["source"])
        if "MODEL_ID   =" in t and c["cell_type"] == "code":
            t = t.replace('MODEL_ID   = "Qwen/Qwen3-4B-Instruct-2507"', f'MODEL_ID   = "{model}"').replace('DTYPE      = "float16"', f'DTYPE      = "{dtype}"').replace('SCOPE      = "full"', f'SCOPE      = "{scope}"').replace("SHARD      = (0, 1)", f"SHARD      = {shard}").replace("BATCH_SIZE = 16", "BATCH_SIZE = 4 ")
            c["source"] = t.splitlines(True)
    nb(cells, name)
for i in range(3):
    variant(f"kaggle_gemma_shard{i}of3.ipynb", "google/gemma-3-4b-it", "float32", "fallback", (i, 3))

# The Gemini notebooks (4 parts) are built by build_gemini_notebooks.py

print("ok")
