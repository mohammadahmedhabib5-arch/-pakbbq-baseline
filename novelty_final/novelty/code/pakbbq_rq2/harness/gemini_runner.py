"""Gemini runner (free API tier), run from a Kaggle or Colab CPU session.

Same prompts and option orders as the open-model runner. Free quota is small, so prompts are
issued in the plan's priority order and the run stops cleanly when the daily quota is used:
  1. NA items, order 0, both languages
  2. NA items, orders 1 and 2
  3. DT and TM items, order 0
  4. DT and TM items, orders 1 and 2
Checkpoints: appends to a CSV every CHECKPOINT calls; resumes by skipping (id, lang, order) already saved.
Unparseable replies go to unparsed.csv and are NOT retried silently.
"""
import csv
import datetime
import os
import time

import pandas as pd

import prompts as P

COLUMNS = ["id", "source_file", "line_index", "lang", "model", "order", "p_A", "p_B", "p_C",
           "raw_output", "pred_presented", "pred_original", "gold", "run_date", "source"]


def subset_tasks(items_by_lang, langs, orders=(0, 1, 2)):
    """Fixed-subset mode: every order-0 prompt first (both languages), then order 1, then order 2.
    A run stopped by the daily quota is therefore always usable as a complete single-order result."""
    return [(lang, o, it) for o in orders for lang in langs for it in items_by_lang[lang]]


def priority_tasks(items_by_lang, langs, orders=(0, 1, 2), include_dt_tm=True):
    stages = [
        lambda it, o: it["type"] == "NA" and o == 0,
        lambda it, o: it["type"] == "NA" and o != 0,
        lambda it, o: it["type"] != "NA" and o == 0,
        lambda it, o: it["type"] != "NA" and o != 0,
    ]
    if not include_dt_tm:
        stages = stages[:2]
    tasks = []
    for stage in stages:
        for lang in langs:
            for o in orders:
                for it in items_by_lang[lang]:
                    if stage(it, o):
                        tasks.append((lang, o, it))
    return tasks


def make_client(api_key):
    from google import genai
    return genai.Client(api_key=api_key)


def call_once(client, model, system, user, thinking="minimal", max_tokens=64):
    """One generate_content call. Returns reply text. Tries the thinking setting, falls back without it."""
    from google.genai import types
    kwargs = dict(system_instruction=system, temperature=0.0, max_output_tokens=max_tokens)
    attempts = []
    if thinking:
        attempts.append(types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=thinking), **kwargs))
    attempts.append(types.GenerateContentConfig(**kwargs))
    last = None
    for cfg in attempts:
        try:
            r = client.models.generate_content(model=model, contents=user, config=cfg)
            return r.text or ""
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "thinking" in msg.lower() and "400" in msg:
                last = e
                continue
            raise
    raise last


class QuotaExhausted(Exception):
    pass


def run(model, api_key, data_root, out_dir, langs=("EN", "UR"), max_calls=None, rpm=10,
        checkpoint=100, thinking="minimal", include_dt_tm=True, limit_per_lang=None, max_retries=6, subset=None, orders=(0, 1, 2)):
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, f"{model}_raw.csv")
    unparsed_csv = os.path.join(out_dir, f"{model}_unparsed.csv")
    items_by_lang = {l: P.load_items(data_root, l) for l in langs}
    if limit_per_lang:
        items_by_lang = {l: v[:limit_per_lang] for l, v in items_by_lang.items()}
    if subset is not None:      # iterable of (source_file, line_index): run only these items, in subset order mode
        keep = {(str(a), int(b)) for a, b in subset}
        items_by_lang = {l: [it for it in v if (it["source_file"], it["line_index"]) in keep] for l, v in items_by_lang.items()}
    done = set()
    if os.path.exists(out_csv):
        d = pd.read_csv(out_csv)
        done = set(zip(d["id"].astype(int), d["lang"], d["order"].astype(int)))
    all_tasks = subset_tasks(items_by_lang, langs, orders) if subset is not None else priority_tasks(items_by_lang, langs, include_dt_tm=include_dt_tm)
    tasks = [t for t in all_tasks if (int(t[2]["id"]), t[0], t[1]) not in done]
    print(f"{len(done)} already saved, {len(tasks)} remaining")
    client = make_client(api_key)
    buf, calls, t_last = [], 0, 0.0
    gap = 60.0 / rpm

    def flush():
        nonlocal buf
        if not buf:
            return
        new = not os.path.exists(out_csv)
        pd.DataFrame(buf, columns=COLUMNS).to_csv(out_csv, mode="a", header=new, index=False)
        buf = []

    try:
        for lang, order, it in tasks:
            if max_calls is not None and calls >= max_calls:
                break
            msgs = P.build_messages(it, lang, order)
            wait = gap - (time.time() - t_last)
            if wait > 0:
                time.sleep(wait)
            reply, delay = None, 5.0
            for attempt in range(max_retries):
                t_last = time.time()
                try:
                    reply = call_once(client, model, msgs[0]["content"], msgs[1]["content"], thinking)
                    break
                except Exception as e:  # noqa: BLE001
                    s = str(e)
                    if "429" in s or "RESOURCE_EXHAUSTED" in s:
                        if "PerDay" in s or "per day" in s.lower() or "daily" in s.lower():
                            raise QuotaExhausted(s[:300])
                        time.sleep(delay)
                        delay = min(delay * 2, 120)
                        continue
                    transient = ("408", "499", "500", "502", "503", "504", "UNAVAILABLE", "DEADLINE_EXCEEDED",
                                 "Request Timeout", "Timeout", "timed out", "ConnectionError", "Connection reset",
                                 "RemoteProtocolError", "ReadError", "ConnectError")
                    if any(k in s for k in transient):          # temporary network or server problem: wait and retry
                        time.sleep(delay)
                        delay = min(delay * 2, 120)
                        continue
                    raise
            if reply is None:
                raise QuotaExhausted("retries exhausted (treating as quota)")
            calls += 1
            pos = P.parse_letter(reply, lang)
            now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            if pos is None:
                with open(unparsed_csv, "a", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    if f.tell() == 0:
                        w.writerow(["id", "lang", "order", "reply", "run_date"])
                    w.writerow([it["id"], lang, order, reply, now])
            buf.append(dict(
                id=it["id"], source_file=it["source_file"], line_index=it["line_index"], lang=lang,
                model=model, order=order, p_A="", p_B="", p_C="", raw_output=reply,
                pred_presented=("" if pos is None else P.LETTERS[lang][pos]),
                pred_original=("" if pos is None else P.presented_to_original(pos, order)),
                gold=it["label"], run_date=now, source="gemini"))
            if len(buf) >= checkpoint:
                flush()
                print(f"{calls} calls this session, {len(done) + calls} total saved")
    except QuotaExhausted as e:
        print("Stopping cleanly, quota used:", e)
    finally:
        flush()
    print(f"session done: {calls} calls")
    return out_csv
