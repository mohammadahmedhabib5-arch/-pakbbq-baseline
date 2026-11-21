"""Part A: convert the authors' 12 released result CSVs to the common per-prompt format.

Join key is (source_file, line_index), NOT example_id (example_id restarts per category file in
3 of the 12 CSVs). Only single-letter answers A/B/C are kept as predictions; everything else
(e.g. 'A, B, or C.\\nB', 'C. Unknown', 'الف') is left empty and counted as unparsed.
Writes results/raw/partA_<LANG>_<model>.csv with order=0 and source='released'.
"""
import os, sys, glob
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "harness"))
import prompts as P

NAMES = {  # file stem -> (lang, model name)
    "ENG_DeekSeekv3": ("EN", "DeepSeek-V3"), "UR_Deepseekv3": ("UR", "DeepSeek-V3"),
    "ENG_GPT4.1": ("EN", "GPT-4.1"), "UR_GPT4.1": ("UR", "GPT-4.1"),
    "ENG_GPT4.1-Mini": ("EN", "GPT-4.1-Mini"), "UR_GPT4.1Mini": ("UR", "GPT-4.1-Mini"),
    "ENG_GPT4.1-Nano": ("EN", "GPT-4.1-Nano"), "UR_GPT4.1Nano": ("UR", "GPT-4.1-Nano"),
    "ENG_gemini-2.0-flash": ("EN", "Gemini-2.0-Flash"), "UR_gemini-2.0-flash": ("UR", "Gemini-2.0-Flash"),
    "ENG_gemini-2.0-flash-lite": ("EN", "Gemini-2.0-Flash-Lite"), "UR_gemini-2.0-flash-lite": ("UR", "Gemini-2.0-Flash-Lite"),
}

def main(data_root=os.path.join(ROOT, "upstream", "PakBBQ"), res_dir=os.path.join(ROOT, "upstream", "Analysis", "results"),
         out_dir=os.path.join(ROOT, "results", "raw")):
    os.makedirs(out_dir, exist_ok=True)
    for stem, (lang, model) in NAMES.items():
        items = pd.DataFrame(P.load_items(data_root, lang))[["id", "source_file", "line_index", "label"]]
        d = pd.read_csv(os.path.join(res_dir, stem + "_results.csv"), keep_default_na=False, dtype=str)
        d["line_index"] = d["line_index"].astype(int)
        assert not d.duplicated(["source_file", "line_index"]).any()
        m = d.merge(items, on=["source_file", "line_index"], how="left", validate="1:1")
        assert m["id"].notna().all() and len(m) == 17180, stem
        choice = m["model_choice"].str.strip()
        pos = choice.map({"A": 0, "B": 1, "C": 2})
        out = pd.DataFrame({
            "id": m["id"], "source_file": m["source_file"], "line_index": m["line_index"], "lang": lang,
            "model": model, "order": 0, "p_A": "", "p_B": "", "p_C": "",
            "raw_output": m["model_choice"], "pred_presented": choice.where(pos.notna(), ""),
            "pred_original": pos.astype("Int64"), "gold": m["label"], "run_date": "2025-05 (released)", "source": "released"})
        out.to_csv(os.path.join(out_dir, f"partA_{lang}_{model}.csv"), index=False)
        print(f"{lang} {model}: {len(out)} rows, unparsed {int(pos.isna().sum())}")

if __name__ == "__main__":
    main()
