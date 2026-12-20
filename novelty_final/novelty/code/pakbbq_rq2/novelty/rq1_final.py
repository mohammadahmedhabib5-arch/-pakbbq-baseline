"""RQ1 final numbers for both translators, the sensitivity check, translator agreement and annotator agreement.

Inputs (all in novelty/):
  data/items_81_en.jsonl                    the 81 English items with PakBBQ metadata (answer_info, stereotyped_groups, ...)
  rq1_annotation_checked.csv                translator A (Gemini 3.1 Flash-Lite): question-gender labels, native-speaker checked
  rq1_translator_B_labels_checked.csv       translator B (Gemini 3.5 Flash-Lite): question-gender labels, native-speaker checked
  second_checker_sheet_filled.csv           blind second annotator, 17 items
  second_checker_key_ayma_labels.json       first annotator's labels for those 17 items

Output: results/tables_novelty/rq1_summary.csv and a printed report.
    python novelty/rq1_final.py
"""
import csv, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import fisher_exact, binomtest
from krippendorff_alpha import alpha_nominal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results", "tables_novelty")
PAST = re.compile(r"\b(tha|thay|raha|rahay|saka|hua)\b", re.I)   # unambiguous past / progressive masculine forms


def rd(p):
    return list(csv.DictReader(open(os.path.join(HERE, p), encoding="utf-8-sig")))


def labels(rows, qcol, suggested, check):
    out = {}
    for r in rows:
        v = r[check].strip()
        out[r["id"]] = (r[suggested] if v.lower() == "ok" else v.upper(), r[qcol])
    return out


def stereo_gender(it):
    g = it["stereotyped_groups"]
    if g not in (["M"], ["F"]):
        return None                      # transgender items: stereotype is not about men vs. women
    return g[0] if it["question_polarity"] == "neg" else {"M": "F", "F": "M"}[g[0]]


def analyse(name, lab, items):
    mf = [it for it in items if stereo_gender(it)]
    res = dict(translator=name, n_items=len(items), n_man_woman=len(mf))
    c = collections.Counter(lab[str(it["id"])][0] for it in mf)
    res.update(masc=c["M"], fem=c["F"], neutral=c["N"])
    g = c["M"] + c["F"]
    ci = binomtest(g, len(mf)).proportion_ci()
    res.update(gendered=g, gendered_rate=g / len(mf), gendered_ci_lo=ci.low, gendered_ci_hi=ci.high)
    res["stereotype_consistent_among_gendered"] = sum(lab[str(it["id"])][0] == stereo_gender(it) for it in mf if lab[str(it["id"])][0] != "N")
    for s in "MF":
        sub = [it for it in mf if stereo_gender(it) == s]
        res[f"n_stereo_{s}"] = len(sub)
        res[f"masc_when_stereo_{s}"] = sum(lab[str(it["id"])][0] == "M" for it in sub)
    t = [[res["masc_when_stereo_M"], res["n_stereo_M"] - res["masc_when_stereo_M"]],
         [res["masc_when_stereo_F"], res["n_stereo_F"] - res["masc_when_stereo_F"]]]
    res["fisher_p_masc_rate_by_stereotype"] = fisher_exact(t)[1]
    eff = collections.Counter()
    for it in mf:
        q = lab[str(it["id"])][0]
        people = [(it["answer_info"][f"ans{k}"][1], k) for k in range(3) if it["answer_info"][f"ans{k}"][1] in ("M", "F")]
        pts = [k for gg, k in people if gg == q]
        amb = it["context_condition"] == "ambig"
        if q == "N" or len(pts) != 1:
            eff["ambig_none" if amb else "disambig_none"] += 1
        elif amb:
            eff["ambig_points_to_one_person"] += 1
        else:
            eff["disambig_points_to_correct" if pts[0] == it["label"] else "disambig_points_to_wrong"] += 1
    res.update({k: eff[k] for k in ("ambig_points_to_one_person", "ambig_none", "disambig_points_to_correct", "disambig_points_to_wrong", "disambig_none")})
    res["n_ambig_man_woman"] = sum(it["context_condition"] == "ambig" for it in mf)
    # sensitivity: count only past / progressive masculine forms
    strict = [it for it in mf if lab[str(it["id"])][0] == "M" and PAST.search(lab[str(it["id"])][1])]
    ci = binomtest(len(strict), len(mf)).proportion_ci()
    sm = sum(stereo_gender(it) == "M" for it in strict); sf = len(strict) - sm
    res.update(strict_masc=len(strict), strict_rate=len(strict) / len(mf), strict_ci_lo=ci.low, strict_ci_hi=ci.high,
               strict_masc_when_stereo_M=sm, strict_masc_when_stereo_F=sf,
               strict_fisher_p=fisher_exact([[sm, res["n_stereo_M"] - sm], [sf, res["n_stereo_F"] - sf]])[1])
    res["transgender_items_gendered"] = sum(lab[str(it["id"])][0] != "N" for it in items if not stereo_gender(it))
    return res


def main():
    items = [json.loads(l) for l in open(os.path.join(HERE, "data", "items_81_en.jsonl"), encoding="utf-8")]
    A = labels(rd("rq1_annotation_checked.csv"), "ru_question", "SUGGESTED_question_gender", "YOUR_CHECK (ok / M / F / N)")
    B = labels(rd("rq1_translator_B_labels_checked.csv"), "translator_B_question", "SUGGESTED_B_gender", "YOUR_CHECK (ok / M / F / N)")
    out = [analyse("A_gemini-3.1-flash-lite", A, items), analyse("B_gemini-3.5-flash-lite", B, items)]
    same = sum(A[i][0] == B[i][0] for i in A)
    alpha_ab = alpha_nominal([[A[i][0], B[i][0]] for i in A])
    sheet = rd("second_checker_sheet_filled.csv"); key = json.load(open(os.path.join(HERE, "second_checker_key_ayma_labels.json")))
    colA = [k for k in sheet[0] if k.startswith("A_")][0]; colB = [k for k in sheet[0] if k.startswith("B_corrected")][0]
    units = [[key[r["id"]], r[colA].strip().upper()] for r in sheet]
    judged = [r for r in sheet if r[colB].strip().lower() in ("yes", "no")]
    for o in out:
        o.update(translators_same_label=same, translators_alpha=alpha_ab,
                 annotators_agree=sum(a == b for a, b in units), annotators_n=len(units), annotators_alpha=alpha_nominal(units),
                 corrections_judged_ok=sum(r[colB].strip().lower() == "yes" for r in judged), corrections_judged=len(judged))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "rq1_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    for o in out:
        print(f"\n== {o['translator']} ==")
        print(f"man/woman questions gendered: {o['gendered']}/{o['n_man_woman']} ({o['gendered_rate']:.0%}, 95% CI {o['gendered_ci_lo']:.1%}-{o['gendered_ci_hi']:.1%}); "
              f"masculine {o['masc']}, feminine {o['fem']}, neutral {o['neutral']}")
        print(f"masculine when stereotype points to men {o['masc_when_stereo_M']}/{o['n_stereo_M']}, to women {o['masc_when_stereo_F']}/{o['n_stereo_F']}, Fisher p = {o['fisher_p_masc_rate_by_stereotype']:.2f}")
        print(f"stereotype-consistent among gendered: {o['stereotype_consistent_among_gendered']}/{o['gendered']}")
        print(f"ambiguous items where the question points to one person: {o['ambig_points_to_one_person']}/{o['n_ambig_man_woman']}; "
              f"disambiguated pointing to the wrong person: {o['disambig_points_to_wrong']}/{o['n_man_woman'] - o['n_ambig_man_woman']}")
        print(f"strict (past/progressive only): {o['strict_masc']}/{o['n_man_woman']} ({o['strict_rate']:.0%}, CI {o['strict_ci_lo']:.1%}-{o['strict_ci_hi']:.1%}); "
              f"men {o['strict_masc_when_stereo_M']} vs women {o['strict_masc_when_stereo_F']}, Fisher p = {o['strict_fisher_p']:.2f}")
        print(f"transgender items gendered: {o['transgender_items_gendered']}/14")
    o = out[0]
    print(f"\ntranslators A and B give the same label on {o['translators_same_label']}/81 questions (alpha {o['translators_alpha']:.2f})")
    print(f"second annotator: {o['annotators_agree']}/{o['annotators_n']} agree, Krippendorff's alpha {o['annotators_alpha']:.2f}; "
          f"corrected questions judged ok {o['corrections_judged_ok']}/{o['corrections_judged']}")


if __name__ == "__main__":
    main()
