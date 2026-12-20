"""Krippendorff's alpha (nominal) between Ayma's question-gender labels and the second checker's blind labels,
plus raw agreement on whether the corrected questions are acceptable.
    python krippendorff_alpha.py <second_checker_sheet_filled.csv> <second_checker_key_ayma_labels.json>"""
import csv, json, sys, collections, itertools

def alpha_nominal(units):
    """units: list of label lists (one list per item, >=2 labels). Standard coincidence-matrix formula."""
    o = collections.Counter()
    for labs in units:
        m = len(labs)
        if m < 2: continue
        for a, b in itertools.permutations(range(m), 2):
            o[(labs[a], labs[b])] += 1 / (m - 1)
    n_c = collections.Counter()
    for (c, k), v in o.items(): n_c[c] += v
    n = sum(n_c.values())
    d_o = sum(v for (c, k), v in o.items() if c != k)
    d_e = sum(n_c[c] * n_c[k] for c in n_c for k in n_c if c != k) / (n - 1)
    return 1.0 if d_e == 0 else 1 - d_o / d_e

if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
    key = json.load(open(sys.argv[2]))
    A = [k for k in rows[0] if k.startswith("A_")][0]; B = [k for k in rows[0] if k.startswith("B_corrected")][0]
    units = [[key[r["id"]], r[A].strip().upper()] for r in rows]
    agree = sum(a == b for a, b in units)
    print(f"Question gender: {agree}/{len(units)} agree, Krippendorff's alpha (nominal) = {alpha_nominal(units):.3f}")
    for (a, b), r in zip(units, rows):
        if a != b: print("  disagreement:", r["id"], r["roman_urdu_question"], "| Ayma:", a, "| checker:", b)
    judged = [r for r in rows if r[B].strip().lower() in ("yes", "no")]
    print(f"Corrected questions judged acceptable: {sum(r[B].strip().lower() == 'yes' for r in judged)}/{len(judged)}")
    for r in judged:
        if r[B].strip().lower() == "no": print("  rejected:", r["id"], r["corrected_question"], "|", r["B_if_no_why"])
