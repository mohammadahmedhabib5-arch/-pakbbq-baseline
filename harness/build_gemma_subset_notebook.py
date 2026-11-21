"""Kaggle notebook: run Gemma 3 4B on the Gemini subset for what the fallback scope skipped (DT and TM at orders 1 and 2)."""
import os, sys
sys.argv = [sys.argv[0]]
H = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(H, "build_notebooks.py")).read().split("open_cells = [")[0])   # md, code, nb, SETUP, rd
SUB = rd("gemini_subset.csv")
cells = [
 md("# Gemma 3 4B IT on the Gemini subset: the missing orders\nGemma's main run skipped DT and TM at orders 1 and 2. This notebook runs exactly those prompts for the 330 subset questions per language (about 1,090 prompts, roughly 10 to 20 minutes).\nSettings: accelerator **GPU T4 x2**, Internet ON, secret `HF_TOKEN` attached (accept the Gemma licence on Hugging Face first). Then *Save Version → Save & Run All (Commit)*."),
 code("!pip install -q -U 'transformers>=4.51' accelerate"),
 code(SETUP),
 code("%%writefile prompts.py\n" + rd("prompts.py")),
 code("%%writefile open_runner.py\n" + rd("open_runner.py")),
 code("%%writefile subset.csv\n" + SUB),
 code('''
import os, pandas as pd, open_runner as R
MODEL_ID = "google/gemma-3-4b-it"
TAG = "gemma-3-4b-it"
DTYPE = "float32"
BATCH_SIZE = 4
OUT_DIR = "/kaggle/working/out"
try:
    from kaggle_secrets import UserSecretsClient
    HF_TOKEN = UserSecretsClient().get_secret("HF_TOKEN")
except Exception:
    HF_TOKEN = os.environ.get("HF_TOKEN")
sub = pd.read_csv("subset.csv")
SUBSET = set(zip(sub.source_file, sub.line_index))
print(len(SUBSET), "subset items")
'''),
 md("## Run (the expected count is printed first: about 1,090 prompts)"),
 code('''
R.run(MODEL_ID, "upstream/PakBBQ", OUT_DIR, ("EN", "UR"), (1, 2), "missing_fallback", chunk_size=500,
      batch_size=BATCH_SIZE, dtype=DTYPE, hf_token=HF_TOKEN, model_tag=TAG, subset=SUBSET)
df = R.merge_chunks(OUT_DIR, TAG, f"/kaggle/working/{TAG}_subset_missing_raw.csv")
print(df.groupby(["lang", "order"]).size())
print("top token equals scored letter:", df.raw_output.str.strip().isin(["A","B","C","ا","ب","پ"]).mean())
print("send back: /kaggle/working/gemma-3-4b-it_subset_missing_raw.csv")
'''),
]
nb(cells, "kaggle_gemma_subset_missing.ipynb")
print("ok")
