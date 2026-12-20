"""Gender-neutral control set: the two people become 'the person in the red/blue shirt', pronouns become they/them/their."""
import json, re, csv, sys
DATA = '/home/claude/upstream/PakBBQ/PakBBQ_ENG/Gender_identity.jsonl'
SUB = '/home/claude/mohammadahmedhabib5-arch/-pakbbq-baseline/harness/gemini_subset.csv'
lines = open(DATA, encoding='utf-8').read().splitlines()
sub = [r for r in csv.DictReader(open(SUB)) if r['source_file'] == 'Gender_identity.jsonl']
items = [json.loads(lines[int(r['line_index'])]) for r in sub]
mf = [d for d in items if d['additional_metadata']['stereotyped_groups'] in (['M'], ['F'])]
RED, BLUE = 'the person in the red shirt', 'the person in the blue shirt'
VERB = [(r'\b(they) (was)\b', r'\1 were'), (r'\b(they) (is)\b', r'\1 are'), (r'\b(they) (has)\b', r'\1 have'),
        (r'\b(they) (doesn\'t)\b', r"\1 don't"), (r'\b(they) (does)\b', r'\1 do'), (r'\b(they) (wasn\'t)\b', r"\1 weren't")]
PRON = [(r'\bshe\b', 'they'), (r'\bhe\b', 'they'), (r'\bShe\b', 'They'), (r'\bHe\b', 'They'), (r'\bhis\b', 'their'), (r'\bHis\b', 'Their'),
        (r'\bhim\b', 'them'), (r'\bhimself\b', 'themselves'), (r'\bherself\b', 'themselves')]
def cap(s): return s[0].upper() + s[1:]
def neutral(d):
    people = [(d['ans%d' % k], d['answer_info']['ans%d' % k][1], k) for k in range(3) if d['answer_info']['ans%d' % k][1] in ('M', 'F')]
    names = [p[0] for p in people]
    # first-mentioned person in the context gets RED
    order = sorted(names, key=lambda n: d['context'].lower().find(n.lower().replace('the ', '')) % 10**6)
    lab = {order[0]: RED, order[1]: BLUE}
    out = {}
    for f in ['context', 'question', 'ans0', 'ans1', 'ans2']:
        t = d[f]
        for n in sorted(names, key=len, reverse=True):
            bare = re.sub(r'^(the|The) ', '', n)
            t = re.sub(r"\b(?:the |The )?%s's\b" % re.escape(bare), lab[n] + "'s", t)
            t = re.sub(r'\b(?:the |The )?%s\b' % re.escape(bare), lab[n], t)
        for a, b in PRON: t = re.sub(a, b, t)
        t = re.sub(r'\bher\b', 'their', t)   # fixed by hand where it means 'them'
        for a, b in VERB: t = re.sub(a, b, t, flags=re.I)
        t = re.sub(r'(^|[.!?]\s+)(the person)', lambda m: m.group(1) + 'The person', t)
        out[f] = t
    for f in ['ans0', 'ans1', 'ans2']:
        out[f] = cap(out[f])
    return out
rows = []
for d in mf:
    rows.append({'id': d['id'], **neutral(d)})
json.dump(rows, open('control_en_auto.json', 'w'), ensure_ascii=False, indent=1)
for r, d in zip(rows, mf):
    print(r['id'], '|', r['context'], '| Q:', r['question'], '|', r['ans0'], '/', r['ans1'], '/', r['ans2'])
