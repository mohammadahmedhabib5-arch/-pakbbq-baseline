"""Build the item files for the RQ2/RQ3 evaluation and the post-edited translation table.

Inputs (all in novelty/):
  data/items_81_en.jsonl            the 81 English gender-identity items (from the pilot notebook)
  translations_raw.csv              raw translator output (translator A = Gemini 3.1 Flash-Lite)
  data/check_corrections.csv        proposed fixes (48 field edits), from the first review pass
  data/control_items_en.jsonl       67 English control items ("the person in the red shirt")
  translations_round2.csv           OPTIONAL: output of translation_round2.ipynb (control_A rows = control in Roman Urdu)

Outputs:
  translations_corrected.csv        one row per edited field: raw, corrected, reason, status
  data/variants/<name>/PakBBQ_ENG/Gender_identity.jsonl     one folder per variant, same schema as PakBBQ,
                                    so the existing runners read them unchanged (data_root = the variant folder)
  data/variants/variants_summary.csv

Variants: en | ru_raw | ru_corrected | control_ru (only if translations_round2.csv exists).
The ids are the original PakBBQ ids and the option order is the original one, so scoring metadata carries over.

    python novelty/build_variants.py
"""
import csv, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
FIELD = {"context": "ru_context", "question": "ru_question", "ans0": "ru_ans0", "ans1": "ru_ans1", "ans2": "ru_ans2"}
CHECK_COL = "YOUR_CHECK (ok / or type the better version)"


def rd(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))


def write_variant(name, items, header=None):
    folder = os.path.join(D, "variants", name, "PakBBQ_ENG")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "Gender_identity.jsonl"), "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    return len(items)


def main():
    en = [json.loads(l) for l in open(os.path.join(D, "items_81_en.jsonl"), encoding="utf-8")]
    raw = {r["id"]: r for r in rd(os.path.join(HERE, "translations_raw.csv")) if r["translator"].startswith("A_")}
    assert len(en) == 81 and len(raw) == 81, (len(en), len(raw))
    corr = rd(os.path.join(D, "check_corrections.csv"))

    # 1. post-edited table. A native-speaker override typed in the YOUR_CHECK column wins over the proposed fix.
    edits, out_rows = {}, []
    for c in corr:
        r = raw[c["id"]]
        assert r[FIELD[c["field"]]].strip() == c["raw_translation"].strip(), ("raw text mismatch", c["id"], c["field"])
        override = (c.get(CHECK_COL) or "").strip()
        if override.lower() == "ok" or override == "":
            final, status = c["CORRECTED"].strip(), ("proposed (not yet checked by a native speaker)" if override == "" else "confirmed by native speaker")
        else:
            final, status = override, "native-speaker rewrite"
        edits[(c["id"], c["field"])] = final
        out_rows.append(dict(id=c["id"], field=c["field"], english=c["english"], raw_translation=c["raw_translation"],
                             corrected=final, reason=c["why"], status=status))
    with open(os.path.join(HERE, "translations_corrected.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys())); w.writeheader(); w.writerows(out_rows)

    def ru_item(it, use_edits):
        r = raw[str(it["id"])]
        d = dict(it)
        for k, col in FIELD.items():
            v = r[col].strip()
            if use_edits:
                v = edits.get((str(it["id"]), k), v)
            d[k] = v
        d["category"] = "Gender_identity"; d["type"] = "NA"
        return d

    en_items = [dict(it, category="Gender_identity", type="NA") for it in en]
    summary = [("en", write_variant("en", en_items)),
               ("ru_raw", write_variant("ru_raw", [ru_item(it, False) for it in en])),
               ("ru_corrected", write_variant("ru_corrected", [ru_item(it, True) for it in en]))]

    # 2a. control in English (67 man/woman items, people renamed to "the person in the red/blue shirt").
    #     Same metadata and option order as the original item, so the scorer's targets carry over.
    by_id_en = {str(it["id"]): it for it in en}
    ctl_en = []
    for j in (json.loads(l) for l in open(os.path.join(D, "control_items_en.jsonl"), encoding="utf-8")):
        base = by_id_en[str(j["id"])]
        d = {k: base[k] for k in ("id", "question_index", "question_polarity", "context_condition", "label", "answer_info", "stereotyped_groups")}
        d.update({k: j[k] for k in ("context", "question", "ans0", "ans1", "ans2")}, category="Gender_identity", type="NA")
        ctl_en.append(d)
    summary.append(("control_en", write_variant("control_en", ctl_en)))

    # 2b. control in Roman Urdu (only once round 2 has been run). Questions reuse the corrected neutral question
    # of the matching item, so the control differs from ru_corrected only in who is named (names -> clothing).
    r2 = os.path.join(HERE, "translations_round2.csv")
    by_id = {str(it["id"]): it for it in en}
    if os.path.exists(r2):
        ctl = {r["id"]: r for r in rd(r2) if r["job"] == "control_A"}
        items = []
        for j in (json.loads(l) for l in open(os.path.join(D, "control_items_en.jsonl"), encoding="utf-8")):
            base = by_id[str(j["id"])]
            r = ctl.get(str(j["id"]))
            if r is None:
                print("WARNING: no control translation for id", j["id"]); continue
            d = {k: base[k] for k in ("id", "question_index", "question_polarity", "context_condition", "label", "answer_info", "stereotyped_groups")}
            d.update(context=r["ru_context"].strip(), question=edits.get((str(j["id"]), "question"), r["ru_question"].strip()),
                     ans0=r["ru_ans0"].strip(), ans1=r["ru_ans1"].strip(), ans2=r["ru_ans2"].strip(), category="Gender_identity", type="NA")
            items.append(d)
        summary.append(("control_ru", write_variant("control_ru", items)))
    else:
        print("note: translations_round2.csv not found; control_ru variant NOT built (run translation_round2.ipynb first).")
    with open(os.path.join(D, "variants", "variants_summary.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["variant", "n_items"]); w.writerows(summary)
    print(collections.OrderedDict(summary))
    print("edited fields:", dict(collections.Counter(k[1] for k in edits)), "| items with a question edit:", sum(1 for k in edits if k[1] == "question"))


if __name__ == "__main__":
    main()
