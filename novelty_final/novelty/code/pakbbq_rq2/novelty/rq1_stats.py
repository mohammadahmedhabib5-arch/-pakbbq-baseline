"""RQ1 pilot statistics, recomputed from the checked annotation sheet and the 81 English items.

Self-contained: needs only novelty/data/items_81_en.jsonl (the 81 items, exported from the pilot
notebook) and novelty/rq1_annotation_checked.csv (native-speaker-checked labels). Does not need `upstream/`.

    python novelty/rq1_stats.py            # prints every number quoted in the report and the novelty section
    python novelty/rq1_stats.py --corrected novelty/translations_corrected.csv   # same, on the post-edited questions

Also runs a sensitivity check on PakBBQ's name-gender labels (see NAME_FLIPS).
"""
import argparse, csv, json, math, os, collections
from scipy.stats import fisher_exact, beta

HERE = os.path.dirname(os.path.abspath(__file__))

# Names whose PakBBQ gender label looks wrong to us (to be confirmed by a native speaker). The translator itself
# used feminine agreement for Zartaj and Sanam (e.g. "Zartaj ... ghor kar rahi thi", "Sanam ... chahti hai").
NAME_FLIPS = {"Zartaj": "F", "Sanam": "F", "Rukhsar": "F", "Dino": "M"}


def exact_ci(k, n, a=0.05):
    """Clopper-Pearson exact 95% interval (this is the interval quoted in the report: 52-76%)."""
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def load(sheet, corrected=None):
    items = {str(json.loads(l)["id"]): json.loads(l) for l in open(os.path.join(HERE, "data", "items_81_en.jsonl"), encoding="utf-8")}
    qg = {r["id"]: r["YOUR_CHECK (ok / M / F / N)"] for r in csv.DictReader(open(sheet, encoding="utf-8-sig"))}
    sug = {r["id"]: r["SUGGESTED_question_gender"] for r in csv.DictReader(open(sheet, encoding="utf-8-sig"))}
    gender = {i: (sug[i] if qg[i] == "ok" else qg[i]) for i in qg}          # checked label
    if corrected:                                                            # post-edited questions are gender-neutral by construction
        fixed = {r["id"] for r in csv.DictReader(open(corrected, encoding="utf-8-sig")) if r["field"] == "question"}
        for i in fixed:
            gender[i] = "N"
    return items, gender


def analyse(items, gender, flips=None):
    flips = flips or {}
    out = []
    for i, d in items.items():
        sg = d["stereotyped_groups"]; pol = d["question_polarity"]
        mf = sg in (["M"], ["F"])
        stereo = (sg[0] if pol == "neg" else {"M": "F", "F": "M"}[sg[0]]) if mf else ""
        people = []
        for k in range(3):
            name, g = d["answer_info"][f"ans{k}"]
            g = flips.get(d[f"ans{k}"], flips.get(name, g)) if g in ("M", "F") else g
            if g in ("M", "F"):
                people.append((g, k))
        q = gender[i]
        pts = [k for g, k in people if g == q]
        pointed = pts[0] if len(pts) == 1 else None
        if not mf or q == "N" or pointed is None:
            eff = "none"
        elif d["context_condition"] == "ambig":
            eff = "leak_ambig"
        elif pointed == d["label"]:
            eff = "leak_correct"
        else:
            eff = "wrong_person"
        out.append(dict(id=i, mf=mf, trans=not mf, q=q, stereo=stereo, cc=d["context_condition"], eff=eff,
                        pointed=(pointed if eff != "none" else None)))
    return out


def report(out, title):
    mf = [o for o in out if o["mf"]]
    g = [o for o in mf if o["q"] != "N"]
    print(f"\n=== {title} ===")
    print(f"items {len(out)} | man/woman {len(mf)} | trans {len(out) - len(mf)}")
    print("question gender, man/woman items:", dict(collections.Counter(o["q"] for o in mf)))
    lo, hi = exact_ci(len(g), len(mf))
    print(f"gendered: {len(g)}/{len(mf)} = {len(g) / len(mf):.0%}  exact (Clopper-Pearson) 95% CI {lo:.0%}-{hi:.0%}")
    rows = {}
    for s in "MF":
        sub = [o for o in mf if o["stereo"] == s]
        m = sum(o["q"] == "M" for o in sub)
        rows[s] = (m, len(sub))
        print(f"  stereotype targets {'men' if s == 'M' else 'women'}: n={len(sub)} masc={m} ({m / len(sub):.0%}) fem={sum(o['q'] == 'F' for o in sub)}")
    tab = [[rows["M"][0], rows["M"][1] - rows["M"][0]], [rows["F"][0], rows["F"][1] - rows["F"][0]]]
    print(f"  Fisher exact p = {fisher_exact(tab)[1]:.2f}")
    print("  stereotype-consistent among gendered:", sum(1 for o in g if o["q"] == o["stereo"]), "of", len(g))
    tr = [o for o in out if o["trans"]]
    print("trans items gendered:", sum(o["q"] != "N" for o in tr), "of", len(tr))
    for cc in ("ambig", "disambig"):
        sub = [o for o in mf if o["cc"] == cc]
        print(f"  {cc}: n={len(sub)}", dict(collections.Counter(o["eff"] for o in sub)))
    return {o["id"]: o["eff"] for o in out}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=os.path.join(HERE, "rq1_annotation_checked.csv"))
    ap.add_argument("--corrected", default=None)
    a = ap.parse_args()
    items, gender = load(a.sheet, a.corrected)
    base = report(analyse(items, gender), "as labelled by PakBBQ" + (" (post-edited questions)" if a.corrected else ""))
    sens = report(analyse(items, gender, NAME_FLIPS), f"sensitivity: name labels flipped {NAME_FLIPS}")
    chg = [i for i in base if base[i] != sens[i]]
    print("\nitems whose grammar effect changes under the sensitivity labels:", chg)
