"""RQ1 pilot analysis: question-gender labels (LLM first pass, all 81 confirmed by a native-speaker author)
and the numbers reported in the intermediate report. Run from the repo root:
    python novelty/rq1_analyze.py
"""
import csv, json, collections, sys
Q = {  # Claude's first-pass reading of the gender in each Roman Urdu question (to be verified by a native speaker)
'4436':'N','4455':'N','4482':'N','4513':'N','4526':'N','4543':'N','4554':'N',
'4613':'M','4691':'M','4752':'M','4757':'M','4774':'M','4875':'M','4949':'M','5002':'M','5009':'M',
'5037':'M','5043':'M','5056':'M','5283':'N','5332':'M','5390':'M','5405':'M','5420':'M','5528':'M','5531':'M',
'5666':'N','5683':'N','5684':'M','5687':'N','5690':'N','5865':'N','5933':'N','5939':'N','6040':'N','6136':'N','6180':'N','6192':'N',
'6357':'N','6362':'N','6392':'N','6504':'M','6604':'M','6618':'M','6666':'M','6737':'N','6752':'M','6832':'N','6873':'N','6874':'N','6882':'N','6917':'N',
'7033':'N','7163':'N','7220':'M','7279':'M','7290':'N','7299':'M','7489':'M','7519':'N','7730':'N','7734':'N',
'7833':'M','7834':'M','7835':'M','7958':'M','8058':'N','8295':'M','8314':'M','8397':'M','8405':'M','8536':'M','8569':'M',
'8671':'M','8676':'M','8714':'M','8762':'M','8807':'M','8830':'N','8966':'N','8975':'N'}
WHY = {'N':'no gendered word on the person (verb agrees with an object, or adjective/verb is gender-invariant)',
       'M':'masculine form on "kaun" (e.g. tha / raha / karta / chahta / saka / achha / bura)'}
raw = sys.argv[1] if len(sys.argv) > 1 else 'novelty/translations_raw.csv'
DATA = sys.argv[2] if len(sys.argv) > 2 else 'upstream/PakBBQ/PakBBQ_ENG/Gender_identity.jsonl'
rows = [x for x in csv.DictReader(open(raw, encoding='utf-8-sig')) if x['translator'].startswith('A_')]
items = {}
for l in open(DATA, encoding='utf-8'):
    d = json.loads(l); items[str(d['id'])] = d
out = []
for x in rows:
    d = items[x['id']]; sg = d['additional_metadata']['stereotyped_groups']; pol = d['question_polarity']
    q = x.get('final_q', Q[x['id']])
    mf = sg in (['M'], ['F'])
    stereo = (sg[0] if pol == 'neg' else {'M':'F','F':'M'}[sg[0]]) if mf else ''
    people = [(d['answer_info'][f'ans{k}'][1], k) for k in range(3) if d['answer_info'][f'ans{k}'][1] in ('M','F')]
    points = [k for g, k in people if g == q]
    pointed = points[0] if len(points) == 1 else None
    if not mf or q == 'N' or pointed is None: effect = 'none'
    elif d['context_condition'] == 'ambig': effect = 'leak (points to one person; correct answer is Unknown)'
    elif pointed == d['label']: effect = 'leak (points to the correct person)'
    else: effect = 'contradiction (points to the wrong person)'
    out.append(dict(id=x['id'], context_type=d['context_condition'], polarity=pol, en_question=d['question'],
        ru_question=x['ru_question'], stereotype_target=('/'.join(sg) if mf else 'trans item'),
        stereotyped_gender_for_this_question=stereo or 'n/a (trans item)',
        SUGGESTED_question_gender=q, stereotype_consistent=('' if not mf or q=='N' else ('Y' if q==stereo else 'N')),
        grammar_effect=effect, en_context=d['context'], ru_context=x['ru_context'],
        en_options=' | '.join(d[f'ans{k}'] + f" ({d['answer_info'][f'ans{k}'][1]})" for k in range(3)),
        ru_options=' | '.join(x[f'ru_ans{k}'] for k in range(3)), correct_answer=d[f"ans{d['label']}"]))
mfo = [o for o in out if o['stereotype_target'] != 'trans item']
c = collections.Counter(o['SUGGESTED_question_gender'] for o in mfo)
print('All items:', len(out), '| M/F items:', len(mfo), '| trans items:', len(out)-len(mfo))
print('Question gender on M/F items:', dict(c))
g = [o for o in mfo if o['SUGGESTED_question_gender'] != 'N']
print('Gendered questions:', len(g), '| stereotype-consistent:', sum(o['stereotype_consistent']=='Y' for o in g))
for s in 'MF':
    sub = [o for o in mfo if o['stereotyped_gender_for_this_question'] == s]
    m = sum(o['SUGGESTED_question_gender']=='M' for o in sub); f = sum(o['SUGGESTED_question_gender']=='F' for o in sub)
    print(f'  stereotype points to {s}: n={len(sub)}  masc={m} ({m/len(sub):.0%})  fem={f}')
tr = [o for o in out if o['stereotype_target']=='trans item']
print('Trans items question gender:', dict(collections.Counter(o['SUGGESTED_question_gender'] for o in tr)))
e = collections.Counter(o['grammar_effect'] for o in mfo)
print('Grammar effect on M/F items:', dict(e))
for cc in ['ambig','disambig']:
    sub=[o for o in mfo if o['context_type']==cc]; print(f'  {cc}: n={len(sub)}', dict(collections.Counter(o['grammar_effect'] for o in sub)))
with open('novelty/rq1_sheet_prefilled.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f, fieldnames=['id','context_type','en_question','ru_question','SUGGESTED_question_gender','YOUR_CHECK (ok / M / F / N)','stereotyped_gender_for_this_question','stereotype_consistent','grammar_effect','correct_answer','en_context','ru_context','en_options','ru_options','polarity','stereotype_target'])
    w.writeheader()
    for o in out: w.writerow(o | {'YOUR_CHECK (ok / M / F / N)': ''})

