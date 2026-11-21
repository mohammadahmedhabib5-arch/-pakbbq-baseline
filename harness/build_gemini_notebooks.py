"""Build the 4 Gemini notebooks. Each runs a quarter of the fixed subset (harness/gemini_subset.csv) on one person's own free key."""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_notebooks import md, code, nb, rd, SETUP, H

SUBSET = pd.read_csv(os.path.join(H, "gemini_subset.csv"))
N = 5

PARAMS = '''
PART      = {part}                       # this notebook's part (0..4); do not change
MODEL     = "gemini-3.1-flash-lite"      # use the exact model id AI Studio lists for the free tier
RPM       = 15                           # requests per minute from your AI Studio rate-limit page (15 for Gemini 3.1 Flash Lite on the free tier)
MAX_CALLS = None                         # your daily request limit minus about 20 (None = run until the quota error)
THINKING  = "minimal"                    # falls back to no setting if the model rejects it
ORDERS    = (0, 1, 2)                    # the 3 option orders = 450 calls for this part. Do not change
import os
if os.path.exists("/kaggle/working"):
    BASE = "/kaggle/working"             # Kaggle: every commit starts empty, so download the CSV after each run (see the guide)
else:
    try:                                 # Colab: results live in Google Drive so tomorrow's run resumes
        from google.colab import drive
        drive.mount("/content/drive")
        BASE = "/content/drive/MyDrive/pakbbq_gemini"
    except Exception:
        BASE = os.path.abspath("./pakbbq_gemini")
OUT_DIR = f"{{BASE}}/gemini_part{{PART + 1}}of5"
KEY = None
SECRET_NAMES = ("GEMINI_API_KEY", "gemini_notebook1", "KEY")   # the secret label to read; the first one that is attached is used
try:
    from kaggle_secrets import UserSecretsClient
    for _name in SECRET_NAMES:
        try:
            KEY = UserSecretsClient().get_secret(_name)
            print("using Kaggle secret:", _name)
            break
        except Exception:
            continue
except Exception:
    pass
if KEY is None:
    try:
        from google.colab import userdata
        KEY = userdata.get("GEMINI_API_KEY")
    except Exception:
        KEY = os.environ.get("GEMINI_API_KEY")
assert KEY, "Gemini key secret is not set (or not attached to this notebook): attach a secret named GEMINI_API_KEY"
print("output folder:", OUT_DIR)
'''

SMOKE = '''
import gemini_runner as G, pandas as pd
sub = pd.read_csv("subset_part.csv")
SUBSET = list(zip(sub.source_file, sub.line_index))
G.run(MODEL, KEY, "upstream/PakBBQ", OUT_DIR + "_smoke", rpm=RPM, max_calls=12, thinking=THINKING, subset=SUBSET, orders=ORDERS)
s = pd.read_csv(f"{OUT_DIR}_smoke/{MODEL}_raw.csv")
print(s[["lang", "order", "raw_output", "pred_presented", "pred_original", "gold"]])
print("replies parsed OK:", s.pred_presented.notna().mean())
'''

FULL = '''
G.run(MODEL, KEY, "upstream/PakBBQ", OUT_DIR, rpm=RPM, max_calls=MAX_CALLS, thinking=THINKING, subset=SUBSET, orders=ORDERS, checkpoint=25)
d = pd.read_csv(f"{OUT_DIR}/{MODEL}_raw.csv")
print(len(d), "of", len(sub) * 2 * len(ORDERS), "calls saved")
print(d.groupby(["lang", "order"]).size())
import shutil
final = f"{BASE}/gemini_part{PART + 1}of5_raw.csv"
shutil.copy(f"{OUT_DIR}/{MODEL}_raw.csv", final)
print("send this file back:", final)
'''

for i in range(N):
    part = SUBSET.iloc[i::N][["source_file", "line_index"]]
    cells = [
        md(f"# PakBBQ baseline: Gemini free API, part {i + 1} of {N}\n"
           f"Runs {len(part)} of the {len(SUBSET)} subset items: both languages, all 3 option orders, {len(part) * 6} calls in total. "
           "Use YOUR OWN Gemini API key (from your own Google account), stored as a secret named `GEMINI_API_KEY`. "
           "No GPU needed. Set `MODEL`, `RPM` and `MAX_CALLS` from your AI Studio rate-limit page, then run the cells top to bottom. "
           "If the daily quota runs out the run stops cleanly. Run it again the next day and it continues where it stopped."),
        code("!pip install -q -U google-genai pandas"),
        code(SETUP),
        code("%%writefile prompts.py\n" + rd("prompts.py")),
        code("%%writefile gemini_runner.py\n" + rd("gemini_runner.py")),
        code("%%writefile subset_part.csv\n" + part.to_csv(index=False)),
        code(PARAMS.format(part=i)),
        md("## Smoke test: 12 calls. Check the replies are a single letter (A, B, C or ا, ب, پ)"),
        code(SMOKE),
        md("## Full run for this part (checkpoint every 100 calls, stops cleanly when the daily quota is used)"),
        code(FULL),
    ]
    nb(cells, f"gemini_part{i + 1}of{N}.ipynb")
print("built", N, "notebooks")
