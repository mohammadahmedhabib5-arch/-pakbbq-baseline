# Gemini run: super simple steps

You will press a few buttons on Kaggle and wait about 40 minutes. You do not need to write any code.

**Your part number:** ______ (1, 2, 3, 4 or 5)
**Your file:** `gemini_part_of5.ipynb` (fill in your number, for example `gemini_part3of5.ipynb`)

---

## STEP 1. Get your free key (5 minutes)

1. Open https://aistudio.google.com/app/apikey
2. Log in with **your own** Google account.
3. Click **Create API key**.
4. Click **Copy**. That long text is your key.
5. Keep it secret. **Do not paste it in WhatsApp or in the notebook.**

## STEP 2. Make a new Kaggle notebook and put our file in it

1. Open https://www.kaggle.com/code and click **New Notebook**.
2. At the top left click **File**, then **Import Notebook**.
3. Choose **your file** (the one with your number) and click **Import**.
4. You should see a title that says "Gemini free API, part __ of 5".

## STEP 3. Check 2 settings (very important)

Look at the right side. Click **Session options** to open it.

- **Accelerator** must say **None**. If it says GPU, click it and pick **None**.
- **Internet** must be **ON**.

## STEP 4. Put your key in as a secret

1. At the top click **Add-ons**, then **Secrets**.
2. Click **Add Secret**.
3. Name it exactly: `GEMINI_API_KEY`
4. In the value box paste your key. Save it.
5. Now **tick the little box** next to `GEMINI_API_KEY` so it is attached to this notebook. (If you forget this, it will not work!)

## STEP 5. Press the big button

1. Top right, click **Save Version**.
2. Make sure it says **Save & Run All (Commit)**.
3. Click **Save**.
4. Done! It now runs on Kaggle's computers. **You can close your laptop.**

> **Do not** open the same notebook in two tabs. Do not press the "Run All" at the top. Only use **Save Version**.

## STEP 6. Wait and check (about 40 minutes)

- Open your notebook, click the **Logs** tab.
- After about 2 minutes you should see **`replies parsed OK: 1.0`**. That is good.
- Every 25 calls it prints a line like `25 calls this session`. Good.
- At the end it says **`396 of 396 calls saved`**. You are finished.

## STEP 7. Send me the result

1. When the version says it is done, click the **Output** tab.
2. Find the file called **`gemini_partXof5_raw.csv`** (X is your number).
3. Download it and **send me that file**. Do not rename it.

---

## If something looks wrong

| What you see | What to do |
|---|---|
| "key is not set" error | Redo Step 4. Make sure the box is ticked. |
| `replies parsed OK` is not 1.0 | Stop. Send me a screenshot. |
| `404` or "model not found" | Send me a screenshot. |
| `429` or "quota" | Your key ran out for today. Try again tomorrow. It continues where it stopped. |
| `408` or "timeout" | It retries by itself. Just wait. |
| It says "failed to run" | Send me a screenshot of the Logs tab. |

## Rules (please read)

- Use only **your own** Google account and key.
- **Do not use your key for anything else today.** It can only do 500 calls a day and we use about 410.
- Do **not** share your key with anyone.
- If you already used the key today, wait until tomorrow.
