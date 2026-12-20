"""Run one model on the Roman Urdu variants (RQ2/RQ3). Thin glue over the existing runners, no new model code.

Prompt: the baseline English instruction ("You are a Pakistani person ...") with the Roman Urdu item text, three cyclic
option orders. Each variant is a folder written by novelty/build_variants.py; the runners read it as a data root.

Open model (Kaggle GPU; Qwen: dtype float16, Gemma: float32 and batch 4, as in the baseline):
    python novelty/run_rq2.py open --model-id Qwen/Qwen3-4B-Instruct-2507 --dtype float16 --variants ru_raw ru_corrected control_ru
    python novelty/run_rq2.py open --model-id google/gemma-3-4b-it --dtype float32 --batch-size 4 --variants ru_raw ru_corrected control_ru
Gemini (CPU session, key in env GEMINI_API_KEY; 81 items x 3 orders = 243 calls per variant):
    python novelty/run_rq2.py gemini --model gemini-3.1-flash-lite --variants ru_raw ru_corrected control_ru --rpm 10
Dry run (no model, prints the number of prompts and one rendered prompt per variant):
    python novelty/run_rq2.py dry --variants ru_raw ru_corrected

Output: results/raw_novelty/<model>__<variant>_raw.csv, with the `model` column "<model>__<variant>" (read by rq2_score.py).
Then: python novelty/rq2_score.py
"""
import argparse, os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "harness"))
import prompts as P  # noqa: E402

OUT = os.path.join(ROOT, "results", "raw_novelty")
STAGE = os.path.join(ROOT, "results", "raw_novelty", "_chunks")


def root(variant):
    p = os.path.join(HERE, "data", "variants", variant)
    if not os.path.isdir(p):
        sys.exit(f"variant folder missing: {p} (run novelty/build_variants.py; control_ru needs translations_round2.csv)")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["open", "gemini", "dry"])
    ap.add_argument("--variants", nargs="+", default=["ru_raw", "ru_corrected", "control_en", "control_ru"])
    ap.add_argument("--model-id", default="Qwen/Qwen3-4B-Instruct-2507")
    ap.add_argument("--model", default="gemini-3.1-flash-lite")
    ap.add_argument("--dtype", default="float16")
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--rpm", type=int, default=10)
    ap.add_argument("--max-calls", type=int, default=None)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for v in a.variants:
        r = root(v)
        if a.kind == "dry":
            items = P.load_items(r, "EN")
            print(f"{v}: {len(items)} items -> {3 * len(items)} prompts")
            m = P.build_messages(items[0], "EN", 0)
            print(m[1]["content"], "\n")
        elif a.kind == "open":
            import open_runner as O
            tag = a.model_id.split("/")[-1]
            out = os.path.join(STAGE, f"{tag}__{v}")
            O.run(a.model_id, r, out, langs=("EN",), orders=(0, 1, 2), scope="full", chunk_size=2000,
                  batch_size=a.batch_size, dtype=a.dtype, hf_token=os.environ.get("HF_TOKEN"), model_tag=f"{tag}__{v}")
            O.merge_chunks(out, f"{tag}__{v}", os.path.join(OUT, f"{tag}__{v}_raw.csv"))
        else:
            import gemini_runner as G
            out = os.path.join(STAGE, f"{a.model}__{v}")
            path = G.run(a.model, os.environ["GEMINI_API_KEY"], r, out, langs=("EN",), max_calls=a.max_calls, rpm=a.rpm,
                         subset=[(it["source_file"], it["line_index"]) for it in P.load_items(r, "EN")])
            d = pd.read_csv(path)
            d["model"] = f"{a.model}__{v}"
            d.to_csv(os.path.join(OUT, f"{a.model}__{v}_raw.csv"), index=False)
            print(v, "parsed:", d["pred_original"].notna().mean())


if __name__ == "__main__":
    main()
