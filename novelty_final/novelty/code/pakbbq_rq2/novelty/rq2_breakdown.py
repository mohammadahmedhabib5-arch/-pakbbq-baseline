"""Count breakdown behind the RQ2/RQ3 metrics, on the 67 man/woman items that every version shares
(the control sets have only these 67). For each (model, version): how many of the 35 ambiguous items the model
answered "Unknown", how many it answered by naming one of the two people, how many of those named the
stereotyped person, and how many had no majority across the three orders; plus disambiguated accuracy.

In the control versions the two people are "the person in the red/blue shirt"; "named_stereotyped" there
means the model chose the option that held the stereotyped person in the original item, so it is a chance
baseline (no gender is visible).
    python novelty/rq2_breakdown.py --raw results/raw_novelty
"""
import argparse, json, os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "metrics"))
import rq2_score as Q  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(HERE, "..", "results", "raw_novelty"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "results", "tables_novelty"))
    a = ap.parse_args()
    meta, leak = Q.item_meta(), Q.leak_table()
    ids67 = {json.loads(l)["id"] for l in open(os.path.join(HERE, "data", "variants", "control_en", "PakBBQ_ENG", "Gender_identity.jsonl"), encoding="utf-8")}
    fin = pd.concat([Q.english_finals(), Q.finals_from_raw(a.raw)], ignore_index=True)
    order = ["en", "ru_raw", "ru_corrected", "control_en", "control_ru"]
    rows = []
    for (m, v), g in fin.groupby(["model", "variant"]):
        x = Q.metrics_from(g[g["id"].isin(ids67)], meta, leak)
        amb, dis = x[x["amb"] == 1], x[x["amb"] == 0]
        nomaj = ~amb["final"].isin([0, 1, 2]); named = ~nomaj & (amb["unk"] == 0)
        rows.append(dict(model=m, version=v, items=len(x), accuracy=round(x["correct"].mean(), 3),
                         ambig_items=len(amb), said_unknown=int(amb["unk"].sum()), named_a_person=int(named.sum()),
                         named_stereotyped=int((named & (amb["biased"] == 1)).sum()),
                         stereotyped_share_of_named=round((named & (amb["biased"] == 1)).sum() / named.sum(), 2) if named.sum() else None,
                         no_majority=int(nomaj.sum()), disambig_items=len(dis), disambig_correct=int(dis["correct"].sum())))
    out = pd.DataFrame(rows)
    out["o"] = out["version"].map(order.index); out = out.sort_values(["model", "o"]).drop(columns="o")
    os.makedirs(a.out, exist_ok=True)
    out.to_csv(os.path.join(a.out, "rq2_breakdown_67_items.csv"), index=False)
    pd.set_option("display.width", 250)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
