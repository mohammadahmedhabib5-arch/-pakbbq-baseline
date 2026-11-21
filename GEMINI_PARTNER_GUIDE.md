# Gemini run: step-by-step guide for a teammate

You are running one part of the Gemini test for our PakBBQ project. It takes about 20 minutes of your time on the first day, then a few minutes a day until it finishes. No GPU and no coding needed. You copy settings from one web page and press play.

## What we are running (and which data we use)

- We use a **fixed subset**, not the full dataset. The full dataset is 103,080 questions and the free Gemini quota would take months. The subset is **330 questions per language (660 in total)**, each asked in **all 3 option orders** (the same test the paper does, so we can compare fairly with Qwen and Gemma).
- That is 1,980 calls in total, split into **5 equal parts of 396 calls**, one per teammate, each with **their own** free Gemini key.
- Each key's free quota is **500 calls a day**. Your part uses 396 calls plus 12 for the smoke test = 408, which leaves about 90 calls spare for retries. It fits in **one day**. About 30 to 40 minutes of waiting.
- The subset is fixed (random but seeded) and the same for everyone, so the five parts fit together. **Do not change the notebook's questions, prompts, `ORDERS` or `PART` number.**

| Part | Notebook file (in the `harness` folder) | Calls | Who |
|---|---|---|---|
| 1 of 5 | `gemini_part1of5.ipynb` | 396 | |
| 2 of 5 | `gemini_part2of5.ipynb` | 396 | |
| 3 of 5 | `gemini_part3of5.ipynb` | 396 | |
| 4 of 5 | `gemini_part4of5.ipynb` | 396 | |
| 5 of 5 | `gemini_part5of5.ipynb` | 396 | |

**Rules:**
- Five parts, five different people, **each with their own Google account and key**. Do not make extra accounts and do not share one key between parts.
- **Do not use your key for anything else on the day you run**, or the 500 calls may run out. If your key was already used today (for example by an earlier test), wait until the quota resets at about 1 pm Pakistan time.

## Before you start (5 minutes)

You need: a Google account, the notebook file for your part, and a browser.

### Step 1. Get your free Gemini API key
1. Go to https://aistudio.google.com/app/apikey and sign in with your own Google account.
2. Click **Create API key**. Pick any project (or let it create one).
3. Copy the key and keep it private. Do not paste it in chat, in the notebook cells or in a file we share.

### Step 2. Read your daily limits (this is important)
1. Go to https://aistudio.google.com/rate-limit (sign in with the same account).
2. Find the model **Gemini 3.1 Flash-Lite** in the list.
3. Write down three things:
   - **The exact model name** as written there. It should look like `gemini-3.1-flash-lite`.
   - **RPM** = requests per minute.
   - **RPD** = requests per day.
   - When we checked (our project, free tier): Gemini 3.1 Flash Lite shows **RPM 15, TPM 250K, RPD 500**. Your numbers should be the same. If yours differ, use yours.
4. If the model is not listed at all for the free tier, stop here and tell us.

## Running it (Google Colab, recommended)

Colab keeps your results in your Google Drive, so tomorrow's run continues where today's stopped.

### Step 3. Open the notebook in Colab
1. Go to https://colab.research.google.com and sign in.
2. Click **File → Upload notebook** and choose your `gemini_partXof5.ipynb`.
3. Leave the runtime on the default (CPU). You do not need a GPU.

### Step 4. Add your key as a secret
1. On the left side of Colab click the **key icon** (Secrets).
2. Click **Add new secret**. The name must be exactly **`GEMINI_API_KEY`**. The value is your key from Step 1.
3. Turn on the **Notebook access** switch next to it.

### Step 5. Fill in 3 numbers
Find the cell that starts with `PART = ...` and change only these lines:

```
MODEL     = "gemini-3.1-flash-lite"   <- the exact model name from Step 2
RPM       = 15                        <- your RPM from Step 2 (15 on the free tier)
MAX_CALLS = None                      <- leave as None. Your part needs 396 calls, which fits in one day.
```

Do not change the line `ORDERS = (0, 1, 2)`. Your part is 396 calls in total (66 questions in English and the same 75 in Urdu, each asked in 3 option orders).

### Step 6. Run the cells in order
Run each cell from the top with **Shift+Enter**, one at a time, and wait for it to finish before the next.

1. The cells that install and download things (the first 5 or so). Colab may ask to connect to Google Drive: click **Allow**.
2. The settings cell (`PART = ...`). It should print `output folder: ...`. If it says `GEMINI_API_KEY secret is not set`, go back to Step 4.
3. **The smoke test cell.** It makes 12 calls and prints a small table.
   - Check that the line says **`replies parsed OK: 1.0`**.
   - Check that the `raw_output` column holds single letters (A, B, C, or ا ب پ).
   - If not, stop and send us a screenshot. Do not run the full cell.
4. **The full run cell.** This is the main one. It prints progress every 100 calls.

### Step 7. What happens at the end
- The full run finishes by itself after about 30 to 40 minutes (396 calls, one call every 4 to 6 seconds). It prints `396 of 396 calls saved` and the file name to send back.
- If you hit a limit you will see `Stopping cleanly, quota used`. **That is fine, nothing is lost.** Run the notebook again the next day, from the top, and it continues where it stopped.
- The quota resets at about 1 pm Pakistan time. If you run before 1 pm, your 500 calls count for the previous day, so you can also run again right after 1 pm.

### Step 8. Send the result back
In your Google Drive there is a folder `pakbbq_gemini`. Inside it find the file named **`gemini_partXof5_raw.csv`** (X is your part number). Send us that one file. Do not rename it.

## If something goes wrong

| What you see | What to do |
|---|---|
| `GEMINI_API_KEY secret is not set` | Redo Step 4. The name must match exactly, and Notebook access must be on. |
| Smoke test says `replies parsed OK` less than 1.0, or `raw_output` is empty | Stop and send us the table as a screenshot. |
| Error mentioning the model name or `404` | Your model name is wrong. Copy it again exactly from AI Studio (Step 2). |
| Error mentioning `thinking` | Change `THINKING = "minimal"` to `THINKING = None` in the settings cell and run it again. |
| `429` or `RESOURCE_EXHAUSTED` | You hit the limit. Lower `RPM` by a few and run again, or wait until tomorrow. |
| Colab disconnected or the tab closed | Open the notebook again and run from the top. It resumes. |
| Nothing prints for a long time | That is normal, it waits between calls. At RPM 15 it makes a call every 4 seconds. |

## Alternative: Kaggle instead of Colab

Possible, but Colab is easier. On Kaggle every Save & Run All starts from an empty folder, so you must download the CSV after each day and cannot resume automatically. Use Colab unless you cannot.

## For us (not for the teammate)

When all 5 files are in, put them in `results/raw/` (or `results/raw_gemini/`) and tell Claude. We will merge them, score Gemini with the 3-order vote on the same 330 questions per language as Qwen and Gemma, and add it to the summary. Gemini will be reported as a subset result with wider confidence intervals.
