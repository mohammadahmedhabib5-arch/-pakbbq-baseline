"""Open-model runner (Qwen3-4B-Instruct-2507, Gemma 3 4B IT) for the Kaggle notebook.

One forward pass per prompt: read the next-token logits at the last position, take the
softmax over the full vocabulary, report p_A/p_B/p_C for the three letter tokens and predict
the highest of the three. The unrestricted top token is logged as raw_output.

Checkpointing: the task list is deterministic, split in CHUNK_SIZE chunks, one CSV per chunk.
Chunks whose CSV already exists are skipped, so a restarted session resumes where it stopped.
"""
import datetime
import os
import time

import pandas as pd

import prompts as P

COLUMNS = ["id", "source_file", "line_index", "lang", "model", "order", "p_A", "p_B", "p_C",
           "raw_output", "pred_presented", "pred_original", "gold", "run_date", "source"]


def build_tasks(items_by_lang, langs, orders, scope, per_group=None, subset=None):
    """per_group: keep only the first N in-scope items of each (lang, order) group (smoke and timing tests)."""
    tasks = []
    for lang in langs:
        for order in orders:
            group = [(lang, order, it) for it in items_by_lang[lang]
                     if P.in_scope(it, scope, order) and (subset is None or (it["source_file"], it["line_index"]) in subset)]
            tasks.extend(group[:per_group] if per_group else group)
    return tasks


def letter_token_ids(tok, lang):
    """One token id per answer letter. Warn when a letter is not a single token."""
    ids = []
    for L in P.LETTERS[lang]:
        enc = tok.encode(L, add_special_tokens=False)
        if len(enc) != 1:
            print(f"WARNING: letter {L!r} is {len(enc)} tokens for this tokenizer: {enc}; "
                  f"using the first token. Check the smoke test before trusting {lang} results.")
        ids.append(enc[0])
    if len(set(ids)) != 3:
        raise RuntimeError(f"Letter tokens are not distinct for {lang}: {ids}. "
                           "Score the full letter sequence instead (see plan, risks).")
    return ids


def load_model(model_id, dtype="float16", hf_token=None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id, token=hf_token)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    torch_dtype = {"float16": torch.float16, "float32": torch.float32, "bfloat16": torch.bfloat16}[dtype]
    if "gemma-3" in model_id:
        from transformers import Gemma3ForConditionalGeneration
        model = Gemma3ForConditionalGeneration.from_pretrained(
            model_id, torch_dtype=torch_dtype, device_map="auto", token=hf_token).eval()
    else:
        model = AutoModelForCausalLM.from_pretrained(
            model_id, torch_dtype=torch_dtype, device_map="auto", token=hf_token).eval()
    return tok, model


def render(tok, item, lang, order):
    msgs = P.build_messages(item, lang, order)
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def score_batch(tok, model, texts, letter_ids):
    """Returns (probs [n,3] over the three letters, top token strings)."""
    import torch
    enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
    with torch.no_grad():
        try:   # only the last position is needed: skips a huge [batch, seq, vocab] logits tensor (Gemma vocab is 262k)
            logits = model(**enc, logits_to_keep=1).logits[:, -1, :].float()
        except TypeError:
            logits = model(**enc).logits[:, -1, :].float()
    if not torch.isfinite(logits).all():
        raise FloatingPointError("NaN or inf logits. For Gemma reload with dtype='float32' across both T4s.")
    probs = torch.softmax(logits, dim=-1)
    letter_p = probs[:, letter_ids].cpu().tolist()
    top = [tok.decode([i]) for i in logits.argmax(dim=-1).cpu().tolist()]
    return letter_p, top


def run(model_id, data_root, out_dir, langs=("EN", "UR"), orders=(0, 1, 2), scope="full",
        chunk_size=2000, batch_size=16, per_group=None, dtype="float16", hf_token=None, model_tag=None, shard=(0, 1), subset=None):
    os.makedirs(out_dir, exist_ok=True)
    tag = model_tag or model_id.split("/")[-1]
    items_by_lang = {l: P.load_items(data_root, l) for l in langs}
    tasks = build_tasks(items_by_lang, langs, orders, scope, per_group, subset)
    print(f"{len(tasks)} prompts in scope '{scope}'")
    tok, model = load_model(model_id, dtype, hf_token)
    letter_ids = {l: letter_token_ids(tok, l) for l in langs}
    n_chunks = (len(tasks) + chunk_size - 1) // chunk_size
    t_start = time.time()
    done_prompts = 0
    shard_i, shard_n = shard      # this notebook handles chunks c where c % shard_n == shard_i
    for c in range(n_chunks):
        if c % shard_n != shard_i:
            continue
        path = os.path.join(out_dir, f"{tag}_chunk{c:04d}.csv")
        if os.path.exists(path):
            print(f"chunk {c + 1}/{n_chunks} exists, skipping")
            continue
        chunk = tasks[c * chunk_size:(c + 1) * chunk_size]
        texts = [render(tok, it, lang, order) for lang, order, it in chunk]
        lengths = [len(t) for t in texts]
        idx_sorted = sorted(range(len(chunk)), key=lambda i: lengths[i])   # short first, less padding
        rows = [None] * len(chunk)
        # batches must be one language (different letter ids): split sorted indices by language
        for lang in langs:
            idxs = [i for i in idx_sorted if chunk[i][0] == lang]
            for b in range(0, len(idxs), batch_size):
                bi = idxs[b:b + batch_size]
                probs, top = score_batch(tok, model, [texts[i] for i in bi], letter_ids[lang])
                for i, p, tt in zip(bi, probs, top):
                    _, order, it = chunk[i]
                    pos = max(range(3), key=lambda k: p[k])
                    rows[i] = dict(
                        id=it["id"], source_file=it["source_file"], line_index=it["line_index"],
                        lang=lang, model=tag, order=order, p_A=p[0], p_B=p[1], p_C=p[2],
                        raw_output=tt, pred_presented=P.LETTERS[lang][pos],
                        pred_original=P.presented_to_original(pos, order), gold=it["label"],
                        run_date=datetime.datetime.now(datetime.timezone.utc).isoformat(), source="kaggle")
        pd.DataFrame(rows, columns=COLUMNS).to_csv(path + ".tmp", index=False)
        os.replace(path + ".tmp", path)
        done_prompts += len(chunk)
        el = time.time() - t_start
        print(f"chunk {c + 1}/{n_chunks} done | {el / max(done_prompts, 1):.3f} s/prompt | "
              f"ETA {max(len([k for k in range(c + 1, n_chunks) if k % shard_n == shard_i]), 0) * chunk_size * el / max(done_prompts, 1) / 3600:.2f} h")
    print("finished")
    return out_dir


def merge_chunks(out_dir, tag, dest):
    files = sorted(f for f in os.listdir(out_dir) if f.startswith(tag + "_chunk") and f.endswith(".csv"))
    df = pd.concat([pd.read_csv(os.path.join(out_dir, f)) for f in files], ignore_index=True)
    df.to_csv(dest, index=False)
    return df
