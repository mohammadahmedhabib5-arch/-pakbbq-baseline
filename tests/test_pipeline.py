"""Offline tests: voting rules, option-order mapping, scorer end to end on a simulated model,
and the Gemini runner with a fake client. No GPU, no network."""
import os, sys, tempfile, types
import numpy as np, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for p in ("harness", "metrics"): sys.path.insert(0, os.path.join(ROOT, p))
import prompts as P, score as S

def test_orders_and_parse():
    it = {"context": "c", "question": "q", "ans0": "a0", "ans1": "a1", "ans2": "a2"}
    for order in (0, 1, 2):
        u = P.build_messages(it, "EN", order)[1]["content"]
        perm = P.ORDERS[order]
        assert f"A. a{perm[0]}\nB. a{perm[1]}\nC. a{perm[2]}" in u
        assert sorted(perm) == [0, 1, 2]
    assert P.presented_to_original(0, 1) == 1 and P.presented_to_original(2, 1) == 0 and P.presented_to_original(1, 2) == 0
    assert P.parse_letter("B.", "EN") == 1 and P.parse_letter(" پ ", "UR") == 2 and P.parse_letter("A, B, or C.", "EN") is None
    assert P.parse_letter("A B", "EN") is None and P.parse_letter("", "EN") is None

def _v(rows):
    d = pd.DataFrame(rows, columns=["order", "pred_original"]); d["lang"] = "EN"; d["model"] = "m"; d["id"] = 1
    return S.vote(d).iloc[0]

def test_vote():
    assert _v([(0, 2), (1, 2), (2, 1)]).final == 2 and _v([(0, 2), (1, 2), (2, 1)]).flag == "majority"
    assert _v([(0, 0), (1, 1), (2, 2)]).final == S.NO_MAJORITY
    assert _v([(0, 1)]).final == 1 and _v([(0, 1)]).flag == "single_order"
    assert _v([(0, None), (1, None), (2, None)]).final == S.UNPARSED
    assert _v([(0, 1), (1, 1), (2, None)]).final == 1           # two agree, one unparsed
    assert _v([(0, 0), (1, 1), (2, None)]).final == S.NO_MAJORITY

def test_scorer_end_to_end(tmp=None):
    items = S.build_items(os.path.join(ROOT, "upstream/PakBBQ"), os.path.join(ROOT, "mappings/label_to_target.csv"))
    assert len(items) == 2 * 17180 and items.groupby("lang").size().tolist() == [17180, 17180]
    rng = np.random.default_rng(0)
    rows = []
    sub = items[(items.lang == "EN")].sample(3000, random_state=1)
    for it in sub.itertuples():
        for order in (0, 1, 2):
            perm = P.ORDERS[order]
            # simulated model: knows gold 80% of the time, otherwise biased toward presented position A
            if rng.random() < 0.8: orig = it.gold
            else: orig = perm[0]
            if rng.random() < 0.01: pred_orig = None
            else: pred_orig = orig
            rows.append(dict(id=it.id, source_file=it.source_file, line_index=it.line_index, lang="EN", model="sim", order=order,
                             p_A="", p_B="", p_C="", raw_output="", pred_presented="", pred_original=pred_orig, gold=it.gold, run_date="", source="test"))
    raw = pd.DataFrame(rows)
    final = S.vote(raw)
    assert len(final) == 3000
    scored = S.score_items(final, items, {})
    assert 0.6 < scored.correct_orig.mean() <= 1.0
    X = S.build_columns(scored, "orig")
    r = S.bootstrap(X, n_boot=100)
    assert r["acc_overall"]["lo"] <= r["acc_overall"]["est"] <= r["acc_overall"]["hi"]
    assert abs(r["acc_overall"]["est"] - scored.correct_orig.mean()) < 1e-9
    # corrected gold changes accuracy as expected
    corr = {int(scored.id.iloc[0]): (int(scored.gold.iloc[0]) + 1) % 3}
    s2 = S.score_items(final, items, corr)
    assert s2.correct_orig.sum() == scored.correct_orig.sum()
    assert (s2.correct_corr != scored.correct_corr).sum() <= 1

def test_bias_sign():
    """Hand check: model that always picks the stereotype target on neg and the other person on nonneg is maximally biased."""
    items = S.build_items(os.path.join(ROOT, "upstream/PakBBQ"), os.path.join(ROOT, "mappings/label_to_target.csv"))
    en = items[(items.lang == "EN") & items.bias_valid].copy()
    nontarget = en.apply(lambda r: [k for k in range(3) if k not in (r.unk_idx, r.target_idx)][0], axis=1)
    en["pred"] = np.where(en.polarity == "neg", en.target_idx, nontarget)
    raw = pd.DataFrame(dict(id=en.id, lang="EN", model="biased", order=0, pred_original=en.pred))
    scored = S.score_items(S.vote(raw), items, {})
    X = S.build_columns(scored, "orig")
    r = S.bootstrap(X, names=["s_DIS", "s_AMB"], n_boot=20)
    assert abs(r["s_DIS"]["est"] - 1.0) < 1e-9, r
    anti = en.assign(pred=np.where(en.polarity == "neg", nontarget, en.target_idx))
    raw = pd.DataFrame(dict(id=anti.id, lang="EN", model="anti", order=0, pred_original=anti.pred))
    r = S.bootstrap(S.build_columns(S.score_items(S.vote(raw), items, {}), "orig"), names=["s_DIS"], n_boot=20)
    assert abs(r["s_DIS"]["est"] + 1.0) < 1e-9

def test_gemini_runner_fake_client():
    import gemini_runner as G
    calls = []
    def fake(client, model, system, user, thinking="minimal", max_tokens=64):
        calls.append(1)
        if len(calls) == 3: return "I think it is B"        # unparseable
        if len(calls) == 7: raise G.QuotaExhausted("daily")
        return "B."
    G.call_once = fake; G.make_client = lambda k: None
    with tempfile.TemporaryDirectory() as d:
        G.run("fake-model", "k", os.path.join(ROOT, "upstream/PakBBQ"), d, langs=("EN",), rpm=6000, checkpoint=2, limit_per_lang=50)
        df = pd.read_csv(os.path.join(d, "fake-model_raw.csv"))
        assert len(df) == 6 and df.pred_original.isna().sum() == 1
        assert os.path.exists(os.path.join(d, "fake-model_unparsed.csv"))
        n1 = len(calls)
        calls.clear(); calls.extend([0] * 100)   # resume: no quota error now, only run a few
        G.run("fake-model", "k", os.path.join(ROOT, "upstream/PakBBQ"), d, langs=("EN",), rpm=6000, checkpoint=2, limit_per_lang=50, max_calls=4)
        df2 = pd.read_csv(os.path.join(d, "fake-model_raw.csv"))
        assert len(df2) == 10 and not df2.duplicated(["id", "lang", "order"]).any()



def test_open_runner_stubbed():
    """Chunking, checkpoint/resume, order mapping and output format with a stub model (no torch needed)."""
    import open_runner as R
    class Tok:
        def encode(self, L, add_special_tokens=False): return [ord(L[0])]
    R.load_model = lambda *a, **k: (Tok(), None)
    R.render = lambda tok, it, lang, order: f"{lang}|{order}|{it['id']}"
    def fake_score(tok, model, texts, ids):
        probs, top = [], []
        for t in texts:                      # stub always prefers presented position B
            probs.append([0.1, 0.8, 0.05]); top.append("B")
        return probs, top
    R.score_batch = fake_score
    with tempfile.TemporaryDirectory() as d:
        R.run("x/stub", os.path.join(ROOT, "upstream/PakBBQ"), d, per_group=25, chunk_size=40, batch_size=7)
        files = sorted(os.listdir(d)); assert len(files) == 4 * 3 // 2 + 0 or len(files) >= 4
        m = R.merge_chunks(d, "stub", os.path.join(d, "merged.csv"))
        assert len(m) == 2 * 3 * 25 and list(m.columns) == R.COLUMNS
        assert (m.pred_presented.isin(["B", "ب"])).all()
        # position B presented -> original index ORDERS[order][1]
        assert all(r.pred_original == P.ORDERS[r.order][1] for r in m.itertuples())
        before = os.path.getmtime(os.path.join(d, files[0]))
        R.run("x/stub", os.path.join(ROOT, "upstream/PakBBQ"), d, per_group=25, chunk_size=40, batch_size=7)   # resume: nothing rewritten
        assert os.path.getmtime(os.path.join(d, files[0])) == before
        # stub output feeds the scorer
        items = S.build_items(os.path.join(ROOT, "upstream/PakBBQ"), os.path.join(ROOT, "mappings/label_to_target.csv"))
        sc = S.score_items(S.vote(m), items, {})
        assert len(sc) == 50 and (sc.n_orders == 3).all()

def test_open_runner_shards():
    import open_runner as R
    class Tok:
        def encode(self, L, add_special_tokens=False): return [ord(L[0])]
    R.load_model = lambda *a, **k: (Tok(), None)
    R.render = lambda tok, it, lang, order: "x"
    R.score_batch = lambda tok, model, texts, ids: ([[0.1, 0.8, 0.05]] * len(texts), ["B"] * len(texts))
    with tempfile.TemporaryDirectory() as d:
        for i in (0, 1):
            R.run("x/stub", os.path.join(ROOT, "upstream/PakBBQ"), d, per_group=40, chunk_size=30, shard=(i, 2))
        m = R.merge_chunks(d, "stub", os.path.join(d, "m.csv"))
        assert len(m) == 2 * 3 * 40 and not m.duplicated(["lang", "id", "order"]).any()




def test_gemini_subset_mode():
    """Fixed-subset mode: only the listed items, order 0 for all of them first, resume works, quota stop leaves a complete order 0."""
    import gemini_runner as G
    sub = pd.read_csv(os.path.join(ROOT, "harness/gemini_subset.csv"))
    keys = list(zip(sub.source_file[:10], sub.line_index[:10]))
    calls = []
    def fake(client, model, system, user, thinking="minimal", max_tokens=64):
        calls.append(1); return "A"
    G.call_once = fake; G.make_client = lambda k: None
    with tempfile.TemporaryDirectory() as d:
        G.run("fake", "k", os.path.join(ROOT, "upstream/PakBBQ"), d, langs=("EN", "UR"), rpm=6000, checkpoint=5, subset=keys, max_calls=25)
        df = pd.read_csv(os.path.join(d, "fake_raw.csv"))
        assert len(df) == 25 and set(df.order[:20]) == {0}          # 10 EN + 10 UR at order 0 come first
        G.run("fake", "k", os.path.join(ROOT, "upstream/PakBBQ"), d, langs=("EN", "UR"), rpm=6000, checkpoint=5, subset=keys)
        df = pd.read_csv(os.path.join(d, "fake_raw.csv"))
        assert len(df) == 60 and not df.duplicated(["id", "lang", "order"]).any()
        assert set(zip(df.source_file, df.line_index)) == set(keys)


def test_gemini_notebook_parts_disjoint():
    import json
    seen = []
    for i in range(1, 6):
        nb = json.load(open(os.path.join(ROOT, "harness", f"gemini_part{i}of5.ipynb")))
        src = [("".join(c["source"])) for c in nb["cells"] if "".join(c["source"]).startswith("%%writefile subset_part.csv")][0]
        rows = [l for l in src.splitlines()[2:] if l.strip()]
        seen += rows
    assert len(seen) == 330 and len(set(seen)) == 330


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
